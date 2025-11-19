"""Metrics collection for system observability."""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import threading
import time
import json
from pathlib import Path


class MetricType(Enum):
    """Types of metrics."""
    COUNTER = "counter"  # Incrementing value
    GAUGE = "gauge"  # Current value
    HISTOGRAM = "histogram"  # Distribution of values
    TIMER = "timer"  # Time duration


@dataclass
class Metric:
    """Represents a single metric."""
    name: str
    value: float
    metric_type: MetricType
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)
    unit: Optional[str] = None


class MetricsCollector:
    """Collects and stores metrics for observability."""
    
    def __init__(self, output_file: Optional[str] = None):
        """
        Initialize metrics collector.
        
        Args:
            output_file: Optional file path to persist metrics
        """
        self.metrics: List[Metric] = []
        self._lock = threading.Lock()
        self.output_file = output_file
        self._counters: Dict[str, float] = {}
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[float]] = {}
        self._timers: Dict[str, List[float]] = {}
    
    def increment(self, name: str, value: float = 1.0, tags: Dict[str, str] = None):
        """Increment a counter metric."""
        with self._lock:
            if name not in self._counters:
                self._counters[name] = 0.0
            self._counters[name] += value
            
            metric = Metric(
                name=name,
                value=self._counters[name],
                metric_type=MetricType.COUNTER,
                tags=tags or {}
            )
            self.metrics.append(metric)
    
    def gauge(self, name: str, value: float, tags: Dict[str, str] = None):
        """Set a gauge metric."""
        with self._lock:
            self._gauges[name] = value
            
            metric = Metric(
                name=name,
                value=value,
                metric_type=MetricType.GAUGE,
                tags=tags or {}
            )
            self.metrics.append(metric)
    
    def histogram(self, name: str, value: float, tags: Dict[str, str] = None):
        """Record a histogram value."""
        with self._lock:
            if name not in self._histograms:
                self._histograms[name] = []
            self._histograms[name].append(value)
            
            metric = Metric(
                name=name,
                value=value,
                metric_type=MetricType.HISTOGRAM,
                tags=tags or {}
            )
            self.metrics.append(metric)
    
    def timer(self, name: str, duration_seconds: float, tags: Dict[str, str] = None):
        """Record a timer duration."""
        with self._lock:
            if name not in self._timers:
                self._timers[name] = []
            self._timers[name].append(duration_seconds)
            
            metric = Metric(
                name=name,
                value=duration_seconds,
                metric_type=MetricType.TIMER,
                tags=tags or {},
                unit="seconds"
            )
            self.metrics.append(metric)
    
    def time_block(self, name: str, tags: Dict[str, str] = None):
        """Context manager for timing code blocks."""
        return TimerContext(self, name, tags or {})
    
    def get_counter(self, name: str) -> float:
        """Get current counter value."""
        return self._counters.get(name, 0.0)
    
    def get_gauge(self, name: str) -> Optional[float]:
        """Get current gauge value."""
        return self._gauges.get(name)
    
    def get_histogram_stats(self, name: str) -> Dict[str, float]:
        """Get histogram statistics."""
        values = self._histograms.get(name, [])
        if not values:
            return {}
        
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / len(values),
            "p50": self._percentile(values, 50),
            "p95": self._percentile(values, 95),
            "p99": self._percentile(values, 99),
        }
    
    def get_timer_stats(self, name: str) -> Dict[str, float]:
        """Get timer statistics."""
        values = self._timers.get(name, [])
        if not values:
            return {}
        
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / len(values),
            "p50": self._percentile(values, 50),
            "p95": self._percentile(values, 95),
            "p99": self._percentile(values, 99),
        }
    
    def _percentile(self, values: List[float], percentile: int) -> float:
        """Calculate percentile."""
        sorted_values = sorted(values)
        index = int(len(sorted_values) * percentile / 100)
        return sorted_values[min(index, len(sorted_values) - 1)]
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all metrics."""
        summary = {
            "counters": {name: value for name, value in self._counters.items()},
            "gauges": {name: value for name, value in self._gauges.items()},
            "histograms": {
                name: self.get_histogram_stats(name)
                for name in self._histograms.keys()
            },
            "timers": {
                name: self.get_timer_stats(name)
                for name in self._timers.keys()
            },
            "total_metrics": len(self.metrics),
        }
        return summary
    
    def export_metrics(self, file_path: Optional[str] = None) -> str:
        """Export metrics to JSON file."""
        file_path = file_path or self.output_file
        if not file_path:
            raise ValueError("No output file specified")
        
        output_path = Path(file_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        export_data = {
            "summary": self.get_summary(),
            "metrics": [
                {
                    "name": m.name,
                    "value": m.value,
                    "type": m.metric_type.value,
                    "timestamp": m.timestamp.isoformat(),
                    "tags": m.tags,
                    "unit": m.unit,
                }
                for m in self.metrics
            ],
        }
        
        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        return str(output_path)
    
    def clear(self):
        """Clear all metrics."""
        with self._lock:
            self.metrics.clear()
            self._counters.clear()
            self._gauges.clear()
            self._histograms.clear()
            self._timers.clear()


class TimerContext:
    """Context manager for timing code blocks."""
    
    def __init__(self, collector: MetricsCollector, name: str, tags: Dict[str, str]):
        self.collector = collector
        self.name = name
        self.tags = tags
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        self.collector.timer(self.name, duration, self.tags)


# Global metrics collector instance
_global_collector: Optional[MetricsCollector] = None


def get_metrics_collector() -> MetricsCollector:
    """Get or create global metrics collector."""
    global _global_collector
    if _global_collector is None:
        _global_collector = MetricsCollector()
    return _global_collector


def set_metrics_collector(collector: MetricsCollector):
    """Set global metrics collector."""
    global _global_collector
    _global_collector = collector

