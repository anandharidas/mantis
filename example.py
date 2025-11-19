#!/usr/bin/env python3
"""
Example script demonstrating how to use Mantis programmatically.
"""

import logging
from mantis.core.config import Config
from mantis.core.orchestrator import Orchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    """Example usage of Mantis."""
    
    # Load configuration
    print("Loading configuration...")
    config = Config.from_yaml("config/config.yaml")
    
    # Initialize orchestrator
    print("Initializing orchestrator...")
    orchestrator = Orchestrator(config)
    
    # Option 1: Run full pipeline
    print("\n=== Running Full Pipeline ===")
    results = orchestrator.run_full_pipeline()
    print(f"Ingestion: {results['ingestion']['total_files']} files created")
    print(f"Indexing: {results['indexing']['indexed_chunks']} chunks indexed")
    
    # Save vector store
    orchestrator.vector_store.save()
    print("Vector store saved")
    
    # Option 2: Search
    print("\n=== Performing Search ===")
    query = "How do I configure JIRA?"
    results = orchestrator.search(query, top_k=3)
    
    print(f"\nSearch results for: '{query}'")
    for i, result in enumerate(results, 1):
        print(f"\n--- Result {i} (Score: {result['score']:.4f}) ---")
        print(f"Text: {result['text'][:200]}...")
        if result.get('metadata'):
            print(f"Source: {result['metadata'].get('file', 'N/A')}")
    
    # Option 3: Get vector store statistics
    print("\n=== Vector Store Statistics ===")
    stats = orchestrator.vector_store.get_stats()
    print(f"Total documents: {stats['total_documents']}")
    print(f"Embedding dimension: {stats['dimension']}")
    print(f"Embedding model: {stats['embedding_model']}")

if __name__ == "__main__":
    main()

