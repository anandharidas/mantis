"""Base class for chunking plugins."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class Chunk:
    """Represents a text chunk."""
    text: str
    metadata: Dict[str, Any] = None
    chunk_id: str = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseChunker(ABC):
    """Abstract base class for all chunking plugins."""
    
    def __init__(self, **kwargs):
        """Initialize the chunker with configuration parameters."""
        self.config = kwargs
    
    @abstractmethod
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        """
        Chunk text into smaller pieces.
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to chunks
        
        Returns:
            List of Chunk objects
        """
        pass

