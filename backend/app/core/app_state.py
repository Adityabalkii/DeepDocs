from dataclasses import dataclass

from app.services.auth_service import AuthService
from app.services.bm25_service import BM25Service
from app.services.chunking_service import ChunkingService
from app.services.comparison_service import ComparisonService
from app.services.context_builder_service import ContextBuilderService
from app.services.embedding_service import EmbeddingService
from app.services.hybrid_retrieval_service import HybridRetrievalService
from app.services.llm_service import LLMService
from app.services.qa_service import QAService
from app.services.storage_service import StorageService
from app.services.summarization_service import SummarizationService


@dataclass
class AppState:
    """
    Holds every shared service instance, created once at application
    startup and reused for every request. This avoids expensive
    per-request work like reloading the embedding model or reconnecting
    to ChromaDB.
    """
    storage: StorageService
    embedder: EmbeddingService
    chunker: ChunkingService
    bm25: BM25Service
    hybrid_retrieval: HybridRetrievalService
    context_builder: ContextBuilderService
    llm: LLMService
    qa: QAService
    summarizer: SummarizationService
    comparator: ComparisonService
    auth: AuthService


def build_app_state() -> AppState:
    """
    Construct every service in the correct dependency order. This is the
    single place in the whole application where these services are
    instantiated — everywhere else, they're received via dependency
    injection, never created directly.
    """
    storage = StorageService()
    embedder = EmbeddingService()
    chunker = ChunkingService()
    bm25 = BM25Service(storage)
    hybrid_retrieval = HybridRetrievalService(storage, embedder, bm25)
    context_builder = ContextBuilderService()
    llm = LLMService()
    qa = QAService(hybrid_retrieval, context_builder, llm)
    summarizer = SummarizationService(storage, llm)
    comparator = ComparisonService(storage, llm)
    auth = AuthService()

    return AppState(
        storage=storage,
        embedder=embedder,
        chunker=chunker,
        bm25=bm25,
        hybrid_retrieval=hybrid_retrieval,
        context_builder=context_builder,
        llm=llm,
        qa=qa,
        summarizer=summarizer,
        comparator=comparator,
        auth=auth,
    )