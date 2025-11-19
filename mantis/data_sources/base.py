"""Base class for data source plugins."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class Document:
    """Represents a document from a data source."""
    title: str
    content: str
    source: str
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseDataSource(ABC):
    """Abstract base class for all data source plugins."""
    
    def __init__(self, **kwargs):
        """Initialize the data source with configuration parameters."""
        self.config = kwargs
    
    @abstractmethod
    def fetch(self) -> List[Document]:
        """
        Fetch documents from the data source.
        
        Returns:
            List of Document objects
        """
        pass
    
    @abstractmethod
    def validate_config(self) -> bool:
        """
        Validate the configuration for this data source.
        
        Returns:
            True if configuration is valid
        """
        pass

