"""Tracing for request/operation tracking."""

from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
import time
import uuid
from functools import wraps
import threading


@dataclass
class Span:
    """Represents a trace span."""
    span_id: str
    operation_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    tags: Dict[str, Any] = field(default_factory=dict)
    logs: list = field(default_factory=list)
    parent_span_id: Optional[str] = None
    status: str = "ok"  # ok, error, timeout


class Tracer:
    """Tracer for distributed tracing."""
    
    def __init__(self, service_name: str = "mantis"):
        """
        Initialize tracer.
        
        Args:
            service_name: Name of the service
        """
        self.service_name = service_name
        self.spans: Dict[str, Span] = {}
        self._lock = threading.Lock()
        self._active_spans: Dict[str, str] = {}  # thread_id -> span_id
    
    def start_span(
        self,
        operation_name: str,
        tags: Dict[str, Any] = None,
        parent_span_id: Optional[str] = None
    ) -> str:
        """
        Start a new span.
        
        Args:
            operation_name: Name of the operation
            tags: Optional tags for the span
            parent_span_id: Optional parent span ID
        
        Returns:
            Span ID
        """
        span_id = str(uuid.uuid4())
        span = Span(
            span_id=span_id,
            operation_name=operation_name,
            start_time=datetime.now(),
            tags=tags or {},
            parent_span_id=parent_span_id
        )
        
        with self._lock:
            self.spans[span_id] = span
            thread_id = threading.current_thread().ident
            self._active_spans[thread_id] = span_id
        
        return span_id
    
    def finish_span(self, span_id: str, status: str = "ok", tags: Dict[str, Any] = None):
        """
        Finish a span.
        
        Args:
            span_id: Span ID to finish
            status: Status (ok, error, timeout)
            tags: Optional additional tags
        """
        with self._lock:
            if span_id not in self.spans:
                return
            
            span = self.spans[span_id]
            span.end_time = datetime.now()
            span.duration_ms = (span.end_time - span.start_time).total_seconds() * 1000
            span.status = status
            
            if tags:
                span.tags.update(tags)
            
            thread_id = threading.current_thread().ident
            if thread_id in self._active_spans:
                del self._active_spans[thread_id]
    
    def add_tag(self, span_id: str, key: str, value: Any):
        """Add a tag to a span."""
        with self._lock:
            if span_id in self.spans:
                self.spans[span_id].tags[key] = value
    
    def add_log(self, span_id: str, message: str, level: str = "info"):
        """Add a log entry to a span."""
        with self._lock:
            if span_id in self.spans:
                self.spans[span_id].logs.append({
                    "timestamp": datetime.now().isoformat(),
                    "level": level,
                    "message": message
                })
    
    def get_active_span_id(self) -> Optional[str]:
        """Get active span ID for current thread."""
        thread_id = threading.current_thread().ident
        return self._active_spans.get(thread_id)
    
    def get_span(self, span_id: str) -> Optional[Span]:
        """Get span by ID."""
        return self.spans.get(span_id)
    
    def get_trace_summary(self) -> Dict[str, Any]:
        """Get summary of all traces."""
        with self._lock:
            total_spans = len(self.spans)
            completed_spans = sum(1 for s in self.spans.values() if s.end_time)
            error_spans = sum(1 for s in self.spans.values() if s.status == "error")
            
            durations = [
                s.duration_ms for s in self.spans.values()
                if s.duration_ms is not None
            ]
            
            return {
                "service": self.service_name,
                "total_spans": total_spans,
                "completed_spans": completed_spans,
                "error_spans": error_spans,
                "avg_duration_ms": sum(durations) / len(durations) if durations else 0,
                "min_duration_ms": min(durations) if durations else 0,
                "max_duration_ms": max(durations) if durations else 0,
            }
    
    def clear(self):
        """Clear all spans."""
        with self._lock:
            self.spans.clear()
            self._active_spans.clear()


# Global tracer instance
_global_tracer: Optional[Tracer] = None


def get_tracer() -> Tracer:
    """Get or create global tracer."""
    global _global_tracer
    if _global_tracer is None:
        _global_tracer = Tracer()
    return _global_tracer


def trace_function(operation_name: str = None, tags: Dict[str, Any] = None):
    """
    Decorator to trace function execution.
    
    Args:
        operation_name: Name of the operation (defaults to function name)
        tags: Optional tags
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            op_name = operation_name or f"{func.__module__}.{func.__name__}"
            span_id = tracer.start_span(op_name, tags=tags)
            
            try:
                result = func(*args, **kwargs)
                tracer.finish_span(span_id, status="ok")
                return result
            except Exception as e:
                tracer.finish_span(
                    span_id,
                    status="error",
                    tags={"error": str(e), "error_type": type(e).__name__}
                )
                raise
        
        return wrapper
    return decorator

