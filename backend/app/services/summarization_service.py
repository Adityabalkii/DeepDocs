from app.services.llm_service import LLMService
from app.services.storage_service import StorageService

SUMMARIZATION_PROMPT_TEMPLATE = """You are a document intelligence assistant. Summarize the following document content clearly and concisely, capturing the key points a reader would need to know.

--- DOCUMENT CONTENT ---
{content}
--- END DOCUMENT CONTENT ---

Summary:"""


class SummarizationService:
    """
    Generates a summary of a single document by retrieving all of its
    stored chunks (by document_id) and asking Gemini to summarize them.
    """

    def __init__(self, storage: StorageService, llm: LLMService):
        self._storage = storage
        self._llm = llm

    def summarize_document(self, document_id: str) -> str:
        data = self._storage.get_chunks_by_document_id(document_id)
        chunk_texts = data["documents"]

        if not chunk_texts:
            return "No content found for this document."

        full_content = "\n\n".join(chunk_texts)
        prompt = SUMMARIZATION_PROMPT_TEMPLATE.format(content=full_content)

        return self._llm.generate(prompt)