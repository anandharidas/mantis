"""Chunking plugins for various text chunking strategies."""

from .base import BaseChunker
from .fixed_length import FixedLengthChunker
from .recursive import RecursiveChunker
from .structural import StructuralChunker

_CHUNKER_REGISTRY = {
    "fixed_length": FixedLengthChunker,
    "recursive": RecursiveChunker,
    "structural": StructuralChunker,
}


def get_chunker(chunker_type: str, params: dict) -> BaseChunker:
    """Factory function to get a chunker instance."""
    if chunker_type not in _CHUNKER_REGISTRY:
        raise ValueError(f"Unknown chunker type: {chunker_type}")
    
    return _CHUNKER_REGISTRY[chunker_type](**params)


def register_chunker(chunker_type: str, chunker_class: type):
    """Register a new chunker type."""
    _CHUNKER_REGISTRY[chunker_type] = chunker_class


__all__ = [
    "BaseChunker",
    "FixedLengthChunker",
    "RecursiveChunker",
    "StructuralChunker",
    "get_chunker",
    "register_chunker",
]

