from app.services.context_builder_service import ContextBuilderService
from app.services.hybrid_retrieval_service import HybridRetrievalService
from app.services.llm_service import LLMService

QA_PROMPT_TEMPLATE = """You are a document intelligence assistant. Answer the user's question using ONLY the information in the sources below. Do not use any outside knowledge.

If the sources do not contain enough information to answer the question, say so clearly instead of guessing.

When you use information from a source, refer to it by its source number (e.g., "According to Source 1...").

--- SOURCES ---
{context}
--- END SOURCES ---

Question: {question}

Answer:"""


class QAService:
    """
    Orchestrates the full question-answering pipeline: hybrid retrieval,
    context building, prompt construction, and the Gemini call — producing
    a grounded answer with source attribution.
    """

    def __init__(
        self,
        hybrid_retrieval: HybridRetrievalService,
        context_builder: ContextBuilderService,
        llm: LLMService,
    ):
        self._hybrid_retrieval = hybrid_retrieval
        self._context_builder = context_builder
        self._llm = llm

    def answer_question(self, question: str, n_results: int = 5) -> dict:
        """
        Answer a question using retrieval-augmented generation.

        Returns a dict with the answer text and the list of sources that
        were retrieved and made available to the model (used for citations
        in the UI, regardless of whether Gemini explicitly referenced
        every single one).
        """
        retrieved_chunks = self._hybrid_retrieval.retrieve(question, n_results=n_results)

        if not retrieved_chunks:
            return {
                "answer": "I don't have any documents to search yet. Please upload a document first.",
                "sources": [],
            }

        context = self._context_builder.build_context(retrieved_chunks)

        prompt = QA_PROMPT_TEMPLATE.format(context=context, question=question)

        answer = self._llm.generate(prompt)

        sources = [
            {
                "source_number": i,
                "filename": chunk["metadata"].get("filename", "unknown"),
                "heading": chunk["metadata"].get("heading", ""),
                "page_number": chunk["metadata"].get("page_number", 0),
            }
            for i, chunk in enumerate(retrieved_chunks, start=1)
        ]

        return {"answer": answer, "sources": sources}