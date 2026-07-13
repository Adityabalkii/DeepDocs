from app.services.llm_service import LLMService
from app.services.storage_service import StorageService

COMPARISON_PROMPT_TEMPLATE = """You are a document intelligence assistant. Compare the following documents and clearly explain their similarities and differences.

{documents_section}

Comparison:"""


class ComparisonService:
    """
    Compares multiple documents by retrieving each one's full content
    (by document_id) and asking Gemini to analyze similarities and
    differences across all of them together.
    """

    def __init__(self, storage: StorageService, llm: LLMService):
        self._storage = storage
        self._llm = llm

    def compare_documents(self, document_ids: list[str]) -> str:
        if len(document_ids) < 2:
            raise ValueError("Comparison requires at least 2 document IDs.")

        documents_section_parts = []

        for i, document_id in enumerate(document_ids, start=1):
            data = self._storage.get_chunks_by_document_id(document_id)
            chunk_texts = data["documents"]
            metadatas = data["metadatas"]

            if not chunk_texts:
                continue

            filename = metadatas[0].get("filename", f"Document {i}") if metadatas else f"Document {i}"
            full_content = "\n\n".join(chunk_texts)

            documents_section_parts.append(
                f"--- Document {i}: {filename} ---\n{full_content}\n"
            )

        documents_section = "\n".join(documents_section_parts)
        prompt = COMPARISON_PROMPT_TEMPLATE.format(documents_section=documents_section)

        return self._llm.generate(prompt)