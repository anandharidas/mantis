"""Configuration management for the Mantis project."""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class DataSourceConfig:
    """Configuration for a data source plugin."""
    type: str  # rss, jira, api, etc.
    name: str
    params: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class ChunkerConfig:
    """Configuration for a chunking plugin."""
    type: str  # fixed_length, recursive, structural
    name: str
    params: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class VectorStoreConfig:
    """Configuration for vector store."""
    type: str = "faiss"
    index_path: str = "vector_index"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    dimension: int = 384


@dataclass
class StorageConfig:
    """Configuration for file storage."""
    output_dir: str = "data"
    max_file_size_mb: int = 10


@dataclass
class Config:
    """Main configuration class."""
    data_sources: list[DataSourceConfig] = field(default_factory=list)
    chunkers: list[ChunkerConfig] = field(default_factory=list)
    vector_store: VectorStoreConfig = field(default_factory=VectorStoreConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    
    @classmethod
    def from_yaml(cls, config_path: str) -> "Config":
        """Load configuration from YAML file."""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_file, 'r') as f:
            data = yaml.safe_load(f)
        
        # Parse data sources
        data_sources = [
            DataSourceConfig(**ds) for ds in data.get("data_sources", [])
        ]
        
        # Parse chunkers
        chunkers = [
            ChunkerConfig(**ch) for ch in data.get("chunkers", [])
        ]
        
        # Parse vector store config
        vs_config = data.get("vector_store", {})
        vector_store = VectorStoreConfig(**vs_config)
        
        # Parse storage config
        storage_config = data.get("storage", {})
        storage = StorageConfig(**storage_config)
        
        return cls(
            data_sources=data_sources,
            chunkers=chunkers,
            vector_store=vector_store,
            storage=storage
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "data_sources": [
                {
                    "type": ds.type,
                    "name": ds.name,
                    "params": ds.params,
                    "enabled": ds.enabled
                }
                for ds in self.data_sources
            ],
            "chunkers": [
                {
                    "type": ch.type,
                    "name": ch.name,
                    "params": ch.params,
                    "enabled": ch.enabled
                }
                for ch in self.chunkers
            ],
            "vector_store": {
                "type": self.vector_store.type,
                "index_path": self.vector_store.index_path,
                "embedding_model": self.vector_store.embedding_model,
                "dimension": self.vector_store.dimension
            },
            "storage": {
                "output_dir": self.storage.output_dir,
                "max_file_size_mb": self.storage.max_file_size_mb
            }
        }

