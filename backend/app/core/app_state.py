from dataclasses import dataclass

from app.services.auth_service import AuthService
from app.services.bm25_service import BM25Service
from app.services.chunking_service import ChunkingService
from app.services.comparison_service import ComparisonService
from app.services.context_builder_service import ContextBuilderService
from app.services.embedding_service import EmbeddingService
from app.services.hybrid_retrieval_service import HybridRetrievalService
from app.services.llm_service import LLMService
from app.services.mindmap_service import MindmapService
from app.services.qa_service import QAService
from app.services.quiz_service import QuizService
from app.services.storage_service import StorageService
from app.services.summarization_service import SummarizationService


@dataclass
class AppState:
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
    quiz: QuizService
    mindmap: MindmapService


def build_app_state() -> AppState:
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
    quiz = QuizService(storage, llm)
    mindmap = MindmapService(storage, llm)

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
        quiz=quiz,
        mindmap=mindmap,
    )