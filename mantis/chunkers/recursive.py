"""Recursive chunking strategy using text splitting."""

from typing import List, Dict, Any
import logging

from .base import BaseChunker, Chunk

logger = logging.getLogger(__name__)


class RecursiveChunker(BaseChunker):
    """Chunker that recursively splits text using separators."""
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separators: List[str] = None,
        **kwargs
    ):
        """
        Initialize recursive chunker.
        
        Args:
            chunk_size: Target size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
            separators: List of separators to try (in order of preference)
        """
        super().__init__(**kwargs)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or [
            "\n\n",  # Paragraphs
            "\n",    # Lines
            ". ",    # Sentences
            " ",     # Words
            ""       # Characters
        ]
    
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        """Recursively split text into chunks."""
        if not text:
            return []
        
        chunks = []
        self._recursive_split(text, self.separators, chunks, metadata or {}, 0)
        
        logger.debug(f"Created {len(chunks)} recursive chunks")
        return chunks
    
    def _recursive_split(
        self,
        text: str,
        separators: List[str],
        chunks: List[Chunk],
        metadata: Dict[str, Any],
        chunk_id: int
    ):
        """Recursively split text using separators."""
        if len(text) <= self.chunk_size:
            if text.strip():
                chunk = Chunk(
                    text=text,
                    metadata=metadata,
                    chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                )
                chunks.append(chunk)
            return
        
        # Try each separator
        separator = None
        for sep in separators:
            if sep in text:
                separator = sep
                break
        
        if separator:
            # Split by separator
            parts = text.split(separator)
            current_chunk = []
            current_length = 0
            
            for part in parts:
                part_with_sep = part + separator if separator else part
                
                if current_length + len(part_with_sep) <= self.chunk_size:
                    current_chunk.append(part_with_sep)
                    current_length += len(part_with_sep)
                else:
                    # Save current chunk
                    if current_chunk:
                        chunk_text = "".join(current_chunk)
                        if chunk_text.strip():
                            chunk = Chunk(
                                text=chunk_text,
                                metadata=metadata,
                                chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                            )
                            chunks.append(chunk)
                            chunk_id += 1
                        
                        # Start new chunk with overlap
                        if self.chunk_overlap > 0 and current_chunk:
                            overlap_text = "".join(current_chunk[-self.chunk_overlap//50:])  # Approximate overlap
                            current_chunk = [overlap_text, part_with_sep]
                            current_length = len(overlap_text) + len(part_with_sep)
                        else:
                            current_chunk = [part_with_sep]
                            current_length = len(part_with_sep)
                    else:
                        current_chunk = [part_with_sep]
                        current_length = len(part_with_sep)
            
            # Add remaining chunk
            if current_chunk:
                chunk_text = "".join(current_chunk)
                if chunk_text.strip():
                    chunk = Chunk(
                        text=chunk_text,
                        metadata=metadata,
                        chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                    )
                    chunks.append(chunk)
        else:
            # No separator found, use fixed-length fallback
            start = 0
            while start < len(text):
                end = start + self.chunk_size
                chunk_text = text[start:end]
                if chunk_text.strip():
                    chunk = Chunk(
                        text=chunk_text,
                        metadata=metadata,
                        chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                    )
                    chunks.append(chunk)
                    chunk_id += 1
                start = end - self.chunk_overlap

