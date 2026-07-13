# Rough, standard approximation: ~4 characters per token for English text.
# Not exact (real tokenization varies by content), but sufficient for
# budgeting decisions without requiring an API call just to count tokens.
CHARS_PER_TOKEN_ESTIMATE = 4

# Conservative default context budget. Well under the 250K TPM limit,
# leaving generous room for the system prompt, the user's question, and
# the model's own response — all of which share the same TPM budget.
DEFAULT_MAX_CONTEXT_TOKENS = 4000


def estimate_tokens(text: str) -> int:
    """Rough token count estimate, based on the standard ~4 chars/token rule."""
    return len(text) // CHARS_PER_TOKEN_ESTIMATE


class ContextBuilderService:
    """
    Formats hybrid retrieval results into a single, clean, labeled text
    block suitable for a Gemini prompt — including enough source metadata
    (filename, heading, page) to support citation generation, while
    respecting a token budget.
    """

    def build_context(
        self,
        retrieved_chunks: list[dict],
        max_tokens: int = DEFAULT_MAX_CONTEXT_TOKENS,
    ) -> str:
        """
        Build a formatted context string from ranked retrieval results,
        stopping before exceeding max_tokens. Chunks are already ranked
        by relevance (from HybridRetrievalService), so truncation simply
        means "keep the most relevant chunks that fit."
        """
        parts: list[str] = []
        used_tokens = 0

        for i, chunk in enumerate(retrieved_chunks, start=1):
            metadata = chunk["metadata"]
            source_label = self._build_source_label(metadata)

            block = f"[Source {i}: {source_label}]\n{chunk['text']}\n"
            block_tokens = estimate_tokens(block)

            if used_tokens + block_tokens > max_tokens:
                # Stop before exceeding budget, rather than truncating a
                # chunk mid-sentence — a partial, cut-off chunk risks
                # misleading the model more than simply having fewer
                # complete chunks of context.
                break

            parts.append(block)
            used_tokens += block_tokens

        return "\n".join(parts)

    def _build_source_label(self, metadata: dict) -> str:
        """
        Build a human-readable label identifying where a chunk came from,
        used both in the context sent to Gemini and later for citations.
        """
        filename = metadata.get("filename", "unknown")
        heading = metadata.get("heading", "")
        page_number = metadata.get("page_number", 0)
        sheet_name = metadata.get("sheet_name", "")

        details = []
        if heading:
            details.append(heading)
        if page_number:
            details.append(f"page {page_number}")
        if sheet_name:
            details.append(f"sheet: {sheet_name}")

        if details:
            return f"{filename} ({', '.join(details)})"
        return filename