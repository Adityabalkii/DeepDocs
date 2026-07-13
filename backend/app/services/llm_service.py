import logging

from google import genai
from google.genai import errors as genai_errors
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)

from app.core.config import settings

logger = logging.getLogger(__name__)

# Retry on rate-limit errors (429) and transient server errors (5xx).
# Both are typically temporary — worth retrying. Genuine client errors
# (e.g. 400 bad request, 401 invalid key) are NOT retried, since retrying
# an inherently broken request would just fail the same way every time.
_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def _is_retryable_error(exception: BaseException) -> bool:
    if isinstance(exception, genai_errors.APIError):
        return exception.code in _RETRYABLE_STATUS_CODES
    # Also retry generic network-level errors (timeouts, connection drops).
    return isinstance(exception, (TimeoutError, ConnectionError))


class LLMServiceError(Exception):
    """Raised when a Gemini call fails after exhausting all retries."""
    pass


class LLMService:
    """
    Centralized wrapper around the Gemini API. Every AI feature
    (Q&A, summarization, comparison) calls Gemini exclusively through
    this service, which handles retries, rate-limit backoff, and
    consistent error handling in one place.
    """

    def __init__(self):
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model_name = settings.model_name

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(5),
        wait=wait_random_exponential(multiplier=1, max=30),
        reraise=True,
    )
    def _call_gemini(self, prompt: str) -> str:
        """
        Low-level call to Gemini, wrapped with retry/backoff logic.
        Retries up to 5 times, with exponentially increasing wait times
        (roughly 1s, 2s, 4s, 8s, 16s, each with random jitter), capped
        at 30s per wait. If all retries are exhausted, the original
        exception is re-raised (reraise=True) for the caller to handle.
        """
        try:
            response = self._client.models.generate_content(
                model=self._model_name,
                contents=prompt,
            )
            return response.text
        except genai_errors.APIError as e:
            if not _is_retryable_error(e):
                # Not a transient error — fail immediately, don't retry
                # a request that's broken in a way retrying won't fix.
                logger.error(f"Non-retryable Gemini API error: {e}")
                raise
            logger.warning(f"Retryable Gemini API error (will retry): {e}")
            raise

    def generate(self, prompt: str) -> str:
        """
        Generate a response from Gemini for the given prompt.
        Raises LLMServiceError if the call fails after all retries.
        """
        try:
            return self._call_gemini(prompt)
        except Exception as e:
            logger.error(f"Gemini call failed after all retries: {e}")
            raise LLMServiceError(f"Failed to get a response from Gemini: {e}") from e