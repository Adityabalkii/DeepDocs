from rank_bm25 import BM25Okapi

from app.services.storage_service import StorageService


def _tokenize(text: str) -> list[str]:
    """
    Simple whitespace + lowercase tokenizer. BM25 works on discrete tokens,
    not raw strings — this keeps matching case-insensitive and consistent
    between indexing and querying.
    """
    return text.lower().split()


# A small, standard set of English stopwords — common words that carry
# little search-relevance signal on their own. Filtering these out before
# BM25 indexing prevents grammatically-common words (which can get
# artificially high IDF scores in a small corpus) from dominating rankings
# over genuinely meaningful query terms.
_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "as",
    "what", "which", "who", "whom", "this", "that", "these", "those",
    "and", "or", "but", "if", "then", "so", "than", "too", "very",
    "can", "will", "just", "do", "does", "did", "has", "have", "had",
    "i", "you", "he", "she", "it", "we", "they", "them", "his", "her",
    "its", "our", "their",
}


def _tokenize(text: str) -> list[str]:
    """
    Lowercase, split on whitespace, strip basic punctuation, and remove
    stopwords. BM25 ranks based on term frequency/rarity — stopwords
    carry no real search signal and can distort rankings, especially
    in a small corpus where their document-frequency statistics are
    noisy (see: the "Team" section bug this fixed).
    """
    words = text.lower().split()
    cleaned = [word.strip(".,!?;:\"'()[]{}") for word in words]
    return [word for word in cleaned if word and word not in _STOPWORDS]


class BM25Service:
    """
    Keyword-based search using BM25, built from the full text corpus
    currently stored in ChromaDB. Complements vector search by catching
    exact term/keyword matches that semantic search might rank lower.
    """

    def __init__(self, storage: StorageService):
        self._chunk_ids: list[str] = []
        self._chunk_texts: list[str] = []
        self._chunk_metadatas: list[dict] = []
        self._bm25: BM25Okapi | None = None

        self._build_index(storage)

    def _build_index(self, storage: StorageService) -> None:
        data = storage.get_all_chunks()

        self._chunk_ids = data["ids"]
        self._chunk_texts = data["documents"]
        self._chunk_metadatas = data["metadatas"]

        if not self._chunk_texts:
            self._bm25 = None
            return

        tokenized_corpus = [_tokenize(text) for text in self._chunk_texts]
        self._bm25 = BM25Okapi(tokenized_corpus)

    def refresh(self, storage: StorageService) -> None:
        """
        Rebuild the BM25 index from the current contents of storage.
        Must be called after new documents are ingested, since BM25's
        index (unlike ChromaDB's) is built once in memory and doesn't
        automatically see newly added chunks.
        """
        self._build_index(storage)

    def query(self, query_text: str, n_results: int = 5) -> list[dict]:
        """
        Return the top n_results chunks ranked by BM25 keyword relevance.
        Each result includes the chunk id, text, metadata, and BM25 score
        (higher score = more relevant, unlike ChromaDB's distance where
        lower = more relevant — worth remembering when we merge both later).
        """
        if self._bm25 is None:
            return []

        tokenized_query = _tokenize(query_text)
        scores = self._bm25.get_scores(tokenized_query)

        # Pair each chunk with its score, then sort descending by score.
        scored_results = list(zip(self._chunk_ids, self._chunk_texts, self._chunk_metadatas, scores))
        scored_results.sort(key=lambda item: item[3], reverse=True)

        top_results = scored_results[:n_results]

        return [
            {"id": chunk_id, "text": text, "metadata": metadata, "score": float(score)}
            for chunk_id, text, metadata, score in top_results
        ]