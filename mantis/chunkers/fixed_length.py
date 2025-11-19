"""Fixed-length chunking strategy."""

from typing import List, Dict, Any
import logging

from .base import BaseChunker, Chunk

logger = logging.getLogger(__name__)


class FixedLengthChunker(BaseChunker):
    """Chunker that splits text into fixed-length chunks."""
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        **kwargs
    ):
        """
        Initialize fixed-length chunker.
        
        Args:
            chunk_size: Size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
        """
        super().__init__(**kwargs)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        """Split text into fixed-length chunks."""
        if not text:
            return []
        
        chunks = []
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            if chunk_text.strip():
                chunk = Chunk(
                    text=chunk_text,
                    metadata=metadata or {},
                    chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                )
                chunks.append(chunk)
                chunk_id += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap
        
        logger.debug(f"Created {len(chunks)} fixed-length chunks")
        return chunks

