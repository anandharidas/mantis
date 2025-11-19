"""Embedding model wrapper for generating text embeddings."""

from typing import List
import logging

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Wrapper for embedding models."""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize embedding model.
        
        Args:
            model_name: Name of the sentence transformer model
        """
        self.model_name = model_name
        self._model = None
        self._load_model()
    
    def _load_model(self):
        """Lazy load the embedding model."""
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
            logger.info(f"Loaded embedding model: {self.model_name}")
        except ImportError:
            logger.error("sentence-transformers not installed. Install it with: pip install sentence-transformers")
            raise
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            raise
    
    def encode(self, texts: List[str]) -> List[List[float]]:
        """
        Encode texts into embeddings.
        
        Args:
            texts: List of text strings to encode
        
        Returns:
            List of embedding vectors
        """
        if not self._model:
            self._load_model()
        
        try:
            embeddings = self._model.encode(texts, show_progress_bar=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error encoding texts: {e}")
            raise
    
    def encode_single(self, text: str) -> List[float]:
        """
        Encode a single text into an embedding.
        
        Args:
            text: Text string to encode
        
        Returns:
            Embedding vector
        """
        return self.encode([text])[0]
    
    @property
    def dimension(self) -> int:
        """Get the dimension of embeddings."""
        if not self._model:
            self._load_model()
        return self._model.get_sentence_embedding_dimension()

