from app.services.bm25_service import BM25Service
from app.services.embedding_service import EmbeddingService
from app.services.storage_service import StorageService

# Standard RRF damping constant — widely used default, dampens the
# influence of very top ranks slightly, avoids division-by-zero-adjacent
# issues at rank 0.
RRF_K = 60


class HybridRetrievalService:
    """
    Combines vector (semantic) search and BM25 (keyword) search into one
    unified, re-ranked result list using Reciprocal Rank Fusion (RRF).
    A chunk that both systems consider relevant is ranked higher than
    one only one system found relevant.
    """

    def __init__(self, storage: StorageService, embedder: EmbeddingService, bm25: BM25Service):
        self._storage = storage
        self._embedder = embedder
        self._bm25 = bm25

    def retrieve(self, query: str, n_results: int = 5, n_candidates: int = 10) -> list[dict]:
        """
        Retrieve the top n_results chunks for a query, combining vector
        and BM25 search. n_candidates controls how many results each
        individual method contributes before fusion (a wider candidate
        pool improves fusion quality without costing extra LLM tokens,
        since fusion/ranking happens entirely locally).
        """
        vector_results = self._vector_search(query, n_candidates)
        keyword_results = self._bm25.query(query, n_results=n_candidates)

        fused_scores: dict[str, float] = {}
        chunk_data: dict[str, dict] = {}

        # Score vector search results by rank position.
        for rank, (chunk_id, text, metadata) in enumerate(vector_results, start=1):
            fused_scores[chunk_id] = fused_scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
            chunk_data[chunk_id] = {"id": chunk_id, "text": text, "metadata": metadata}

        # Score BM25 results by rank position, adding to any existing
        # score if the same chunk also appeared in vector results.
        for rank, result in enumerate(keyword_results, start=1):
            chunk_id = result["id"]
            fused_scores[chunk_id] = fused_scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
            chunk_data.setdefault(
                chunk_id, {"id": chunk_id, "text": result["text"], "metadata": result["metadata"]}
            )

        # Sort all unique chunks by their fused score, descending.
        ranked_ids = sorted(fused_scores.keys(), key=lambda cid: fused_scores[cid], reverse=True)

        results = []
        for chunk_id in ranked_ids[:n_results]:
            entry = chunk_data[chunk_id]
            results.append(
                {
                    "id": entry["id"],
                    "text": entry["text"],
                    "metadata": entry["metadata"],
                    "fused_score": fused_scores[chunk_id],
                }
            )

        return results

    def _vector_search(self, query: str, n_results: int) -> list[tuple[str, str, dict]]:
        """Run vector search and return (id, text, metadata) tuples, ranked."""
        query_vector = self._embedder.embed_query(query)
        raw = self._storage.query(query_vector, n_results=n_results)

        ids = raw["ids"][0]
        texts = raw["documents"][0]
        metadatas = raw["metadatas"][0]

        return list(zip(ids, texts, metadatas))