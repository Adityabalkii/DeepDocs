from sentence_transformers import SentenceTransformer

from app.models.document import Chunk

MODEL_NAME = "BAAI/bge-small-en-v1.5"


class EmbeddingService:
    """
    Wraps the BGE embedding model, loading it once and reusing it for
    every embedding call. Converts Chunk objects into vectors ready
    for storage in ChromaDB.
    """

    def __init__(self):
        # Loaded once, when the service is instantiated — not per call.
        # This is the expensive step (loading model weights into memory).
        self._model = SentenceTransformer(MODEL_NAME)

    def embed_chunks(self, chunks: list[Chunk]) -> list[list[float]]:
        """
        Generate an embedding vector for each chunk's text.
        Returns a list of vectors, in the same order as the input chunks.
        """
        texts = [chunk.text for chunk in chunks]
        embeddings = self._model.encode(texts, show_progress_bar=False)

        # Convert from numpy arrays to plain Python lists of floats,
        # since ChromaDB (and JSON generally) expects plain lists, not
        # numpy-specific types.
        return [embedding.tolist() for embedding in embeddings]

    def embed_query(self, query: str) -> list[float]:
        """
        Generate an embedding for a user's search query. BGE models
        require a specific prefix for queries (not documents) to get
        correct retrieval behavior — this is part of how the model
        was trained, not an arbitrary choice.
        """
        prefixed_query = f"Represent this sentence for searching relevant passages: {query}"
        embedding = self._model.encode(prefixed_query, show_progress_bar=False)
        return embedding.tolist()