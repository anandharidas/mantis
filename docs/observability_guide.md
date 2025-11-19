# Observability Guide - Comprehensive Approach

## 📚 Table of Contents
1. [Introduction](#introduction)
2. [Observability Architecture](#observability-architecture)
3. [Metrics Collection](#metrics-collection)
4. [Structured Logging](#structured-logging)
5. [Distributed Tracing](#distributed-tracing)
6. [Health Checks](#health-checks)
7. [Performance Monitoring](#performance-monitoring)
8. [Integration Guide](#integration-guide)
9. [Best Practices](#best-practices)

---

## Introduction

Observability is the ability to understand the internal state of a system by examining its outputs. For the Mantis project, we've implemented a comprehensive observability system covering:

- **Metrics**: Quantitative measurements of system behavior
- **Logging**: Structured event logging
- **Tracing**: Request/operation tracking
- **Health Checks**: System status monitoring
- **Performance Monitoring**: Resource utilization tracking

### Why Observability Matters

1. **Debugging**: Quickly identify and fix issues
2. **Performance**: Optimize bottlenecks
3. **Reliability**: Proactive issue detection
4. **Capacity Planning**: Understand resource needs
5. **User Experience**: Monitor and improve response times

---

## Observability Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────┐
│              Observability Layer                        │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Metrics    │  │   Logging    │  │   Tracing    │  │
│  │  Collector   │  │   System     │  │   System     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│         │                  │                  │          │
│         └──────────────────┴──────────────────┘          │
│                            │                             │
│  ┌──────────────┐  ┌──────────────┐                    │
│  │    Health    │  │ Performance  │                    │
│  │   Checks     │  │  Monitor     │                    │
│  └──────────────┘  └──────────────┘                    │
│                                                           │
└─────────────────────────────────────────────────────────┘
         │              │              │
         ▼              ▼              ▼
    Application    Data Sources   Vector Store
```

### Design Principles

1. **Non-Intrusive**: Minimal performance impact
2. **Structured**: Machine-readable output
3. **Configurable**: Enable/disable as needed
4. **Extensible**: Easy to add new metrics/checks
5. **Thread-Safe**: Safe for concurrent operations

---

## Metrics Collection

### Overview

The `MetricsCollector` provides four types of metrics:

1. **Counters**: Incrementing values (e.g., documents processed)
2. **Gauges**: Current values (e.g., queue size)
3. **Histograms**: Value distributions (e.g., chunk sizes)
4. **Timers**: Duration measurements (e.g., search latency)

### Usage Examples

#### Basic Metrics

```python
from mantis.observability import MetricsCollector, MetricType

# Initialize collector
metrics = MetricsCollector(output_file="metrics.json")

# Counter: Track documents processed
metrics.increment("documents.processed", value=1, tags={"source": "rss"})

# Gauge: Current queue size
metrics.gauge("queue.size", value=150, tags={"queue": "processing"})

# Histogram: Chunk size distribution
metrics.histogram("chunk.size", value=1250, tags={"chunker": "recursive"})

# Timer: Measure operation duration
with metrics.time_block("ingestion.duration", tags={"source": "jira"}):
    # Your code here
    process_documents()
```

#### Advanced Usage

```python
# Get statistics
counter_value = metrics.get_counter("documents.processed")
histogram_stats = metrics.get_histogram_stats("chunk.size")
# Returns: {"count": 1000, "min": 500, "max": 2000, "mean": 1200, "p50": 1150, "p95": 1800, "p99": 1950}

timer_stats = metrics.get_timer_stats("search.latency")
# Returns: {"count": 500, "min": 0.001, "max": 0.5, "mean": 0.05, "p50": 0.03, "p95": 0.2, "p99": 0.4}

# Export metrics
metrics.export_metrics("metrics_export.json")
```

### Key Metrics for Mantis

#### Data Ingestion Metrics
- `ingestion.documents.total` (counter)
- `ingestion.documents.failed` (counter)
- `ingestion.duration` (timer)
- `ingestion.bytes.processed` (counter)

#### Chunking Metrics
- `chunking.chunks.created` (counter)
- `chunk.size` (histogram)
- `chunking.duration` (timer)
- `chunking.documents.per_second` (gauge)

#### Vector Store Metrics
- `vector_store.documents.indexed` (counter)
- `vector_store.search.latency` (timer)
- `vector_store.search.queries.total` (counter)
- `vector_store.index.size` (gauge)

#### System Metrics
- `system.memory.usage` (gauge)
- `system.cpu.usage` (gauge)
- `system.errors.total` (counter)

---

## Structured Logging

### Overview

The logging system provides structured, JSON-formatted logs with context enrichment.

### Usage Examples

#### Basic Logging

```python
from mantis.observability import setup_logging, get_logger

# Setup logging
setup_logging(
    level="INFO",
    log_file="mantis.log",
    json_format=True,
    include_console=True
)

# Get logger
logger = get_logger(__name__)

# Log with context
logger.info("Document processed", document_id="doc123", source="rss", size_bytes=5000)
logger.error("Failed to index chunk", chunk_id="chunk456", error="Connection timeout")
```

#### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General informational messages
- **WARNING**: Warning messages (non-critical issues)
- **ERROR**: Error messages (operation failures)
- **CRITICAL**: Critical errors (system failures)

#### Structured Log Format

```json
{
  "timestamp": "2024-01-01T12:00:00.000000",
  "level": "INFO",
  "logger": "mantis.core.orchestrator",
  "message": "Document processed",
  "module": "orchestrator",
  "function": "ingest",
  "line": 45,
  "document_id": "doc123",
  "source": "rss",
  "size_bytes": 5000
}
```

### Log Configuration

```python
# Development: Console only, human-readable
setup_logging(level="DEBUG", json_format=False, include_console=True)

# Production: File + console, JSON format
setup_logging(
    level="INFO",
    log_file="/var/log/mantis/app.log",
    json_format=True,
    include_console=True
)

# Production: File only, JSON format
setup_logging(
    level="WARNING",
    log_file="/var/log/mantis/app.log",
    json_format=True,
    include_console=False
)
```

---

## Distributed Tracing

### Overview

Tracing tracks requests/operations as they flow through the system, providing visibility into latency and dependencies.

### Usage Examples

#### Basic Tracing

```python
from mantis.observability import Tracer, trace_function

# Initialize tracer
tracer = Tracer(service_name="mantis")

# Manual tracing
span_id = tracer.start_span("ingest_documents", tags={"source": "rss"})
try:
    # Your code
    documents = fetch_documents()
    tracer.add_tag(span_id, "documents.count", len(documents))
    tracer.finish_span(span_id, status="ok")
except Exception as e:
    tracer.finish_span(span_id, status="error", tags={"error": str(e)})
```

#### Decorator-Based Tracing

```python
@trace_function(operation_name="process_chunk", tags={"chunker": "recursive"})
def process_chunk(chunk):
    # Automatically traced
    return chunk.text.upper()
```

#### Nested Spans

```python
parent_span = tracer.start_span("pipeline.run")
child_span = tracer.start_span("ingestion", parent_span_id=parent_span)
# ... ingestion code ...
tracer.finish_span(child_span)

child_span = tracer.start_span("chunking", parent_span_id=parent_span)
# ... chunking code ...
tracer.finish_span(child_span)

tracer.finish_span(parent_span)
```

### Trace Summary

```python
summary = tracer.get_trace_summary()
# Returns:
# {
#   "service": "mantis",
#   "total_spans": 100,
#   "completed_spans": 95,
#   "error_spans": 5,
#   "avg_duration_ms": 125.5,
#   "min_duration_ms": 10.2,
#   "max_duration_ms": 500.0
# }
```

---

## Health Checks

### Overview

Health checks monitor system components and provide status information.

### Usage Examples

#### Basic Health Checks

```python
from mantis.observability import HealthChecker, HealthStatus
from mantis.observability.health import create_vector_store_check

# Initialize health checker
health = HealthChecker()

# Register checks
health.register_check("vector_store", create_vector_store_check(vector_store))
health.register_check("disk_space", create_disk_space_check(min_free_gb=1.0))

# Run all checks
results = health.run_all_checks()

# Get overall status
status = health.get_overall_status()  # HEALTHY, DEGRADED, UNHEALTHY, UNKNOWN

# Get health report
report = health.get_health_report()
```

#### Custom Health Checks

```python
def custom_check() -> HealthCheck:
    try:
        # Check something
        result = check_something()
        if result:
            return HealthCheck(
                name="custom_check",
                status=HealthStatus.HEALTHY,
                message="Check passed",
                timestamp=datetime.now(),
                details={"result": result}
            )
        else:
            return HealthCheck(
                name="custom_check",
                status=HealthStatus.DEGRADED,
                message="Check partially passed",
                timestamp=datetime.now()
            )
    except Exception as e:
        return HealthCheck(
            name="custom_check",
            status=HealthStatus.UNHEALTHY,
            message=f"Check failed: {str(e)}",
            timestamp=datetime.now(),
            details={"error": str(e)}
        )

health.register_check("custom", custom_check)
```

### Health Check Status

- **HEALTHY**: Component is functioning normally
- **DEGRADED**: Component is functioning but with reduced capacity
- **UNHEALTHY**: Component is not functioning
- **UNKNOWN**: Status cannot be determined

---

## Performance Monitoring

### Overview

Performance monitoring tracks system resource utilization (CPU, memory, disk, network).

### Usage Examples

#### Basic Monitoring

```python
from mantis.observability import PerformanceMonitor

# Initialize monitor
monitor = PerformanceMonitor(history_size=1000)

# Take snapshot
snapshot = monitor.take_snapshot()

# Start continuous monitoring
monitor.start_monitoring(interval=1.0)  # Snapshot every second

# Get current stats
stats = monitor.get_current_stats()
# Returns:
# {
#   "cpu_percent": 45.2,
#   "memory_mb": 2048.5,
#   "memory_percent": 60.5,
#   "disk_io_read_mb": 125.3,
#   "disk_io_write_mb": 50.1,
#   "network_sent_mb": 10.2,
#   "network_recv_mb": 5.5,
#   "active_threads": 8,
#   "open_files": 42,
#   "timestamp": "2024-01-01T12:00:00"
# }

# Get average stats over last 60 seconds
avg_stats = monitor.get_average_stats(window_seconds=60.0)

# Stop monitoring
monitor.stop_monitoring()
```

#### Performance History

```python
# Get last 100 snapshots
history = monitor.get_history(limit=100)

# Export for analysis
import json
with open("performance_history.json", "w") as f:
    json.dump(history, f, indent=2)
```

---

## Integration Guide

### Integrating with Orchestrator

```python
from mantis.core.orchestrator import Orchestrator
from mantis.observability import (
    MetricsCollector, setup_logging, get_logger,
    Tracer, HealthChecker, PerformanceMonitor
)

# Setup observability
setup_logging(level="INFO", log_file="mantis.log", json_format=True)
logger = get_logger(__name__)

metrics = MetricsCollector(output_file="metrics.json")
tracer = Tracer(service_name="mantis")
health = HealthChecker()
monitor = PerformanceMonitor()

# Start performance monitoring
monitor.start_monitoring(interval=5.0)

# Register health checks
health.register_check("vector_store", create_vector_store_check(orchestrator.vector_store))

# Use in orchestrator
class ObservableOrchestrator(Orchestrator):
    def ingest(self):
        span_id = tracer.start_span("ingest", tags={"operation": "ingestion"})
        with metrics.time_block("ingestion.duration"):
            try:
                logger.info("Starting ingestion")
                results = super().ingest()
                
                metrics.increment("ingestion.documents.total", value=results["total_files"])
                tracer.finish_span(span_id, status="ok", tags={"files": results["total_files"]})
                
                logger.info("Ingestion completed", files=results["total_files"])
                return results
            except Exception as e:
                metrics.increment("ingestion.errors.total")
                tracer.finish_span(span_id, status="error", tags={"error": str(e)})
                logger.exception("Ingestion failed")
                raise
```

### Integrating with Data Sources

```python
from mantis.observability import trace_function, get_metrics_collector

class ObservableRSSDataSource(RSSDataSource):
    @trace_function(operation_name="rss.fetch")
    def fetch(self):
        metrics = get_metrics_collector()
        
        with metrics.time_block("rss.fetch.duration"):
            documents = super().fetch()
            metrics.increment("rss.documents.fetched", value=len(documents))
            return documents
```

### Integrating with Chunkers

```python
class ObservableRecursiveChunker(RecursiveChunker):
    def chunk(self, text: str, metadata: dict = None):
        metrics = get_metrics_collector()
        
        chunks = super().chunk(text, metadata)
        
        # Record metrics
        metrics.increment("chunking.chunks.created", value=len(chunks))
        for chunk in chunks:
            metrics.histogram("chunk.size", value=len(chunk.text))
        
        return chunks
```

---

## Best Practices

### 1. Metric Naming

Use consistent naming conventions:
- **Format**: `component.operation.metric`
- **Examples**: 
  - `ingestion.documents.total`
  - `chunking.duration`
  - `vector_store.search.latency`

### 2. Log Levels

- **DEBUG**: Development and debugging
- **INFO**: Normal operations
- **WARNING**: Recoverable issues
- **ERROR**: Operation failures
- **CRITICAL**: System failures

### 3. Trace Spans

- Keep spans focused (single operation)
- Use meaningful operation names
- Add relevant tags
- Always finish spans (use try/finally)

### 4. Health Checks

- Check critical dependencies
- Provide meaningful messages
- Include relevant details
- Run checks periodically

### 5. Performance Monitoring

- Monitor continuously in production
- Set appropriate intervals (1-5 seconds)
- Alert on thresholds (CPU > 80%, Memory > 90%)
- Keep history for analysis

### 6. Resource Usage

- Metrics: Low overhead (<1% CPU)
- Logging: Moderate overhead (5-10% CPU for high volume)
- Tracing: Low overhead (<1% CPU)
- Performance monitoring: Very low overhead (<0.5% CPU)

### 7. Export and Analysis

- Export metrics periodically
- Aggregate logs for analysis
- Use external tools (Prometheus, Grafana, ELK) for visualization
- Set up alerts for critical metrics

---

## Monitoring Dashboard (Future)

### Recommended Tools

1. **Prometheus + Grafana**: Metrics visualization
2. **ELK Stack**: Log aggregation and analysis
3. **Jaeger/Zipkin**: Distributed tracing
4. **Custom Dashboard**: Real-time monitoring

### Key Dashboards

1. **System Health**: Overall status, component health
2. **Performance**: CPU, memory, disk, network
3. **Throughput**: Documents/sec, chunks/sec, searches/sec
4. **Latency**: P50, P95, P99 for key operations
5. **Errors**: Error rates, error types

---

## Conclusion

The observability system provides comprehensive visibility into the Mantis application:

- **Metrics**: Quantitative system measurements
- **Logging**: Structured event tracking
- **Tracing**: Request flow tracking
- **Health Checks**: Component status monitoring
- **Performance**: Resource utilization tracking

This enables:
- Quick debugging
- Performance optimization
- Proactive issue detection
- Capacity planning
- Better user experience

**Next Steps:**
1. Integrate observability into all components
2. Set up external monitoring tools
3. Create dashboards
4. Configure alerts
5. Establish baseline metrics

