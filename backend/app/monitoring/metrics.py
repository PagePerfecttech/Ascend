"""Metrics collection and Prometheus integration."""
import time
from typing import Dict, Optional, Callable
from datetime import datetime
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry
from app.core.config import settings


class MetricsCollector:
    """Collects and manages application metrics."""
    
    def __init__(self):
        """Initialize metrics collector."""
        self.registry = CollectorRegistry()
        self._setup_metrics()
    
    def _setup_metrics(self):
        """Setup Prometheus metrics."""
        # Request metrics
        self.http_requests_total = Counter(
            'http_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status'],
            registry=self.registry
        )
        
        self.http_request_duration_seconds = Histogram(
            'http_request_duration_seconds',
            'HTTP request duration in seconds',
            ['method', 'endpoint'],
            registry=self.registry
        )
        
        # Database metrics
        self.db_query_duration_seconds = Histogram(
            'db_query_duration_seconds',
            'Database query duration in seconds',
            ['query_type', 'table'],
            registry=self.registry
        )
        
        self.db_connections_active = Gauge(
            'db_connections_active',
            'Active database connections',
            registry=self.registry
        )
        
        # Agent metrics
        self.agent_tasks_total = Counter(
            'agent_tasks_total',
            'Total agent tasks executed',
            ['agent_type', 'status'],
            registry=self.registry
        )
        
        self.agent_task_duration_seconds = Histogram(
            'agent_task_duration_seconds',
            'Agent task duration in seconds',
            ['agent_type'],
            registry=self.registry
        )
        
        self.agent_errors_total = Counter(
            'agent_errors_total',
            'Total agent errors',
            ['agent_type', 'error_type'],
            registry=self.registry
        )
        
        # Goal metrics
        self.goals_total = Gauge(
            'goals_total',
            'Total active goals',
            registry=self.registry
        )
        
        self.goals_completed_total = Counter(
            'goals_completed_total',
            'Total completed goals',
            registry=self.registry
        )
        
        # Ranking metrics
        self.rankings_tracked_total = Gauge(
            'rankings_tracked_total',
            'Total rankings being tracked',
            registry=self.registry
        )
        
        self.ranking_changes_total = Counter(
            'ranking_changes_total',
            'Total ranking changes detected',
            ['direction'],  # up, down, new
            registry=self.registry
        )
        
        # Traffic metrics
        self.organic_traffic_total = Gauge(
            'organic_traffic_total',
            'Total organic traffic',
            registry=self.registry
        )
        
        self.traffic_changes_total = Counter(
            'traffic_changes_total',
            'Total traffic changes detected',
            ['direction'],  # increase, decrease
            registry=self.registry
        )
        
        # Backlink metrics
        self.backlinks_total = Gauge(
            'backlinks_total',
            'Total backlinks tracked',
            registry=self.registry
        )
        
        self.backlinks_acquired_total = Counter(
            'backlinks_acquired_total',
            'Total backlinks acquired',
            registry=self.registry
        )
        
        self.backlinks_lost_total = Counter(
            'backlinks_lost_total',
            'Total backlinks lost',
            registry=self.registry
        )
        
        # Content metrics
        self.content_generated_total = Counter(
            'content_generated_total',
            'Total content pieces generated',
            ['content_type'],
            registry=self.registry
        )
        
        self.content_published_total = Counter(
            'content_published_total',
            'Total content pieces published',
            ['platform'],
            registry=self.registry
        )
        
        # API metrics
        self.api_errors_total = Counter(
            'api_errors_total',
            'Total API errors',
            ['endpoint', 'error_type'],
            registry=self.registry
        )
        
        # Cache metrics
        self.cache_hits_total = Counter(
            'cache_hits_total',
            'Total cache hits',
            ['cache_type'],
            registry=self.registry
        )
        
        self.cache_misses_total = Counter(
            'cache_misses_total',
            'Total cache misses',
            ['cache_type'],
            registry=self.registry
        )
        
        # System metrics
        self.app_info = Gauge(
            'app_info',
            'Application information',
            ['app_name', 'version', 'environment'],
            registry=self.registry
        )
        self.app_info.labels(
            app_name=settings.APP_NAME,
            version=settings.APP_VERSION,
            environment=settings.ENVIRONMENT
        ).set(1)
    
    def record_http_request(self, method: str, endpoint: str, status: int, duration: float):
        """Record HTTP request metrics."""
        self.http_requests_total.labels(method=method, endpoint=endpoint, status=status).inc()
        self.http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)
    
    def record_db_query(self, query_type: str, table: str, duration: float):
        """Record database query metrics."""
        self.db_query_duration_seconds.labels(query_type=query_type, table=table).observe(duration)
    
    def set_active_connections(self, count: int):
        """Set active database connections."""
        self.db_connections_active.set(count)
    
    def record_agent_task(self, agent_type: str, status: str, duration: float):
        """Record agent task metrics."""
        self.agent_tasks_total.labels(agent_type=agent_type, status=status).inc()
        self.agent_task_duration_seconds.labels(agent_type=agent_type).observe(duration)
    
    def record_agent_error(self, agent_type: str, error_type: str):
        """Record agent error."""
        self.agent_errors_total.labels(agent_type=agent_type, error_type=error_type).inc()
    
    def set_active_goals(self, count: int):
        """Set total active goals."""
        self.goals_total.set(count)
    
    def record_goal_completed(self):
        """Record completed goal."""
        self.goals_completed_total.inc()
    
    def set_tracked_rankings(self, count: int):
        """Set total tracked rankings."""
        self.rankings_tracked_total.set(count)
    
    def record_ranking_change(self, direction: str):
        """Record ranking change."""
        self.ranking_changes_total.labels(direction=direction).inc()
    
    def set_organic_traffic(self, traffic: float):
        """Set organic traffic metric."""
        self.organic_traffic_total.set(traffic)
    
    def record_traffic_change(self, direction: str):
        """Record traffic change."""
        self.traffic_changes_total.labels(direction=direction).inc()
    
    def set_backlinks_count(self, count: int):
        """Set total backlinks."""
        self.backlinks_total.set(count)
    
    def record_backlink_acquired(self):
        """Record acquired backlink."""
        self.backlinks_acquired_total.inc()
    
    def record_backlink_lost(self):
        """Record lost backlink."""
        self.backlinks_lost_total.inc()
    
    def record_content_generated(self, content_type: str):
        """Record generated content."""
        self.content_generated_total.labels(content_type=content_type).inc()
    
    def record_content_published(self, platform: str):
        """Record published content."""
        self.content_published_total.labels(platform=platform).inc()
    
    def record_api_error(self, endpoint: str, error_type: str):
        """Record API error."""
        self.api_errors_total.labels(endpoint=endpoint, error_type=error_type).inc()
    
    def record_cache_hit(self, cache_type: str):
        """Record cache hit."""
        self.cache_hits_total.labels(cache_type=cache_type).inc()
    
    def record_cache_miss(self, cache_type: str):
        """Record cache miss."""
        self.cache_misses_total.labels(cache_type=cache_type).inc()
    
    def get_registry(self):
        """Get Prometheus registry."""
        return self.registry


# Global metrics collector instance
_metrics_collector: Optional[MetricsCollector] = None


def get_metrics_collector() -> MetricsCollector:
    """Get or create metrics collector."""
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()
    return _metrics_collector


class MetricsTimer:
    """Context manager for timing operations."""
    
    def __init__(self, collector: MetricsCollector, metric_name: str, **labels):
        self.collector = collector
        self.metric_name = metric_name
        self.labels = labels
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        # Record metric based on type
        if self.metric_name == 'db_query':
            self.collector.record_db_query(**self.labels, duration=duration)
        elif self.metric_name == 'agent_task':
            self.collector.record_agent_task(**self.labels, duration=duration)
