import json
import re
from datetime import datetime, timezone

from app.core.database import get_db_connection
from app.services.llm_service import LLMService
from app.services.storage_service import StorageService

QUIZ_PROMPT_TEMPLATE = """You are a document intelligence assistant. Based on the document content below, generate a quiz.

Return ONLY valid JSON, no markdown fences, no commentary, matching exactly this shape:
{{
  "mcqs": [
    {{"question": "...", "options": ["...", "...", "...", "..."], "correct_index": 0, "source_page": 1}}
  ],
  "flashcards": [
    {{"front": "...", "back": "...", "source_page": 1}}
  ]
}}

Generate exactly 5 mcqs and exactly 5 flashcards. Each mcq must have exactly 4 options. correct_index is 0-based. source_page should reference the page number in the content below if available, otherwise use 1.

--- DOCUMENT CONTENT ---
{content}
--- END DOCUMENT CONTENT ---

JSON:"""


class QuizService:
    """
    Generates a 5-MCQ + 5-flashcard quiz for a document, cached per
    document_id in SQLite so it's generated once and reused.
    """

    def __init__(self, storage: StorageService, llm: LLMService):
        self._storage = storage
        self._llm = llm

    def generate_quiz(self, document_id: str) -> dict:
        cached = self._get_cached(document_id)
        if cached is not None:
            return cached

        data = self._storage.get_chunks_by_document_id(document_id)
        chunk_texts = data["documents"]
        metadatas = data["metadatas"]

        if not chunk_texts:
            raise ValueError("No content found for this document.")

        content = "\n\n".join(
            f"[page {m.get('page_number') or 1}] {t}" for t, m in zip(chunk_texts, metadatas)
        )
        prompt = QUIZ_PROMPT_TEMPLATE.format(content=content)

        raw_response = self._llm.generate(prompt)
        quiz = self._parse_json_response(raw_response)
        self._validate_quiz(quiz)

        self._cache(document_id, quiz)
        return quiz

    def _parse_json_response(self, raw: str) -> dict:
        # Gemini sometimes wraps JSON in ```json ... ``` fences despite
        # instructions not to — strip them before parsing.
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ValueError(f"Model did not return valid JSON: {e}") from e

    def _validate_quiz(self, quiz: dict) -> None:
        if "mcqs" not in quiz or "flashcards" not in quiz:
            raise ValueError("Quiz response missing 'mcqs' or 'flashcards' keys.")
        for mcq in quiz["mcqs"]:
            if len(mcq.get("options", [])) != 4:
                raise ValueError("Each MCQ must have exactly 4 options.")

    def _get_cached(self, document_id: str) -> dict | None:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT content FROM quizzes WHERE document_id = ?", (document_id,)
            ).fetchone()
        return json.loads(row["content"]) if row else None

    def _cache(self, document_id: str, quiz: dict) -> None:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO quizzes (document_id, content, created_at) VALUES (?, ?, ?)",
                (document_id, json.dumps(quiz), datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()