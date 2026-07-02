"""FAISS vector store for medical document retrieval (M5, M6)."""

import numpy as np
import pickle
import os
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
from app.config import settings
from app.observability.logger import logger


class VectorStore:
    """FAISS-based vector store for local, free semantic search (M5, M6)."""

    def __init__(self, index_path: str = None):
        self.index_path = index_path or settings.vector_db_path
        self._index = None
        self._chunks: List[Dict[str, Any]] = []
        Path(self.index_path).mkdir(parents=True, exist_ok=True)

    @property
    def index(self):
        if self._index is None:
            self._load_or_create()
        return self._index

    def _load_or_create(self):
        """Load existing index or create a new one."""
        import faiss
        index_file = os.path.join(self.index_path, "faiss.index")
        meta_file = os.path.join(self.index_path, "chunks.pkl")

        if os.path.exists(index_file) and os.path.exists(meta_file):
            self._index = faiss.read_index(index_file)
            with open(meta_file, "rb") as f:
                self._chunks = pickle.load(f)
            logger.info("Loaded FAISS index with {n} vectors", n=len(self._chunks))
        else:
            # Create a new index - will be initialized properly on first add
            self._index = None
            self._chunks = []
            logger.info("Created new empty vector store")

    def _ensure_index(self, dimension: int):
        """Initialize index if not yet created."""
        import faiss
        if self._index is None:
            # Use IDMap with Flat (exact search, good for small datasets)
            self._index = faiss.IndexIDMap(faiss.IndexFlatIP(dimension))
            logger.info("Initialized FAISS index with dimension {dim}", dim=dimension)

    def add_chunks(self, chunks: List[Dict[str, Any]], embeddings: np.ndarray):
        """Add chunks with their embeddings to the store."""
        import faiss
        if len(chunks) == 0:
            return

        dimension = embeddings.shape[1]
        self._ensure_index(dimension)

        start_id = len(self._chunks)
        ids = np.array([start_id + i for i in range(len(chunks))], dtype=np.int64)

        # Ensure embeddings are float32
        emb = embeddings.astype(np.float32)

        self.index.add_with_ids(emb, ids)
        self._chunks.extend(chunks)
        self._save()
        logger.info("Added {n} chunks to vector store (total: {total})",
                    n=len(chunks), total=len(self._chunks))

    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Search for top-k similar chunks."""
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Vector store is empty - no results to return")
            return []

        # Ensure float32 and correct shape
        emb = query_embedding.astype(np.float32).reshape(1, -1)

        scores, indices = self.index.search(emb, min(k, self.index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0 and idx < len(self._chunks):
                results.append((self._chunks[idx], float(score)))

        return results

    def _save(self):
        """Persist index and metadata to disk."""
        import faiss
        if self._index is not None:
            faiss.write_index(self._index, os.path.join(self.index_path, "faiss.index"))
            with open(os.path.join(self.index_path, "chunks.pkl"), "wb") as f:
                pickle.dump(self._chunks, f)

    @property
    def total_chunks(self) -> int:
        return len(self._chunks)


# Singleton
vector_store = VectorStore()