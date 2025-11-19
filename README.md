# 🦗 Mantis - Data Source to Vector Store Project

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 🎯 What is Mantis?

Ever wished you could **instantly find that one solution** buried deep in your help forums, JIRA tickets, or documentation? 🕵️‍♂️ Well, **Mantis is here to save the day!** 🦸‍♂️ This nifty little project is like having a **super-smart librarian** 📚 who reads everything, remembers it perfectly, and can find exactly what you need in milliseconds! ⚡ 

Mantis **gobbles up data** from RSS feeds, JIRA queries, APIs, and more 🍽️, **chops it into smart chunks** 🪓 (because size matters, but context matters more!), **transforms it into magical vectors** ✨ using state-of-the-art embeddings, and **stores it in a lightning-fast FAISS index** 🚀. Then, when you ask a question, it performs **semantic search** 🎯 to find the most relevant answers—no more scrolling through endless forum threads! 🎉

**Perfect for**: Indexing help forums, knowledge bases, support tickets, documentation, or any text-based content you want to make searchable with the power of AI! 🤖💡

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Plugin System](#-plugin-system)
- [Documentation](#-documentation)
- [Contributing](#-contributing)

## ✨ Features

### 🔌 Plugin-Based Architecture
- **Data Source Plugins**: RSS feeds, JIRA/JSM queries, REST APIs, and more
- **Chunking Plugins**: Fixed-length, recursive, and structural chunking strategies
- **Easy Extension**: Add new plugins without modifying core code

### 📊 Multiple Data Sources
- **RSS/Atom Feeds**: Index content from RSS feeds (e.g., Atlassian Community)
- **JIRA/JSM**: Query and index issues using JQL
- **REST APIs**: Generic API data source with JSONPath support
- **Extensible**: Add custom data sources via plugin interface

### 🧩 Intelligent Chunking
- **Fixed-Length**: Simple character-based splitting
- **Recursive**: Hierarchical splitting using separators (paragraphs → sentences → words)
- **Structural**: Structure-aware splitting (headers, sections, code blocks)

### 🔍 Semantic Search
- **FAISS Vector Store**: Efficient similarity search
- **Sentence Transformers**: State-of-the-art embeddings
- **In-Memory Search**: Fast query responses
- **Metadata Preservation**: Track source and context for each chunk

### ⚙️ Configuration-Driven
- **YAML Configuration**: Easy to configure without code changes
- **Multiple Sources**: Configure multiple data sources simultaneously
- **Flexible Chunking**: Choose chunking strategy per use case

## 🏗️ Architecture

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

For detailed architecture documentation, see:
- [High-Level Design](docs/high_level_design.md) 📐
- [Low-Level Design](docs/low_level_design.md) 🔧

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install from Source

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/mantis.git
   cd mantis
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   Or install as a package:
   ```bash
   pip install -e .
   ```

### Dependencies

- `pyyaml` - Configuration management
- `numpy` - Numerical operations
- `feedparser` - RSS feed parsing
- `requests` - HTTP requests
- `faiss-cpu` - Vector similarity search
- `sentence-transformers` - Text embeddings
- `torch` - Deep learning framework (for embeddings)
- `jsonpath-ng` - JSONPath support (optional)

## 🎯 Quick Start

### 1. Configure Data Sources

Edit `config/config.yaml`:

```yaml
data_sources:
  - type: rss
    name: atlassian_community
    enabled: true
    params:
      url: "https://community.atlassian.com/feeds/all.rss"
```

### 2. Run the Pipeline

```bash
python main.py --run
```

This will:
1. ✅ Fetch data from configured sources
2. ✅ Save documents to disk (max 10 MB per file)
3. ✅ Chunk documents using configured chunker
4. ✅ Index chunks into FAISS vector store

### 3. Search

```bash
python main.py --search "How do I configure JIRA?" --top-k 5
```

## ⚙️ Configuration

### Configuration File Structure

The `config/config.yaml` file contains all system settings:

```yaml
# Data Sources
data_sources:
  - type: rss                    # Plugin type
    name: atlassian_community     # Unique name
    enabled: true                 # Enable/disable
    params:                       # Plugin-specific params
      url: "https://..."

# Chunkers
chunkers:
  - type: recursive               # Plugin type
    name: recursive_chunker       # Unique name
    enabled: true                 # Enable/disable
    params:                       # Plugin-specific params
      chunk_size: 1000
      chunk_overlap: 200

# Vector Store
vector_store:
  type: faiss
  index_path: "vector_index"
  embedding_model: "sentence-transformers/all-MiniLM-L6-v2"
  dimension: 384

# Storage
storage:
  output_dir: "data"
  max_file_size_mb: 10
```

### Example Configurations

#### RSS Feed
```yaml
- type: rss
  name: community_feed
  enabled: true
  params:
    url: "https://community.atlassian.com/feeds/all.rss"
```

#### JIRA/JSM
```yaml
- type: jira
  name: jira_issues
  enabled: true
  params:
    server_url: "https://your-domain.atlassian.net"
    jql_query: "project = PROJ AND status = Resolved"
    username: "your-email@example.com"
    api_token: "your-api-token"
```

#### REST API
```yaml
- type: api
  name: custom_api
  enabled: true
  params:
    url: "https://api.example.com/data"
    method: "GET"
    headers:
      "Content-Type": "application/json"
    auth:
      type: "bearer"
      token: "your-token"
    data_extractor: "$.items"  # JSONPath expression
```

## 📖 Usage

### Command-Line Interface

```bash
# Run full pipeline (ingest + index)
python main.py --run

# Ingest data only
python main.py --ingest

# Index existing documents
python main.py --index

# Search
python main.py --search "your query" --top-k 10

# Use custom config file
python main.py --config custom_config.yaml --run
```

### Programmatic Usage

```python
from mantis.core.config import Config
from mantis.core.orchestrator import Orchestrator

# Load configuration
config = Config.from_yaml("config/config.yaml")

# Initialize orchestrator
orchestrator = Orchestrator(config)

# Run full pipeline
results = orchestrator.run_full_pipeline()

# Search
results = orchestrator.search("How do I configure JIRA?", top_k=5)
for result in results:
    print(f"Score: {result['score']}")
    print(f"Text: {result['text'][:200]}...")
```

## 🔌 Plugin System

### Adding a Custom Data Source

1. **Create a new plugin file** (e.g., `mantis/data_sources/custom.py`):

```python
from mantis.data_sources.base import BaseDataSource, Document

class CustomDataSource(BaseDataSource):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize your data source
    
    def validate_config(self) -> bool:
        # Validate configuration
        return True
    
    def fetch(self) -> List[Document]:
        # Fetch and return documents
        return [Document(...)]
```

2. **Register the plugin** in `mantis/data_sources/__init__.py`:

```python
from .custom import CustomDataSource

_DATA_SOURCE_REGISTRY["custom"] = CustomDataSource
```

3. **Add to configuration**:

```yaml
data_sources:
  - type: custom
    name: my_custom_source
    enabled: true
    params:
      # Your custom parameters
```

### Adding a Custom Chunker

1. **Create a new plugin file** (e.g., `mantis/chunkers/custom.py`):

```python
from mantis.chunkers.base import BaseChunker, Chunk

class CustomChunker(BaseChunker):
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        # Implement your chunking logic
        return [Chunk(...)]
```

2. **Register the plugin** in `mantis/chunkers/__init__.py`

3. **Add to configuration**

## 📚 Documentation

- **[High-Level Design](docs/high_level_design.md)** - System architecture and design decisions
- **[Low-Level Design](docs/low_level_design.md)** - Detailed component design and implementation
- **[Chunkers Study Guide](docs/chunkers_study.md)** - Comprehensive study of chunking strategies
- **[Vector Store Comparison](docs/vector_store_comparison.md)** - Detailed comparison of vector store options
- **[Observability Guide](docs/observability_guide.md)** - Complete observability system documentation
- **[Python __init__.py Explanation](docs/python_init_file_explanation.md)** - Understanding Python package structure
- **[LLM Instructions](llm-instructs.txt)** - Development instructions and requirements

## 🎯 Use Cases

- **Help Forum Indexing**: Index community forums (e.g., Atlassian Community) for semantic search
- **Knowledge Base Search**: Make internal documentation searchable
- **Issue Tracking Search**: Search through resolved issues and solutions
- **API Documentation Search**: Index and search API documentation
- **Support Ticket Analysis**: Index and search historical support tickets

## 🔧 Development

### Project Structure

```
mantis/
├── mantis/              # Main package
│   ├── core/           # Core orchestration
│   ├── data_sources/   # Data source plugins
│   ├── chunkers/       # Chunking plugins
│   ├── vector_store/   # Vector store implementation
│   └── utils/          # Utility modules
├── config/             # Configuration files
├── docs/               # Documentation
├── tests/              # Test files
├── main.py             # CLI entry point
├── requirements.txt    # Dependencies
└── setup.py            # Package setup
```

### Running Tests

```bash
# Install test dependencies
pip install -r requirements.txt

# Run tests (when implemented)
pytest tests/
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [FAISS](https://github.com/facebookresearch/faiss) - Vector similarity search
- [Sentence Transformers](https://www.sbert.net/) - Text embeddings
- [Feedparser](https://github.com/kurtmckee/feedparser) - RSS feed parsing

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Made with ❤️ for semantic search**

