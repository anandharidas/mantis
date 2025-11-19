#!/usr/bin/env python3
"""
Main entry point for the Mantis project.

This script orchestrates the entire pipeline from data ingestion
to vector store indexing and provides a CLI interface for searching.
"""

import argparse
import logging
import sys
from pathlib import Path

from mantis.core.config import Config
from mantis.core.orchestrator import Orchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Mantis - Data Source to Vector Store Pipeline"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--ingest",
        action="store_true",
        help="Ingest data from configured sources"
    )
    parser.add_argument(
        "--index",
        action="store_true",
        help="Chunk and index documents into vector store"
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Run full pipeline (ingest + index)"
    )
    parser.add_argument(
        "--search",
        type=str,
        help="Search query string"
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of search results to return (default: 5)"
    )
    
    args = parser.parse_args()
    
    # Load configuration
    try:
        config = Config.from_yaml(args.config)
        logger.info(f"Loaded configuration from {args.config}")
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        sys.exit(1)
    
    # Initialize orchestrator
    try:
        orchestrator = Orchestrator(config)
    except Exception as e:
        logger.error(f"Failed to initialize orchestrator: {e}")
        sys.exit(1)
    
    # Execute requested operations
    if args.run:
        # Run full pipeline
        logger.info("Running full pipeline...")
        results = orchestrator.run_full_pipeline()
        logger.info("Pipeline completed successfully")
        print("\n=== Pipeline Results ===")
        print(f"Ingestion: {results['ingestion']['total_files']} files created")
        print(f"Indexing: {results['indexing']['indexed_chunks']} chunks indexed")
        
        # Save vector store
        orchestrator.vector_store.save()
        
    elif args.ingest:
        # Ingest only
        logger.info("Ingesting data...")
        results = orchestrator.ingest()
        logger.info(f"Ingestion complete: {results['total_files']} files created")
        print("\n=== Ingestion Results ===")
        for source, stats in results['sources'].items():
            if 'error' in stats:
                print(f"{source}: ERROR - {stats['error']}")
            else:
                print(f"{source}: {stats['documents']} documents, {stats['files']} files")
    
    elif args.index:
        # Index only
        logger.info("Indexing documents...")
        results = orchestrator.chunk_and_index()
        logger.info(f"Indexing complete: {results['indexed_chunks']} chunks indexed")
        print("\n=== Indexing Results ===")
        print(f"Total chunks: {results['total_chunks']}")
        print(f"Indexed chunks: {results['indexed_chunks']}")
        for source, stats in results['sources'].items():
            print(f"{source}: {stats['chunks']} chunks, {stats['indexed']} indexed")
        
        # Save vector store
        orchestrator.vector_store.save()
    
    elif args.search:
        # Search
        logger.info(f"Searching for: {args.search}")
        results = orchestrator.search(args.search, top_k=args.top_k)
        
        if not results:
            print("No results found.")
        else:
            print(f"\n=== Search Results (Top {len(results)}) ===")
            for i, result in enumerate(results, 1):
                print(f"\n--- Result {i} (Score: {result['score']:.4f}) ---")
                print(f"Chunk ID: {result.get('chunk_id', 'N/A')}")
                print(f"Text: {result['text'][:200]}...")
                if result.get('metadata'):
                    print(f"Metadata: {result['metadata']}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

