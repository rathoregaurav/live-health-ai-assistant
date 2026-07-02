"""Free local embeddings using sentence-transformers (M5)."""

import numpy as np
from typing import List, Optional
from app.observability.logger import logger


class LocalEmbedder:
    """Wrapper for sentence-transformers for free, local embeddings (M5)."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize the embedding model. Downloads on first use."""
        self.model_name = model_name
        self._model = None
        self._dimension = 384  # all-MiniLM-L6-v2 dimension

    @property
    def model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info("Loading embedding model: {model}", model=self.model_name)
                self._model = SentenceTransformer(self.model_name)
                self._dimension = self._model.get_sentence_embedding_dimension()
                logger.info("Embedding model loaded. Dimension: {dim}", dim=self._dimension)
            except ImportError:
                logger.error("sentence-transformers not installed. Using fallback.")
                raise
        return self._model

    def embed(self, texts: List[str]) -> np.ndarray:
        """Convert texts to embeddings."""
        if not texts:
            return np.array([])
        embeddings = self.model.encode(texts, show_progress_bar=False, normalize_embeddings=True)
        return embeddings

    def embed_query(self, text: str) -> np.ndarray:
        """Embed a single query string."""
        return self.embed([text])[0]

    @property
    def dimension(self) -> int:
        return self._dimension


# Singleton
embedder = LocalEmbedder()