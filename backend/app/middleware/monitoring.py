"""Monitoring middleware for FastAPI."""
import time
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.monitoring.metrics import get_metrics_collector
from app.monitoring.tracing import get_tracer, TracingContext
from app.monitoring.logger import get_logger

logger = get_logger(__name__)


class MonitoringMiddleware(BaseHTTPMiddleware):
    """Middleware for monitoring HTTP requests."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and collect metrics."""
        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Start tracing
        tracer = get_tracer()
        with TracingContext(tracer, f"{request.method} {request.url.path}") as span:
            span.set_tag("http.method", request.method)
            span.set_tag("http.url", str(request.url))
            span.set_tag("request_id", request_id)
            
            # Record start time
            start_time = time.time()
            
            try:
                # Process request
                response = await call_next(request)
                
                # Record metrics
                duration = time.time() - start_time
                metrics = get_metrics_collector()
                
                # Extract endpoint path (remove query params)
                endpoint = request.url.path
                
                metrics.record_http_request(
                    method=request.method,
                    endpoint=endpoint,
                    status=response.status_code,
                    duration=duration
                )
                
                # Add trace ID to response headers
                response.headers["X-Request-ID"] = request_id
                response.headers["X-Trace-ID"] = tracer.get_active_trace_id() or ""
                
                # Log request
                logger.info(
                    f"{request.method} {endpoint} - {response.status_code}",
                    extra={
                        'request_id': request_id,
                        'method': request.method,
                        'endpoint': endpoint,
                        'status_code': response.status_code,
                        'duration_ms': duration * 1000
                    }
                )
                
                span.set_tag("http.status_code", response.status_code)
                span.set_tag("duration_ms", duration * 1000)
                
                return response
            
            except Exception as e:
                # Record error
                duration = time.time() - start_time
                metrics = get_metrics_collector()
                
                endpoint = request.url.path
                metrics.record_http_request(
                    method=request.method,
                    endpoint=endpoint,
                    status=500,
                    duration=duration
                )
                
                logger.error(
                    f"Request failed: {request.method} {endpoint}",
                    extra={
                        'request_id': request_id,
                        'method': request.method,
                        'endpoint': endpoint,
                        'error': str(e)
                    }
                )
                
                span.set_tag("error", True)
                span.log_event(f"Exception: {str(e)}")
                
                raise
