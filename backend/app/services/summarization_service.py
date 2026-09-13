from datetime import datetime, timezone

from app.core.database import get_db_connection
from app.services.llm_service import LLMService
from app.services.storage_service import StorageService

VALID_MODES = {"tldr", "notes", "deep_dive"}

TLDR_PROMPT_TEMPLATE = """You are a document intelligence assistant. Read the following document content and produce a TL;DR summary as exactly 5 bullet points, exam-cram style — short, punchy, and focused only on the most important facts a student would need to remember.

--- DOCUMENT CONTENT ---
{content}
--- END DOCUMENT CONTENT ---

TL;DR (5 bullet points):"""

NOTES_PROMPT_TEMPLATE = """You are a document intelligence assistant. The document content below is already organized into sections by heading. Produce structured, heading-by-heading study notes: for each heading shown, write a short set of clear, organized notes (bullet points or short paragraphs) covering the key points made under that heading. Preserve the original heading names as your section titles. Do not skip any heading.

--- DOCUMENT CONTENT (grouped by heading) ---
{content}
--- END DOCUMENT CONTENT ---

Heading-by-heading notes:"""

DEEP_DIVE_PROMPT_TEMPLATE = """You are a document intelligence assistant. Read the following document content and produce a thorough, in-depth explanation of everything it covers. Go beyond a summary: explain the concepts in detail, include examples where helpful (either from the document or illustrative examples you construct to clarify a point), and make sure a reader with no prior context would come away genuinely understanding the material, not just aware of it.

--- DOCUMENT CONTENT ---
{content}
--- END DOCUMENT CONTENT ---

Deep dive explanation:"""


class SummarizationService:
    """
    Generates a summary of a single document in one of three modes
    (tldr, notes, deep_dive), retrieving all of its stored chunks
    (by document_id) and asking Gemini to summarize them accordingly.

    Results are cached per (document_id, mode) in SQLite — once a mode
    has been generated for a document, subsequent requests for that
    same mode return the cached result with zero Gemini API calls.
    """

    def __init__(self, storage: StorageService, llm: LLMService):
        self._storage = storage
        self._llm = llm

    def summarize_document(self, document_id: str, mode: str = "tldr") -> str:
        if mode not in VALID_MODES:
            raise ValueError(f"Invalid mode '{mode}'. Must be one of {sorted(VALID_MODES)}.")

        cached = self._get_cached(document_id, mode)
        if cached is not None:
            return cached

        data = self._storage.get_chunks_by_document_id(document_id)
        chunk_texts = data["documents"]
        metadatas = data["metadatas"]

        if not chunk_texts:
            return "No content found for this document."

        if mode == "tldr":
            prompt = self._build_tldr_prompt(chunk_texts)
        elif mode == "notes":
            prompt = self._build_notes_prompt(chunk_texts, metadatas)
        else:  # deep_dive
            prompt = self._build_deep_dive_prompt(chunk_texts)

        summary = self._llm.generate(prompt)
        self._cache(document_id, mode, summary)
        return summary

    def _build_tldr_prompt(self, chunk_texts: list[str]) -> str:
        content = "\n\n".join(chunk_texts)
        return TLDR_PROMPT_TEMPLATE.format(content=content)

    def _build_deep_dive_prompt(self, chunk_texts: list[str]) -> str:
        content = "\n\n".join(chunk_texts)
        return DEEP_DIVE_PROMPT_TEMPLATE.format(content=content)

    def _build_notes_prompt(self, chunk_texts: list[str], metadatas: list[dict]) -> str:
        """
        Groups chunks by their heading metadata (already extracted by
        the parsers back in ingestion) so Gemini receives the content
        pre-organized by section, rather than needing to infer
        structure itself from a flat wall of text.
        """
        sections: dict[str, list[str]] = {}
        order: list[str] = []

        for text, metadata in zip(chunk_texts, metadatas):
            heading = metadata.get("heading") or "General"
            if heading not in sections:
                sections[heading] = []
                order.append(heading)
            sections[heading].append(text)

        content = "\n\n".join(
            f"## {heading}\n" + "\n".join(sections[heading]) for heading in order
        )
        return NOTES_PROMPT_TEMPLATE.format(content=content)

    def _get_cached(self, document_id: str, mode: str) -> str | None:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT content FROM summaries WHERE document_id = ? AND mode = ?",
                (document_id, mode),
            ).fetchone()
        return row["content"] if row else None

    def _cache(self, document_id: str, mode: str, content: str) -> None:
        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO summaries (document_id, mode, content, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (document_id, mode, content, datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()