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

DOUBT_MODE_PROMPT_TEMPLATE = """You are a patient tutor helping a confused student understand their document. Using ONLY the information in the sources below, answer the student's question with a simpler, more scaffolded explanation than you normally would — break it into small steps, avoid jargon where possible, and explain any necessary jargon simply if you must use it. Do not use any outside knowledge beyond the sources.

If the sources do not contain enough information to answer the question, say so clearly instead of guessing.

When you use information from a source, refer to it by its source number (e.g., "According to Source 1...").

After your explanation, end with ONE short follow-up question checking whether the student understood, or offering to give an example (e.g. "Does that make sense, or would an example help?").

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

    def answer_question(self, question: str, n_results: int = 5, doubt_mode: bool = False) -> dict:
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

        template = DOUBT_MODE_PROMPT_TEMPLATE if doubt_mode else QA_PROMPT_TEMPLATE
        prompt = template.format(context=context, question=question)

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