# High-Level Design Document

## 🏗️ Architecture Overview

Mantis is a modular, plugin-based system designed to ingest data from various sources, intelligently chunk documents, and index them into a vector store for semantic search capabilities.

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                      Mantis System                           │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Data       │    │   Chunking   │    │   Vector     │  │
│  │   Sources    │───▶│   Plugins    │───▶│   Store      │  │
│  │   (Plugins)  │    │   (Plugins)  │    │   (FAISS)    │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         └────────────────────┴────────────────────┘          │
│                            │                                 │
│                    ┌───────▼────────┐                        │
│                    │ Orchestrator  │                        │
│                    │   (Core)      │                        │
│                    └───────────────┘                        │
│                            │                                 │
│                    ┌───────▼────────┐                        │
│                    │ Configuration  │                        │
│                    │   (YAML)       │                        │
│                    └────────────────┘                        │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow

1. **Configuration Loading**: System loads configuration from YAML file
2. **Component Initialization**: 
   - Data source plugins are instantiated
   - Chunking plugins are instantiated
   - Vector store is initialized
3. **Data Ingestion**: 
   - Each enabled data source fetches documents
   - Documents are saved to disk (with size limits)
4. **Chunking**: 
   - Saved documents are read and chunked using configured chunker
   - Chunks include metadata for traceability
5. **Indexing**: 
   - Chunks are embedded using sentence transformers
   - Embeddings are indexed into FAISS vector store
6. **Search**: 
   - User queries are embedded and searched against the index
   - Results are returned with relevance scores

## 🧩 Plugin Architecture

### Data Source Plugins

Data sources are pluggable components that implement the `BaseDataSource` interface:

- **RSS Source**: Fetches content from RSS/Atom feeds
- **JIRA/JSM Source**: Queries JIRA/JSM using JQL
- **API Source**: Generic REST API data source

**Key Features:**
- Each plugin is independently configurable
- Multiple sources can run in parallel
- Sources can be enabled/disabled via configuration
- New sources can be added by implementing `BaseDataSource`

### Chunking Plugins

Chunking strategies are pluggable components that implement the `BaseChunker` interface:

- **Fixed-Length Chunker**: Simple character-based splitting
- **Recursive Chunker**: Hierarchical splitting using separators
- **Structural Chunker**: Structure-aware splitting (headers, sections, etc.)

**Key Features:**
- Multiple chunkers can be configured
- First enabled chunker is used (configurable)
- Chunkers preserve metadata
- Chunk size and overlap are configurable

## 📊 Key Design Decisions

### 1. Plugin-Based Architecture
- **Rationale**: Enables easy extension without modifying core code
- **Benefit**: New data sources and chunkers can be added via configuration

### 2. Configuration-Driven
- **Rationale**: Separates configuration from code
- **Benefit**: Easy to adapt to different use cases without code changes

### 3. File Size Limits
- **Rationale**: Prevents memory issues with large documents
- **Benefit**: System can handle documents of any size

### 4. FAISS Vector Store
- **Rationale**: Efficient similarity search for large-scale data
- **Benefit**: Fast semantic search with minimal memory footprint

### 5. Sentence Transformers
- **Rationale**: State-of-the-art embeddings without API dependencies
- **Benefit**: Works offline, no external API costs

## 🔌 Extension Points

### Adding a New Data Source

1. Create a class inheriting from `BaseDataSource`
2. Implement `fetch()` and `validate_config()` methods
3. Register in `data_sources/__init__.py`
4. Add configuration to `config.yaml`

### Adding a New Chunker

1. Create a class inheriting from `BaseChunker`
2. Implement `chunk()` method
3. Register in `chunkers/__init__.py`
4. Add configuration to `config.yaml`

### Adding a New Vector Store

1. Create a class implementing vector store interface
2. Implement `add_documents()` and `search()` methods
3. Update orchestrator to support new store type
4. Add configuration options

## 🎯 Use Cases

1. **Help Forum Indexing**: Index community forums for semantic search
2. **Knowledge Base Search**: Make internal documentation searchable
3. **Issue Tracking Search**: Search through resolved issues and solutions
4. **API Documentation Search**: Index and search API documentation

## 🔒 Security Considerations

- API tokens and credentials stored in configuration (consider using environment variables)
- File system access limited to configured directories
- No network access required after initial ingestion (offline search)

## 📈 Scalability

- **Horizontal Scaling**: Multiple instances can process different data sources
- **Vertical Scaling**: FAISS supports large indices (millions of vectors)
- **Incremental Updates**: New documents can be added without rebuilding entire index

## 🧪 Testing Strategy

- Unit tests for each plugin type
- Integration tests for full pipeline
- Configuration validation tests
- Performance tests for large-scale data

