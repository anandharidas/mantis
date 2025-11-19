"""Main orchestration module for data ingestion and indexing pipeline."""

from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

from .config import Config
from ..data_sources.base import BaseDataSource
from ..data_sources import get_data_source
from ..chunkers.base import BaseChunker
from ..chunkers import get_chunker
from ..vector_store.faiss_store import FAISSVectorStore
from ..utils.file_handler import FileHandler

logger = logging.getLogger(__name__)


class Orchestrator:
    """Orchestrates the entire pipeline from data source to vector store."""
    
    def __init__(self, config: Config):
        """Initialize orchestrator with configuration."""
        self.config = config
        self.data_sources: Dict[str, BaseDataSource] = {}
        self.chunkers: Dict[str, BaseChunker] = {}
        self.vector_store: Optional[FAISSVectorStore] = None
        self.file_handler = FileHandler(
            output_dir=config.storage.output_dir,
            max_file_size_mb=config.storage.max_file_size_mb
        )
        
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all components based on configuration."""
        # Initialize data sources
        for ds_config in self.config.data_sources:
            if ds_config.enabled:
                try:
                    data_source = get_data_source(ds_config.type, ds_config.params)
                    self.data_sources[ds_config.name] = data_source
                    logger.info(f"Initialized data source: {ds_config.name} ({ds_config.type})")
                except Exception as e:
                    logger.error(f"Failed to initialize data source {ds_config.name}: {e}")
        
        # Initialize chunkers
        for ch_config in self.config.chunkers:
            if ch_config.enabled:
                try:
                    chunker = get_chunker(ch_config.type, ch_config.params)
                    self.chunkers[ch_config.name] = chunker
                    logger.info(f"Initialized chunker: {ch_config.name} ({ch_config.type})")
                except Exception as e:
                    logger.error(f"Failed to initialize chunker {ch_config.name}: {e}")
        
        # Initialize vector store
        try:
            self.vector_store = FAISSVectorStore(
                index_path=self.config.vector_store.index_path,
                embedding_model=self.config.vector_store.embedding_model,
                dimension=self.config.vector_store.dimension
            )
            logger.info("Initialized vector store")
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
    
    def ingest(self) -> Dict[str, Any]:
        """Ingest data from all configured data sources."""
        results = {
            "total_files": 0,
            "total_chunks": 0,
            "sources": {}
        }
        
        for name, data_source in self.data_sources.items():
            logger.info(f"Processing data source: {name}")
            try:
                # Fetch data from source
                documents = data_source.fetch()
                logger.info(f"Fetched {len(documents)} documents from {name}")
                
                # Save documents to files
                saved_files = []
                for doc in documents:
                    file_path = self.file_handler.save_document(doc, source_name=name)
                    if file_path:
                        saved_files.append(file_path)
                
                results["sources"][name] = {
                    "documents": len(documents),
                    "files": len(saved_files),
                    "file_paths": saved_files
                }
                results["total_files"] += len(saved_files)
                
            except Exception as e:
                logger.error(f"Error processing data source {name}: {e}")
                results["sources"][name] = {"error": str(e)}
        
        return results
    
    def chunk_and_index(self, source_name: Optional[str] = None) -> Dict[str, Any]:
        """Chunk files and index them into vector store."""
        if not self.vector_store:
            raise RuntimeError("Vector store not initialized")
        
        if not self.chunkers:
            raise RuntimeError("No chunkers configured")
        
        results = {
            "total_chunks": 0,
            "indexed_chunks": 0,
            "sources": {}
        }
        
        # Get files to process
        data_dir = Path(self.config.storage.output_dir)
        if not data_dir.exists():
            logger.warning(f"Data directory does not exist: {data_dir}")
            return results
        
        # Process files by source
        source_dirs = [d for d in data_dir.iterdir() if d.is_dir()] if not source_name else [data_dir / source_name]
        
        for source_dir in source_dirs:
            if not source_dir.is_dir():
                continue
            
            source_name = source_dir.name
            logger.info(f"Processing files from source: {source_name}")
            
            files = list(source_dir.glob("*.txt"))
            chunks_for_source = []
            
            for file_path in files:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Use first enabled chunker (or allow config to specify)
                    chunker_name = list(self.chunkers.keys())[0]
                    chunker = self.chunkers[chunker_name]
                    
                    # Chunk the content
                    chunks = chunker.chunk(content, metadata={"file": str(file_path)})
                    chunks_for_source.extend(chunks)
                    logger.info(f"Chunked {file_path} into {len(chunks)} chunks")
                    
                except Exception as e:
                    logger.error(f"Error processing file {file_path}: {e}")
            
            # Index chunks into vector store
            if chunks_for_source:
                indexed = self.vector_store.add_documents(chunks_for_source)
                results["indexed_chunks"] += indexed
                results["total_chunks"] += len(chunks_for_source)
                results["sources"][source_name] = {
                    "chunks": len(chunks_for_source),
                    "indexed": indexed
                }
        
        return results
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Perform semantic search on the vector store."""
        if not self.vector_store:
            raise RuntimeError("Vector store not initialized")
        
        return self.vector_store.search(query, top_k=top_k)
    
    def run_full_pipeline(self) -> Dict[str, Any]:
        """Run the complete pipeline: ingest -> chunk -> index."""
        logger.info("Starting full pipeline execution")
        
        # Step 1: Ingest data
        ingest_results = self.ingest()
        logger.info(f"Ingestion complete: {ingest_results['total_files']} files created")
        
        # Step 2: Chunk and index
        index_results = self.chunk_and_index()
        logger.info(f"Indexing complete: {index_results['indexed_chunks']} chunks indexed")
        
        return {
            "ingestion": ingest_results,
            "indexing": index_results
        }

