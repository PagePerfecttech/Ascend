"""Distributed tracing configuration."""
import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from app.core.config import settings


class Span:
    """Represents a single span in a trace."""
    
    def __init__(self, trace_id: str, span_id: str, operation_name: str, parent_span_id: Optional[str] = None):
        self.trace_id = trace_id
        self.span_id = span_id
        self.operation_name = operation_name
        self.parent_span_id = parent_span_id
        self.start_time = datetime.utcnow()
        self.end_time: Optional[datetime] = None
        self.tags: Dict[str, Any] = {}
        self.logs: list = []
        self.status = "UNSET"
    
    def set_tag(self, key: str, value: Any):
        """Set a tag on the span."""
        self.tags[key] = value
    
    def log_event(self, message: str, **kwargs):
        """Log an event in the span."""
        self.logs.append({
            'timestamp': datetime.utcnow().isoformat(),
            'message': message,
            **kwargs
        })
    
    def finish(self, status: str = "OK"):
        """Finish the span."""
        self.end_time = datetime.utcnow()
        self.status = status
    
    def duration_ms(self) -> float:
        """Get span duration in milliseconds."""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds() * 1000
        return 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert span to dictionary."""
        return {
            'traceID': self.trace_id,
            'spanID': self.span_id,
            'operationName': self.operation_name,
            'parentSpanID': self.parent_span_id,
            'startTime': self.start_time.isoformat(),
            'endTime': self.end_time.isoformat() if self.end_time else None,
            'duration': self.duration_ms(),
            'tags': self.tags,
            'logs': self.logs,
            'status': self.status
        }


class Tracer:
    """Distributed tracer for tracking requests across services."""
    
    def __init__(self):
        self.spans: Dict[str, Span] = {}
        self.active_trace_id: Optional[str] = None
        self.active_span_id: Optional[str] = None
    
    def start_trace(self, operation_name: str) -> Span:
        """Start a new trace."""
        trace_id = str(uuid.uuid4())
        span_id = str(uuid.uuid4())
        
        span = Span(trace_id, span_id, operation_name)
        self.spans[span_id] = span
        self.active_trace_id = trace_id
        self.active_span_id = span_id
        
        return span
    
    def start_span(self, operation_name: str, parent_span_id: Optional[str] = None) -> Span:
        """Start a new span within the current trace."""
        if not self.active_trace_id:
            raise RuntimeError("No active trace. Call start_trace() first.")
        
        span_id = str(uuid.uuid4())
        parent = parent_span_id or self.active_span_id
        
        span = Span(self.active_trace_id, span_id, operation_name, parent_span_id=parent)
        self.spans[span_id] = span
        self.active_span_id = span_id
        
        return span
    
    def finish_span(self, span_id: str, status: str = "OK"):
        """Finish a span."""
        if span_id in self.spans:
            self.spans[span_id].finish(status)
    
    def get_trace(self, trace_id: str) -> Dict[str, Any]:
        """Get all spans for a trace."""
        trace_spans = [span for span in self.spans.values() if span.trace_id == trace_id]
        return {
            'traceID': trace_id,
            'spans': [span.to_dict() for span in trace_spans]
        }
    
    def get_active_trace_id(self) -> Optional[str]:
        """Get the active trace ID."""
        return self.active_trace_id
    
    def get_active_span_id(self) -> Optional[str]:
        """Get the active span ID."""
        return self.active_span_id


# Global tracer instance
_tracer: Optional[Tracer] = None


def setup_tracing() -> Tracer:
    """Setup distributed tracing."""
    global _tracer
    if _tracer is None:
        _tracer = Tracer()
    return _tracer


def get_tracer() -> Tracer:
    """Get the global tracer instance."""
    global _tracer
    if _tracer is None:
        _tracer = Tracer()
    return _tracer


class TracingContext:
    """Context manager for tracing operations."""
    
    def __init__(self, tracer: Tracer, operation_name: str, parent_span_id: Optional[str] = None):
        self.tracer = tracer
        self.operation_name = operation_name
        self.parent_span_id = parent_span_id
        self.span: Optional[Span] = None
    
    def __enter__(self) -> Span:
        if self.tracer.get_active_trace_id():
            self.span = self.tracer.start_span(self.operation_name, self.parent_span_id)
        else:
            self.span = self.tracer.start_trace(self.operation_name)
        return self.span
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.span:
            status = "ERROR" if exc_type else "OK"
            if exc_val:
                self.span.log_event(f"Exception: {exc_val}")
            self.tracer.finish_span(self.span.span_id, status)
