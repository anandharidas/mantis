"""Structural chunking strategy based on document structure."""

from typing import List, Optional, Dict, Any
import re
import logging

from .base import BaseChunker, Chunk

logger = logging.getLogger(__name__)


class StructuralChunker(BaseChunker):
    """Chunker that splits text based on structural elements."""
    
    def __init__(
        self,
        max_chunk_size: int = 2000,
        structure_patterns: Optional[List[str]] = None,
        **kwargs
    ):
        """
        Initialize structural chunker.
        
        Args:
            max_chunk_size: Maximum size of each chunk in characters
            structure_patterns: List of regex patterns to identify structural elements
        """
        super().__init__(**kwargs)
        self.max_chunk_size = max_chunk_size
        self.structure_patterns = structure_patterns or [
            r"^#{1,6}\s+.+$",  # Markdown headers
            r"^==+\s*$",       # Section separators
            r"^---+\s*$",      # Horizontal rules
            r"^```",           # Code blocks
            r"^<h[1-6]>",      # HTML headers
        ]
        self.compiled_patterns = [re.compile(pattern, re.MULTILINE) for pattern in self.structure_patterns]
    
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        """Split text based on structural elements."""
        if not text:
            return []
        
        chunks = []
        
        # Find all structural break points
        break_points = self._find_break_points(text)
        
        if not break_points:
            # No structure found, use simple splitting
            return self._simple_split(text, metadata)
        
        # Split text at break points
        start = 0
        chunk_id = 0
        
        for break_point in break_points:
            if break_point <= start:
                continue
            
            chunk_text = text[start:break_point].strip()
            
            if chunk_text:
                # If chunk is too large, split it further
                if len(chunk_text) > self.max_chunk_size:
                    sub_chunks = self._split_large_chunk(chunk_text, metadata, chunk_id)
                    chunks.extend(sub_chunks)
                    chunk_id += len(sub_chunks)
                else:
                    chunk = Chunk(
                        text=chunk_text,
                        metadata=metadata or {},
                        chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                    )
                    chunks.append(chunk)
                    chunk_id += 1
            
            start = break_point
        
        # Add remaining text
        if start < len(text):
            remaining = text[start:].strip()
            if remaining:
                if len(remaining) > self.max_chunk_size:
                    sub_chunks = self._split_large_chunk(remaining, metadata, chunk_id)
                    chunks.extend(sub_chunks)
                else:
                    chunk = Chunk(
                        text=remaining,
                        metadata=metadata or {},
                        chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                    )
                    chunks.append(chunk)
        
        logger.debug(f"Created {len(chunks)} structural chunks")
        return chunks
    
    def _find_break_points(self, text: str) -> List[int]:
        """Find all structural break points in text."""
        break_points = set()
        
        for pattern in self.compiled_patterns:
            for match in pattern.finditer(text):
                break_points.add(match.start())
        
        # Also check for double newlines (paragraph breaks)
        for match in re.finditer(r'\n\n+', text):
            break_points.add(match.end())
        
        return sorted(break_points)
    
    def _simple_split(self, text: str, metadata: Dict[str, Any]) -> List[Chunk]:
        """Simple splitting when no structure is found."""
        chunks = []
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = start + self.max_chunk_size
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk = Chunk(
                    text=chunk_text,
                    metadata=metadata or {},
                    chunk_id=f"{metadata.get('file', 'doc')}_chunk_{chunk_id}" if metadata else f"chunk_{chunk_id}"
                )
                chunks.append(chunk)
                chunk_id += 1
            
            start = end
        
        return chunks
    
    def _split_large_chunk(self, text: str, metadata: Dict[str, Any], base_id: int) -> List[Chunk]:
        """Split a chunk that exceeds max size."""
        chunks = []
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = start + self.max_chunk_size
            
            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for sentence end
                sentence_end = text.rfind('. ', start, end)
                if sentence_end > start:
                    end = sentence_end + 2
                else:
                    # Look for paragraph break
                    para_end = text.rfind('\n\n', start, end)
                    if para_end > start:
                        end = para_end + 2
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunk = Chunk(
                    text=chunk_text,
                    metadata=metadata or {},
                    chunk_id=f"{metadata.get('file', 'doc')}_chunk_{base_id + chunk_id}" if metadata else f"chunk_{base_id + chunk_id}"
                )
                chunks.append(chunk)
                chunk_id += 1
            
            start = end
        
        return chunks

