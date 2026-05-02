"""Standalone tests for monitoring components (no app dependencies)."""
import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.monitoring.metrics import MetricsCollector, MetricsTimer
from app.monitoring.tracing import Tracer, TracingContext, Span
from app.monitoring.health import HealthChecker, HealthStatus, ComponentHealth
from app.monitoring.alerts import AlertManager, AlertRule, AlertSeverity, AlertStatus


class TestMetricsCollector:
    """Test metrics collector."""
    
    def test_initialization(self):
        """Test metrics collector initialization."""
        collector = MetricsCollector()
        assert collector.registry is not None
        assert collector.http_requests_total is not None
        assert collector.agent_tasks_total is not None
    
    def test_record_http_request(self):
        """Test recording HTTP request."""
        collector = MetricsCollector()
        collector.record_http_request("GET", "/api/goals", 200, 0.5)
        # Should not raise
    
    def test_record_agent_task(self):
        """Test recording agent task."""
        collector = MetricsCollector()
        collector.record_agent_task("GSO", "completed", 1.5)
        # Should not raise
    
    def test_set_metrics(self):
        """Test setting gauge metrics."""
        collector = MetricsCollector()
        collector.set_active_goals(5)
        collector.set_tracked_rankings(100)
        collector.set_backlinks_count(50)
        # Should not raise


class TestTracer:
    """Test distributed tracer."""
    
    def test_start_trace(self):
        """Test starting a trace."""
        tracer = Tracer()
        span = tracer.start_trace("test_operation")
        
        assert span is not None
        assert span.operation_name == "test_operation"
        assert tracer.get_active_trace_id() is not None
    
    def test_start_span(self):
        """Test starting a span."""
        tracer = Tracer()
        tracer.start_trace("parent")
        child = tracer.start_span("child")
        
        assert child is not None
        assert child.parent_span_id is not None
    
    def test_span_tagging(self):
        """Test span tagging."""
        tracer = Tracer()
        span = tracer.start_trace("test")
        
        span.set_tag("key", "value")
        assert span.tags["key"] == "value"
    
    def test_span_logging(self):
        """Test span event logging."""
        tracer = Tracer()
        span = tracer.start_trace("test")
        
        span.log_event("Test event")
        assert len(span.logs) == 1
    
    def test_span_duration(self):
        """Test span duration calculation."""
        tracer = Tracer()
        span = tracer.start_trace("test")
        span.finish()
        
        duration = span.duration_ms()
        assert duration >= 0
    
    def test_tracing_context(self):
        """Test tracing context manager."""
        tracer = Tracer()
        
        with TracingContext(tracer, "test") as span:
            assert span is not None
        
        assert span.status == "OK"
    
    def test_tracing_context_error(self):
        """Test tracing context with error."""
        tracer = Tracer()
        
        try:
            with TracingContext(tracer, "test") as span:
                raise ValueError("Test error")
        except ValueError:
            pass
        
        assert span.status == "ERROR"


class TestHealthChecker:
    """Test health checker."""
    
    def test_initialization(self):
        """Test health checker initialization."""
        checker = HealthChecker()
        assert len(checker.components) > 0
    
    def test_component_health(self):
        """Test component health."""
        component = ComponentHealth("test")
        assert component.status == HealthStatus.HEALTHY
    
    def test_update_status(self):
        """Test updating component status."""
        checker = HealthChecker()
        checker.update_component_status("database", HealthStatus.DEGRADED, "Slow")
        
        component = checker.get_component_status("database")
        assert component.status == HealthStatus.DEGRADED
    
    def test_overall_status_healthy(self):
        """Test overall status when all healthy."""
        checker = HealthChecker()
        status = checker.get_overall_status()
        assert status == HealthStatus.HEALTHY
    
    def test_overall_status_degraded(self):
        """Test overall status when degraded."""
        checker = HealthChecker()
        checker.update_component_status("database", HealthStatus.DEGRADED)
        status = checker.get_overall_status()
        assert status == HealthStatus.DEGRADED
    
    def test_overall_status_unhealthy(self):
        """Test overall status when unhealthy."""
        checker = HealthChecker()
        checker.update_component_status("database", HealthStatus.UNHEALTHY)
        status = checker.get_overall_status()
        assert status == HealthStatus.UNHEALTHY
    
    def test_health_report(self):
        """Test health report generation."""
        checker = HealthChecker()
        report = checker.get_health_report()
        
        assert "timestamp" in report
        assert "status" in report
        assert "components" in report


class TestAlertManager:
    """Test alert manager."""
    
    def test_alert_rule_creation(self):
        """Test creating alert rule."""
        rule = AlertRule(
            name="test",
            condition=lambda d: d.get("value", 0) > 10,
            severity=AlertSeverity.WARNING
        )
        
        assert rule.name == "test"
        assert rule.severity == AlertSeverity.WARNING
    
    def test_alert_rule_trigger(self):
        """Test alert rule triggering."""
        rule = AlertRule(
            name="test",
            condition=lambda d: d.get("value", 0) > 10
        )
        
        # Should not trigger
        alert = rule.trigger({"value": 5})
        assert alert is None
        
        # Should trigger
        alert = rule.trigger({"value": 15})
        assert alert is not None
    
    def test_alert_manager_register_rule(self):
        """Test registering alert rule."""
        manager = AlertManager()
        rule = AlertRule(
            name="test",
            condition=lambda d: True
        )
        
        manager.register_rule(rule)
        assert "test" in manager.rules
    
    @pytest.mark.asyncio
    async def test_alert_acknowledgement(self):
        """Test alert acknowledgement."""
        manager = AlertManager()
        rule = AlertRule(name="test", condition=lambda d: True)
        manager.register_rule(rule)
        
        alert = rule.trigger({})
        await manager.handle_alert(alert)
        manager.acknowledge_alert(alert.id)
        
        alert = manager.active_alerts.get(alert.id)
        assert alert is not None
        assert alert.status == AlertStatus.ACKNOWLEDGED
    
    @pytest.mark.asyncio
    async def test_alert_resolution(self):
        """Test alert resolution."""
        manager = AlertManager()
        rule = AlertRule(name="test", condition=lambda d: True)
        manager.register_rule(rule)
        
        alert = rule.trigger({})
        await manager.handle_alert(alert)
        manager.resolve_alert(alert.id)
        
        assert alert.id not in manager.active_alerts
        assert alert.status == AlertStatus.RESOLVED


class TestMetricsTimer:
    """Test metrics timer."""
    
    def test_timer_context(self):
        """Test metrics timer context manager."""
        collector = MetricsCollector()
        
        with MetricsTimer(collector, 'db_query', query_type='SELECT', table='goals'):
            pass
        
        # Should not raise


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
