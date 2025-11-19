# Low-Level Design Document

## 📦 Package Structure

```
mantis/
├── __init__.py                 # Package initialization
├── core/                       # Core orchestration
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   └── orchestrator.py        # Main pipeline orchestrator
├── data_sources/              # Data source plugins
│   ├── __init__.py            # Plugin registry
│   ├── base.py                # BaseDataSource abstract class
│   ├── rss.py                 # RSS feed source
│   ├── jira.py                # JIRA/JSM source
│   └── api.py                 # Generic API source
├── chunkers/                  # Chunking plugins
│   ├── __init__.py            # Plugin registry
│   ├── base.py                # BaseChunker abstract class
│   ├── fixed_length.py        # Fixed-length chunker
│   ├── recursive.py           # Recursive chunker
│   └── structural.py          # Structural chunker
├── vector_store/              # Vector store implementation
│   ├── __init__.py
│   ├── embeddings.py          # Embedding model wrapper
│   └── faiss_store.py         # FAISS vector store
└── utils/                     # Utility modules
    ├── __init__.py
    └── file_handler.py        # File operations
```

## 🔍 Detailed Component Design

### Core Module

#### `config.py`

**Purpose**: Configuration management and validation

**Key Classes**:
- `DataSourceConfig`: Configuration for data source plugins
- `ChunkerConfig`: Configuration for chunking plugins
- `VectorStoreConfig`: Vector store settings
- `StorageConfig`: File storage settings
- `Config`: Main configuration container

**Key Methods**:
- `Config.from_yaml()`: Load configuration from YAML file
- `Config.to_dict()`: Serialize configuration to dictionary

**Design Patterns**:
- Dataclasses for type safety
- Factory pattern for creating config objects

#### `orchestrator.py`

**Purpose**: Orchestrates the entire pipeline

**Key Class**: `Orchestrator`

**Key Methods**:
- `__init__()`: Initialize all components
- `ingest()`: Fetch data from all sources
- `chunk_and_index()`: Chunk documents and index into vector store
- `search()`: Perform semantic search
- `run_full_pipeline()`: Execute complete pipeline

**Design Patterns**:
- Facade pattern: Simplifies complex subsystem interactions
- Strategy pattern: Pluggable data sources and chunkers

### Data Sources Module

#### `base.py`

**Purpose**: Abstract base class for all data sources

**Key Classes**:
- `Document`: Data structure representing a document
- `BaseDataSource`: Abstract base class

**Key Methods**:
- `fetch()`: Abstract method to fetch documents
- `validate_config()`: Abstract method to validate configuration

**Design Patterns**:
- Template method pattern
- Factory pattern (via registry)

#### `rss.py`

**Purpose**: RSS/Atom feed data source

**Dependencies**: `feedparser`

**Key Methods**:
- `fetch()`: Parse RSS feed and extract entries

**Data Flow**:
1. Parse RSS feed URL
2. Extract entries (title, description, link)
3. Convert to `Document` objects

#### `jira.py`

**Purpose**: JIRA/JSM data source using JQL

**Dependencies**: `requests`

**Key Methods**:
- `fetch()`: Execute JQL query and fetch issues
- `_extract_text_from_jira_content()`: Extract text from JIRA's structured format

**Data Flow**:
1. Authenticate with JIRA API
2. Execute JQL query with pagination
3. Extract issue fields (summary, description, comments)
4. Convert to `Document` objects

**Authentication**:
- Supports username/API token authentication
- Can be extended for OAuth

#### `api.py`

**Purpose**: Generic REST API data source

**Dependencies**: `requests`, `jsonpath-ng` (optional)

**Key Methods**:
- `fetch()`: Make API request and extract data
- `_extract_data()`: Extract data array using JSONPath
- `_convert_to_document()`: Convert API response to Document

**Features**:
- Supports GET, POST, PUT, PATCH methods
- Bearer token authentication
- JSONPath for data extraction
- Flexible document conversion

### Chunkers Module

#### `base.py`

**Purpose**: Abstract base class for all chunkers

**Key Classes**:
- `Chunk`: Data structure representing a text chunk
- `BaseChunker`: Abstract base class

**Key Methods**:
- `chunk()`: Abstract method to chunk text

**Design Patterns**:
- Strategy pattern
- Factory pattern (via registry)

#### `fixed_length.py`

**Purpose**: Simple fixed-length chunking

**Algorithm**:
1. Split text into chunks of `chunk_size` characters
2. Apply `chunk_overlap` between consecutive chunks
3. Preserve metadata in each chunk

**Parameters**:
- `chunk_size`: Size of each chunk (default: 1000)
- `chunk_overlap`: Overlap between chunks (default: 200)

#### `recursive.py`

**Purpose**: Hierarchical text splitting

**Algorithm**:
1. Try separators in order of preference
2. Split text using first matching separator
3. If chunk exceeds size, recursively split sub-chunks
4. Apply overlap between chunks

**Parameters**:
- `chunk_size`: Target chunk size (default: 1000)
- `chunk_overlap`: Overlap between chunks (default: 200)
- `separators`: List of separators (default: `["\n\n", "\n", ". ", " ", ""]`)

**Separator Priority**:
1. Paragraph breaks (`\n\n`)
2. Line breaks (`\n`)
3. Sentences (`. `)
4. Words (` `)
5. Characters (fallback)

#### `structural.py`

**Purpose**: Structure-aware chunking

**Algorithm**:
1. Identify structural break points (headers, sections, etc.)
2. Split text at break points
3. If chunk exceeds max size, split further
4. Preserve document structure

**Parameters**:
- `max_chunk_size`: Maximum chunk size (default: 2000)
- `structure_patterns`: Regex patterns for structural elements

**Patterns**:
- Markdown headers: `^#{1,6}\s+.+$`
- Section separators: `^==+\s*$`
- Code blocks: `^````
- HTML headers: `^<h[1-6]>`

### Vector Store Module

#### `embeddings.py`

**Purpose**: Embedding model wrapper

**Key Class**: `EmbeddingModel`

**Dependencies**: `sentence-transformers`

**Key Methods**:
- `encode()`: Encode list of texts
- `encode_single()`: Encode single text
- `dimension`: Property returning embedding dimension

**Model**: Uses SentenceTransformer models (default: `all-MiniLM-L6-v2`)

#### `faiss_store.py`

**Purpose**: FAISS-based vector store

**Key Class**: `FAISSVectorStore`

**Dependencies**: `faiss-cpu`, `numpy`

**Key Methods**:
- `add_documents()`: Add chunks to index
- `search()`: Search for similar documents
- `save()`: Persist index to disk
- `get_stats()`: Get index statistics

**Index Type**: `IndexFlatL2` (Euclidean distance)

**Persistence**:
- Index saved as `index.faiss`
- Document metadata saved as `documents.json`

**Search Algorithm**:
1. Encode query using embedding model
2. Search FAISS index for nearest neighbors
3. Return top-k results with distances
4. Include document metadata in results

### Utils Module

#### `file_handler.py`

**Purpose**: File operations for document storage

**Key Class**: `FileHandler`

**Key Methods**:
- `save_document()`: Save document to file with size limits

**Features**:
- Enforces maximum file size (default: 10 MB)
- Creates source-specific directories
- Generates unique filenames
- Handles encoding issues

## 🔄 Sequence Diagrams

### Full Pipeline Execution

```
User -> Orchestrator: run_full_pipeline()
Orchestrator -> DataSource: fetch()
DataSource -> FileHandler: save_document()
FileHandler -> Disk: Write file
Orchestrator -> FileHandler: Read files
Orchestrator -> Chunker: chunk()
Chunker -> Orchestrator: List[Chunk]
Orchestrator -> FAISSVectorStore: add_documents()
FAISSVectorStore -> EmbeddingModel: encode()
EmbeddingModel -> FAISSVectorStore: embeddings
FAISSVectorStore -> FAISS: add()
FAISSVectorStore -> Disk: save()
```

### Search Operation

```
User -> Orchestrator: search(query)
Orchestrator -> FAISSVectorStore: search(query)
FAISSVectorStore -> EmbeddingModel: encode_single(query)
EmbeddingModel -> FAISSVectorStore: query_embedding
FAISSVectorStore -> FAISS: search(query_embedding, k)
FAISS -> FAISSVectorStore: distances, indices
FAISSVectorStore -> Orchestrator: results
Orchestrator -> User: results
```

## 🗄️ Data Structures

### Document

```python
@dataclass
class Document:
    title: str
    content: str
    source: str
    metadata: Dict[str, Any]
```

### Chunk

```python
@dataclass
class Chunk:
    text: str
    metadata: Dict[str, Any]
    chunk_id: str
```

## 🔐 Error Handling

- **Configuration Errors**: Validated at startup, fail fast
- **Data Source Errors**: Logged, continue with other sources
- **Chunking Errors**: Logged, skip problematic documents
- **Vector Store Errors**: Logged, return empty results

## 📊 Performance Considerations

- **Embedding Generation**: Batch processing for efficiency
- **FAISS Index**: In-memory for fast search
- **File I/O**: Asynchronous where possible
- **Memory Management**: Chunk size limits prevent OOM

## 🧪 Testing Interfaces

- **Mock Data Sources**: For testing without external dependencies
- **Mock Chunkers**: For testing chunking logic
- **Mock Vector Store**: For testing search logic
- **Integration Tests**: Full pipeline with sample data

