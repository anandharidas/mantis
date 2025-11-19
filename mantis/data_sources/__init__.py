"""Data source plugins for various input types."""

from .base import BaseDataSource
from .rss import RSSDataSource
from .jira import JiraDataSource
from .api import APIDataSource

_DATA_SOURCE_REGISTRY = {
    "rss": RSSDataSource,
    "jira": JiraDataSource,
    "api": APIDataSource,
}


def get_data_source(source_type: str, params: dict) -> BaseDataSource:
    """Factory function to get a data source instance."""
    if source_type not in _DATA_SOURCE_REGISTRY:
        raise ValueError(f"Unknown data source type: {source_type}")
    
    return _DATA_SOURCE_REGISTRY[source_type](**params)


def register_data_source(source_type: str, source_class: type):
    """Register a new data source type."""
    _DATA_SOURCE_REGISTRY[source_type] = source_class


__all__ = [
    "BaseDataSource",
    "RSSDataSource",
    "JiraDataSource",
    "APIDataSource",
    "get_data_source",
    "register_data_source",
]

