from pathlib import Path

import chromadb

from app.core.config import settings
from app.models.document import Chunk

# Resolve the persistence directory as an absolute path, anchored to the
# project root — same reasoning as our .env path fix back in Phase 1:
# never rely on the current working directory at runtime.
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_CHROMA_DIR = _PROJECT_ROOT / settings.chroma_persist_dir

COLLECTION_NAME = "documents"


class StorageService:
    """
    Wraps ChromaDB for persistent storage and retrieval of chunk embeddings.
    Data is saved to disk under chroma_data/, surviving across separate
    runs of the application.
    """

    def __init__(self):
        self._client = chromadb.PersistentClient(path=str(_CHROMA_DIR))
        self._collection = self._client.get_or_create_collection(name=COLLECTION_NAME)

    def add_chunks(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        """
        Store chunks and their corresponding embeddings in ChromaDB.
        Each chunk's metadata (heading, page, sheet, etc.) is stored
        alongside its vector, so it can be returned during retrieval
        without needing a separate lookup.
        """
        self._collection.add(
            ids=[chunk.id for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk.text for chunk in chunks],
            metadatas=[
                {
                    "document_id": chunk.document_id,
                    "filename": chunk.filename,
                    "document_type": chunk.document_type.value,
                    "heading": chunk.heading or "",
                    "page_number": chunk.page_number or 0,
                    "sheet_name": chunk.sheet_name or "",
                    "chunk_index": chunk.chunk_index,
                }
                for chunk in chunks
            ],
        )

    def count(self) -> int:
        """Return the total number of chunks currently stored."""
        return self._collection.count()

    def query(self, query_embedding: list[float], n_results: int = 5) -> dict:
        """
        Find the n_results chunks most similar to the given query embedding.
        Returns ChromaDB's raw result dict (we'll build a cleaner wrapper
        around this in Phase 4, once we combine it with BM25 keyword search).
        """
        return self._collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
        )
    def get_all_chunks(self) -> dict:
        """
        Retrieve every chunk currently stored, including their text and
        metadata. Used by BM25Service to build its keyword search index,
        since BM25 (unlike ChromaDB's vector index) needs the full text
        corpus in memory to rank against.
        """
        return self._collection.get(include=["documents", "metadatas"])
    
    def get_chunks_by_document_id(self, document_id: str) -> dict:
        """
        Retrieve all chunks belonging to a specific document, identified
        by document_id. Used for whole-document tasks like summarization
        and comparison, where we need complete document content rather
        than a relevance-ranked subset.
        """
        return self._collection.get(
            where={"document_id": document_id},
            include=["documents", "metadatas"],
        )