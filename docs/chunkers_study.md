# Chunkers Module - Comprehensive Study Guide

## 📚 Table of Contents
1. [Introduction](#introduction)
2. [Base Architecture](#base-architecture)
3. [Implemented Chunking Strategies](#implemented-chunking-strategies)
4. [Alternative Chunking Strategies](#alternative-chunking-strategies)
5. [Performance Comparison](#performance-comparison)
6. [Use Case Recommendations](#use-case-recommendations)
7. [Implementation Details](#implementation-details)

---

## Introduction

Text chunking is a critical preprocessing step in RAG (Retrieval-Augmented Generation) systems and semantic search applications. The chunkers module provides a plugin-based architecture for implementing various text chunking strategies, each optimized for different document types and use cases.

### Why Chunking Matters

- **Context Window Limits**: LLMs and embedding models have token/character limits
- **Semantic Coherence**: Chunks should preserve semantic meaning
- **Retrieval Quality**: Well-chunked documents improve search relevance
- **Processing Efficiency**: Smaller chunks enable parallel processing

---

## Base Architecture

### `BaseChunker` Abstract Class

```python
class BaseChunker(ABC):
    @abstractmethod
    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Chunk]:
        pass
```

**Key Design Principles:**
- **Abstract Base Class (ABC)**: Enforces interface contract
- **Plugin Architecture**: Easy to extend with new strategies
- **Metadata Preservation**: Maintains context through chunking process
- **Type Safety**: Returns structured `Chunk` objects

### `Chunk` Data Structure

```python
@dataclass
class Chunk:
    text: str                    # The actual chunk content
    metadata: Dict[str, Any]     # Source metadata (file, source, etc.)
    chunk_id: str                # Unique identifier
```

**Benefits:**
- **Traceability**: Track chunk origin
- **Context Preservation**: Maintain document relationships
- **Debugging**: Easy to identify problematic chunks

---

## Implemented Chunking Strategies

### 1. Fixed-Length Chunker (`FixedLengthChunker`)

#### Overview
Splits text into fixed-size chunks with configurable overlap. The simplest and fastest chunking strategy.

#### Algorithm
```
1. Start at position 0
2. Extract chunk of size `chunk_size`
3. Move start position by (chunk_size - chunk_overlap)
4. Repeat until end of text
```

#### Parameters
- **`chunk_size`** (default: 1000): Character count per chunk
- **`chunk_overlap`** (default: 200): Overlapping characters between chunks

#### Code Flow
```python
while start < len(text):
    end = start + chunk_size
    chunk_text = text[start:end]
    # Create chunk
    start = end - chunk_overlap  # Overlap for context
```

#### Advantages
✅ **Fastest**: O(n) time complexity, minimal processing  
✅ **Predictable**: Consistent chunk sizes  
✅ **Memory Efficient**: No additional data structures  
✅ **Simple**: Easy to understand and debug  

#### Disadvantages
❌ **Semantic Breaks**: May split sentences/paragraphs mid-way  
❌ **Context Loss**: Fixed boundaries ignore document structure  
❌ **Poor for Structured Text**: Not ideal for code, tables, lists  

#### Best Use Cases
- Plain text documents
- When speed is critical
- Uniform document structure
- Large-scale batch processing

#### Performance Metrics
- **Time Complexity**: O(n) where n = text length
- **Space Complexity**: O(n) for output chunks
- **Processing Speed**: ~10-50 MB/s (depends on text complexity)

---

### 2. Recursive Chunker (`RecursiveChunker`)

#### Overview
Hierarchically splits text using a priority list of separators. Tries to preserve semantic boundaries by attempting larger separators first.

#### Algorithm
```
1. Try separators in priority order: ["\n\n", "\n", ". ", " ", ""]
2. If text <= chunk_size: return as single chunk
3. Split by first matching separator
4. Combine parts until chunk_size reached
5. Recursively process remaining text
```

#### Parameters
- **`chunk_size`** (default: 1000): Target chunk size
- **`chunk_overlap`** (default: 200): Overlap between chunks
- **`separators`** (default: `["\n\n", "\n", ". ", " ", ""]`): Priority-ordered separators

#### Separator Priority Logic
1. **`\n\n`** (Paragraphs): Highest priority - preserves paragraph structure
2. **`\n`** (Lines): Second priority - preserves line structure
3. **`. `** (Sentences): Third priority - preserves sentence boundaries
4. **` `** (Words): Fourth priority - preserves word boundaries
5. **`""`** (Characters): Fallback - character-level splitting

#### Code Flow
```python
def _recursive_split(text, separators, chunks, metadata, chunk_id):
    if len(text) <= chunk_size:
        # Base case: small enough
        return create_chunk(text)
    
    # Find first matching separator
    separator = find_separator(text, separators)
    
    if separator:
        parts = text.split(separator)
        # Combine parts into chunks
        build_chunks(parts, chunk_size)
    else:
        # Fallback to fixed-length
        fixed_length_split(text)
```

#### Advantages
✅ **Semantic Preservation**: Respects document structure  
✅ **Flexible**: Configurable separator priorities  
✅ **Intelligent Fallback**: Handles edge cases gracefully  
✅ **Good Balance**: Speed vs. quality trade-off  

#### Disadvantages
❌ **Slower**: More processing than fixed-length  
❌ **Complex**: More code paths to maintain  
❌ **Separator Dependent**: Performance varies by document type  

#### Best Use Cases
- General-purpose text documents
- Mixed content types
- When semantic coherence matters
- Standard RAG applications

#### Performance Metrics
- **Time Complexity**: O(n × m) where m = number of separators
- **Space Complexity**: O(n) for output + O(log n) for recursion
- **Processing Speed**: ~5-20 MB/s (depends on separator frequency)

---

### 3. Structural Chunker (`StructuralChunker`)

#### Overview
Splits text based on structural elements (headers, sections, code blocks) using regex patterns. Most sophisticated strategy for structured documents.

#### Algorithm
```
1. Find all structural break points using regex patterns
2. Split text at break points
3. If chunk > max_chunk_size: further split using sentence/paragraph boundaries
4. Create chunks preserving structure
```

#### Parameters
- **`max_chunk_size`** (default: 2000): Maximum chunk size
- **`structure_patterns`** (default: predefined patterns): Regex patterns for structure detection

#### Default Structure Patterns
```python
patterns = [
    r"^#{1,6}\s+.+$",    # Markdown headers (# Header, ## Header, etc.)
    r"^==+\s*$",         # Section separators (===)
    r"^---+\s*$",        # Horizontal rules (---)
    r"^```",             # Code block start
    r"^<h[1-6]>",        # HTML headers
]
```

#### Code Flow
```python
def chunk(text, metadata):
    # Find structural break points
    break_points = find_break_points(text)
    
    if not break_points:
        return simple_split(text)  # Fallback
    
    # Split at break points
    for break_point in break_points:
        chunk_text = text[start:break_point]
        
        if len(chunk_text) > max_chunk_size:
            # Further split large chunks
            sub_chunks = split_large_chunk(chunk_text)
        else:
            create_chunk(chunk_text)
```

#### Advantages
✅ **Structure-Aware**: Preserves document hierarchy  
✅ **Best for Structured Docs**: Markdown, HTML, technical docs  
✅ **Configurable Patterns**: Customize for document types  
✅ **Intelligent Splitting**: Handles large sections gracefully  

#### Disadvantages
❌ **Slowest**: Regex matching adds overhead  
❌ **Pattern Dependent**: Requires document structure  
❌ **Complex**: Most complex implementation  
❌ **May Miss Structure**: If patterns don't match  

#### Best Use Cases
- Markdown documentation
- Technical documentation
- Structured content (HTML, XML)
- Code documentation
- Wiki pages

#### Performance Metrics
- **Time Complexity**: O(n × p) where p = number of patterns
- **Space Complexity**: O(n) for output + O(b) for break points
- **Processing Speed**: ~2-10 MB/s (depends on pattern complexity)

---

## Alternative Chunking Strategies

### 4. Semantic Chunker (Not Implemented)

#### Concept
Uses NLP models to identify semantic boundaries. Splits at points where semantic coherence changes.

#### Algorithm
```
1. Tokenize text into sentences
2. Generate embeddings for each sentence
3. Calculate similarity between adjacent sentences
4. Split at low-similarity boundaries
5. Combine sentences into chunks of target size
```

#### Advantages
✅ **Best Semantic Coherence**: Preserves meaning boundaries  
✅ **Adaptive**: Adjusts to content type automatically  
✅ **High Quality**: Best for RAG applications  

#### Disadvantages
❌ **Very Slow**: Requires embedding generation  
❌ **Resource Intensive**: Needs NLP models  
❌ **Complex**: Difficult to implement and tune  

#### Implementation Complexity: ⭐⭐⭐⭐⭐ (Very High)

---

### 5. Sliding Window Chunker (Not Implemented)

#### Concept
Creates overlapping chunks with a sliding window. Each chunk overlaps significantly with neighbors.

#### Algorithm
```
1. Define window_size and step_size
2. Create chunks: text[i:i+window_size] for i in range(0, len, step_size)
3. step_size < window_size creates overlap
```

#### Advantages
✅ **Maximum Context**: High overlap preserves context  
✅ **Simple**: Easy to implement  
✅ **Good for Short Docs**: Ensures coverage  

#### Disadvantages
❌ **Many Chunks**: Creates more chunks than needed  
❌ **Storage Overhead**: Duplicate content  
❌ **Search Overhead**: More vectors to search  

#### Implementation Complexity: ⭐ (Very Low)

---

### 6. Token-Based Chunker (Not Implemented)

#### Concept
Splits text based on token count rather than character count. More accurate for LLM token limits.

#### Algorithm
```
1. Tokenize text using tokenizer (e.g., tiktoken, transformers)
2. Count tokens per chunk
3. Split at token boundaries
4. Preserve character boundaries when possible
```

#### Advantages
✅ **Token-Accurate**: Respects actual LLM limits  
✅ **Efficient**: Better for LLM pipelines  
✅ **Standard**: Common in LLM applications  

#### Disadvantages
❌ **Tokenizer Dependent**: Requires specific tokenizer  
❌ **Slower**: Tokenization adds overhead  
❌ **Less Flexible**: Tied to specific models  

#### Implementation Complexity: ⭐⭐⭐ (Medium)

---

### 7. Sentence Transformers Chunker (Not Implemented)

#### Concept
Uses sentence-transformers to identify natural sentence boundaries and groups them intelligently.

#### Algorithm
```
1. Split into sentences using sentence-transformers
2. Group sentences by semantic similarity
3. Combine groups into chunks of target size
4. Preserve sentence boundaries
```

#### Advantages
✅ **Sentence-Aware**: Never splits sentences  
✅ **Semantic Grouping**: Groups related sentences  
✅ **High Quality**: Good semantic coherence  

#### Disadvantages
❌ **Slow**: Requires sentence-transformers  
❌ **Dependency**: External library required  
❌ **Complex**: Grouping logic is non-trivial  

#### Implementation Complexity: ⭐⭐⭐⭐ (High)

---

### 8. Content-Aware Chunker (Not Implemented)

#### Concept
Detects content type (code, prose, tables, lists) and applies appropriate chunking strategy.

#### Algorithm
```
1. Detect content type (code block, table, list, prose)
2. Apply type-specific chunking:
   - Code: Function/class boundaries
   - Tables: Row-based or cell-based
   - Lists: Item-based
   - Prose: Sentence/paragraph-based
3. Combine chunks maintaining type awareness
```

#### Advantages
✅ **Adaptive**: Best strategy per content type  
✅ **High Quality**: Preserves content structure  
✅ **Comprehensive**: Handles mixed documents  

#### Disadvantages
❌ **Very Complex**: Multiple strategies to implement  
❌ **Slow**: Content detection adds overhead  
❌ **Maintenance**: Many code paths  

#### Implementation Complexity: ⭐⭐⭐⭐⭐ (Very High)

---

## Performance Comparison

### Benchmark Results (Approximate)

| Strategy | Speed (MB/s) | Memory (MB) | Quality Score | Complexity |
|----------|--------------|-------------|--------------|------------|
| **Fixed-Length** | 30-50 | Low | ⭐⭐ | ⭐ |
| **Recursive** | 10-20 | Medium | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Structural** | 5-10 | Medium | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Semantic** | 0.5-2 | High | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Sliding Window** | 25-40 | High | ⭐⭐⭐ | ⭐ |
| **Token-Based** | 15-25 | Medium | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Sentence Transformers** | 1-5 | High | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Content-Aware** | 2-8 | High | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

### Performance Factors

1. **Text Length**: Longer texts favor simpler strategies
2. **Document Structure**: Structured docs benefit from structural chunking
3. **Chunk Size**: Smaller chunks = more processing overhead
4. **Overlap**: Higher overlap = more chunks = more processing
5. **Hardware**: CPU vs GPU affects semantic/token-based strategies

---

## Use Case Recommendations

### Document Type → Chunking Strategy

| Document Type | Recommended Strategy | Reason |
|---------------|---------------------|---------|
| **Plain Text** | Fixed-Length | Fast, sufficient for unstructured text |
| **General Articles** | Recursive | Good balance of speed and quality |
| **Markdown Docs** | Structural | Preserves headers and sections |
| **Code Documentation** | Structural | Maintains code block structure |
| **Technical Manuals** | Structural | Section-based organization |
| **Chat Logs** | Recursive | Conversation boundaries |
| **Legal Documents** | Semantic | Preserves legal clause boundaries |
| **Research Papers** | Structural | Section-based (abstract, intro, etc.) |
| **API Documentation** | Structural | Endpoint/method boundaries |
| **Mixed Content** | Content-Aware | Adapts to content type |

### Application Type → Chunking Strategy

| Application | Recommended Strategy | Priority |
|-------------|---------------------|----------|
| **High-Volume RAG** | Fixed-Length or Recursive | Speed |
| **Quality-Critical RAG** | Structural or Semantic | Quality |
| **Real-Time Search** | Fixed-Length | Speed |
| **Batch Processing** | Recursive | Balance |
| **Documentation Search** | Structural | Structure |
| **Code Search** | Structural | Code boundaries |

---

## Implementation Details

### Chunk ID Generation

All chunkers generate unique chunk IDs:
```python
chunk_id = f"{metadata.get('file', 'doc')}_chunk_{chunk_id}"
```

**Benefits:**
- Traceability: Track chunk origin
- Debugging: Identify problematic chunks
- Deduplication: Prevent duplicate chunks

### Metadata Preservation

Each chunk preserves source metadata:
```python
metadata = {
    "file": "source_file.txt",
    "source": "rss_feed",
    "timestamp": "2024-01-01T00:00:00"
}
```

**Use Cases:**
- Source attribution
- Filtering by source
- Debugging and auditing

### Error Handling

All chunkers handle edge cases:
- Empty text → Returns empty list
- Very short text → Returns single chunk
- No separators found → Falls back to fixed-length
- Large chunks → Further splitting

### Extensibility

To add a new chunker:

1. Inherit from `BaseChunker`
2. Implement `chunk()` method
3. Register in `chunkers/__init__.py`
4. Add to configuration

**Example:**
```python
class MyChunker(BaseChunker):
    def chunk(self, text: str, metadata: dict = None) -> List[Chunk]:
        # Your chunking logic
        return chunks
```

---

## Best Practices

### 1. Choose Strategy Based on Document Type
- Structured docs → Structural
- General text → Recursive
- Speed critical → Fixed-Length

### 2. Tune Parameters
- **Chunk Size**: 500-2000 characters (depends on embedding model)
- **Overlap**: 10-20% of chunk size
- **Separators**: Order by frequency in your documents

### 3. Test with Sample Data
- Validate chunk quality
- Measure performance
- Check semantic coherence

### 4. Monitor Chunk Statistics
- Average chunk size
- Number of chunks per document
- Overlap percentage

### 5. Consider Hybrid Approaches
- Use different strategies for different document types
- Combine strategies (e.g., structural + recursive fallback)

---

## Conclusion

The chunkers module provides a flexible, extensible framework for text chunking. The choice of strategy depends on:

1. **Document Type**: Structured vs unstructured
2. **Performance Requirements**: Speed vs quality
3. **Use Case**: RAG, search, analysis
4. **Resources**: CPU, memory, time constraints

**Recommended Default**: Start with `RecursiveChunker` for general use, then optimize based on your specific needs.

