"""FAISS vector store implementation for semantic search."""

from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

from .embeddings import EmbeddingModel
from ..chunkers.base import Chunk

logger = logging.getLogger(__name__)


class FAISSVectorStore:
    """FAISS-based vector store for semantic search."""
    
    def __init__(
        self,
        index_path: str = "vector_index",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        dimension: Optional[int] = None
    ):
        """
        Initialize FAISS vector store.
        
        Args:
            index_path: Path to save/load the FAISS index
            embedding_model: Name of the embedding model
            dimension: Dimension of embeddings (auto-detected if None)
        """
        self.index_path = Path(index_path)
        self.embedding_model = EmbeddingModel(embedding_model)
        self.dimension = dimension or self.embedding_model.dimension
        
        self._index = None
        self._documents: List[Dict[str, Any]] = []
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Load existing index or create a new one."""
        try:
            import faiss
            
            if self.index_path.exists() and (self.index_path / "index.faiss").exists():
                # Load existing index
                self._index = faiss.read_index(str(self.index_path / "index.faiss"))
                
                # Load documents metadata
                import json
                if (self.index_path / "documents.json").exists():
                    with open(self.index_path / "documents.json", 'r') as f:
                        self._documents = json.load(f)
                
                logger.info(f"Loaded existing FAISS index from {self.index_path}")
            else:
                # Create new index
                self._index = faiss.IndexFlatL2(self.dimension)
                logger.info(f"Created new FAISS index with dimension {self.dimension}")
                
        except ImportError:
            logger.error("faiss-cpu or faiss-gpu not installed. Install it with: pip install faiss-cpu")
            raise
        except Exception as e:
            logger.error(f"Error loading/creating FAISS index: {e}")
            raise
    
    def add_documents(self, chunks: List[Chunk]) -> int:
        """
        Add documents to the vector store.
        
        Args:
            chunks: List of Chunk objects to add
        
        Returns:
            Number of documents successfully added
        """
        if not chunks:
            return 0
        
        try:
            import faiss
            
            # Extract texts from chunks
            texts = [chunk.text for chunk in chunks]
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(texts)
            
            # Convert to numpy array
            import numpy as np
            embeddings_array = np.array(embeddings).astype('float32')
            
            # Add to index
            self._index.add(embeddings_array)
            
            # Store document metadata
            for i, chunk in enumerate(chunks):
                doc_metadata = {
                    "text": chunk.text,
                    "chunk_id": chunk.chunk_id,
                    "metadata": chunk.metadata
                }
                self._documents.append(doc_metadata)
            
            logger.info(f"Added {len(chunks)} documents to vector store")
            return len(chunks)
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            return 0
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query: Search query string
            top_k: Number of results to return
        
        Returns:
            List of search results with scores
        """
        if self._index.ntotal == 0:
            logger.warning("Vector store is empty")
            return []
        
        try:
            import numpy as np
            
            # Encode query
            query_embedding = self.embedding_model.encode_single(query)
            query_vector = np.array([query_embedding]).astype('float32')
            
            # Search
            k = min(top_k, self._index.ntotal)
            distances, indices = self._index.search(query_vector, k)
            
            # Format results
            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx < len(self._documents):
                    result = {
                        "score": float(distance),
                        "text": self._documents[idx]["text"],
                        "chunk_id": self._documents[idx].get("chunk_id"),
                        "metadata": self._documents[idx].get("metadata", {})
                    }
                    results.append(result)
            
            logger.debug(f"Found {len(results)} results for query")
            return results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []
    
    def save(self):
        """Save the index and documents to disk."""
        try:
            import faiss
            import json
            
            # Create directory if it doesn't exist
            self.index_path.mkdir(parents=True, exist_ok=True)
            
            # Save index
            faiss.write_index(self._index, str(self.index_path / "index.faiss"))
            
            # Save documents metadata
            with open(self.index_path / "documents.json", 'w') as f:
                json.dump(self._documents, f, indent=2)
            
            logger.info(f"Saved vector store to {self.index_path}")
            
        except Exception as e:
            logger.error(f"Error saving vector store: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store."""
        return {
            "total_documents": self._index.ntotal if self._index else 0,
            "dimension": self.dimension,
            "embedding_model": self.embedding_model.model_name
        }

