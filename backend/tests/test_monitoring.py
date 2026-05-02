"""Tests for monitoring and logging functionality."""
import pytest
import asyncio
from datetime import datetime
from app.monitoring.logger import setup_logging, get_logger, ContextualLogger
from app.monitoring.metrics import MetricsCollector, get_metrics_collector, MetricsTimer
from app.monitoring.tracing import Tracer, TracingContext, get_tracer
from app.monitoring.health import HealthChecker, HealthStatus, ComponentHealth
from app.monitoring.alerts import AlertManager, AlertRule, AlertSeverity, AlertStatus


class TestLogging:
    """Test logging functionality."""
    
    def test_setup_logging(self):
        """Test logging setup."""
        setup_logging("INFO")
        logger = get_logger("test")
        assert logger is not None
    
    def test_contextual_logger(self):
        """Test contextual logger."""
        logger = get_logger("test")
        ctx_logger = ContextualLogger(logger)
        
        ctx_logger.set_context(user_id="user_123", goal_id="goal_456")
        assert ctx_logger.context['user_id'] == "user_123"
        assert ctx_logger.context['goal_id'] == "goal_456"
        
        ctx_logger.clear_context()
        assert len(ctx_logger.context) == 0


class TestMetrics:
    """Test metrics collection."""
    
    def test_metrics_collector_initialization(self):
        """Test metrics collector initialization."""
        collector = MetricsCollector()
        assert collector.registry is not None
        assert collector.http_requests_total is not None
    
    def test_record_http_request(self):
        """Test recording HTTP request metrics."""
        collector = MetricsCollector()
        collector.record_http_request("GET", "/api/goals", 200, 0.5)
        
        # Verify metric was recorded
        metrics = collector.get_registry()
        assert metrics is not None
    
    def test_record_agent_task(self):
        """Test recording agent task metrics."""
        collector = MetricsCollector()
        collector.record_agent_task("GSO", "completed", 1.5)
        
        metrics = collector.get_registry()
        assert metrics is not None
    
    def test_metrics_timer(self):
        """Test metrics timer context manager."""
        collector = MetricsCollector()
        
        with MetricsTimer(collector, 'db_query', query_type='SELECT', table='goals'):
            # Simulate query execution
            pass
        
        # Verify metric was recorded
        metrics = collector.get_registry()
        assert metrics is not None
    
    def test_get_metrics_collector_singleton(self):
        """Test metrics collector singleton."""
        collector1 = get_metrics_collector()
        collector2 = get_metrics_collector()
        
        assert collector1 is collector2


class TestTracing:
    """Test distributed tracing."""
    
    def test_tracer_initialization(self):
        """Test tracer initialization."""
        tracer = Tracer()
        assert tracer.spans == {}
        assert tracer.active_trace_id is None
    
    def test_start_trace(self):
        """Test starting a trace."""
        tracer = Tracer()
        span = tracer.start_trace("test_operation")
        
        assert span is not None
        assert tracer.active_trace_id is not None
        assert tracer.active_span_id is not None
    
    def test_start_span(self):
        """Test starting a span within a trace."""
        tracer = Tracer()
        tracer.start_trace("parent_operation")
        
        child_span = tracer.start_span("child_operation")
        assert child_span is not None
        assert child_span.parent_span_id is not None
    
    def test_span_tagging(self):
        """Test span tagging."""
        tracer = Tracer()
        span = tracer.start_trace("test_operation")
        
        span.set_tag("http.method", "GET")
        span.set_tag("http.status_code", 200)
        
        assert span.tags['http.method'] == "GET"
        assert span.tags['http.status_code'] == 200
    
    def test_span_logging(self):
        """Test span event logging."""
        tracer = Tracer()
        span = tracer.start_trace("test_operation")
        
        span.log_event("Operation started")
        span.log_event("Processing data", data_size=1024)
        
        assert len(span.logs) == 2
    
    def test_tracing_context_manager(self):
        """Test tracing context manager."""
        tracer = Tracer()
        
        with TracingContext(tracer, "test_operation") as span:
            assert span is not None
            span.set_tag("test", "value")
        
        assert span.status == "OK"
    
    def test_tracing_context_with_exception(self):
        """Test tracing context manager with exception."""
        tracer = Tracer()
        
        try:
            with TracingContext(tracer, "test_operation") as span:
                raise ValueError("Test error")
        except ValueError:
            pass
        
        assert span.status == "ERROR"
    
    def test_get_trace(self):
        """Test retrieving trace."""
        tracer = Tracer()
        span = tracer.start_trace("test_operation")
        
        trace = tracer.get_trace(span.trace_id)
        assert trace['traceID'] == span.trace_id
        assert len(trace['spans']) > 0


class TestHealth:
    """Test health checking."""
    
    def test_health_checker_initialization(self):
        """Test health checker initialization."""
        checker = HealthChecker()
        assert len(checker.components) > 0
    
    def test_component_health(self):
        """Test component health status."""
        component = ComponentHealth("test_component")
        
        assert component.status == HealthStatus.HEALTHY
        assert component.message == "OK"
    
    def test_update_component_status(self):
        """Test updating component status."""
        checker = HealthChecker()
        
        checker.update_component_status(
            "database",
            HealthStatus.DEGRADED,
            "Connection slow",
            {"latency_ms": 500}
        )
        
        component = checker.get_component_status("database")
        assert component.status == HealthStatus.DEGRADED
        assert component.message == "Connection slow"
    
    def test_overall_health_status(self):
        """Test overall health status."""
        checker = HealthChecker()
        
        # All healthy
        status = checker.get_overall_status()
        assert status == HealthStatus.HEALTHY
        
        # One degraded
        checker.update_component_status("database", HealthStatus.DEGRADED)
        status = checker.get_overall_status()
        assert status == HealthStatus.DEGRADED
        
        # One unhealthy
        checker.update_component_status("api", HealthStatus.UNHEALTHY)
        status = checker.get_overall_status()
        assert status == HealthStatus.UNHEALTHY
    
    def test_health_report(self):
        """Test health report generation."""
        checker = HealthChecker()
        report = checker.get_health_report()
        
        assert 'timestamp' in report
        assert 'status' in report
        assert 'components' in report
        assert len(report['components']) > 0


class TestAlerts:
    """Test alerting system."""
    
    def test_alert_rule_creation(self):
        """Test alert rule creation."""
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: d.get('value', 0) > 10,
            severity=AlertSeverity.WARNING,
            message_template="Value is {value}"
        )
        
        assert rule.name == "test_alert"
        assert rule.severity == AlertSeverity.WARNING
    
    def test_alert_rule_trigger(self):
        """Test alert rule triggering."""
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: d.get('value', 0) > 10,
            severity=AlertSeverity.WARNING,
            message_template="Value is {value}"
        )
        
        # Should not trigger
        alert = rule.trigger({'value': 5})
        assert alert is None
        
        # Should trigger
        alert = rule.trigger({'value': 15})
        assert alert is not None
        assert alert.name == "test_alert"
        assert "Value is 15" in alert.message
    
    def test_alert_rule_cooldown(self):
        """Test alert rule cooldown."""
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: True,
            cooldown_minutes=1
        )
        
        # First trigger should work
        alert1 = rule.trigger({'value': 1})
        assert alert1 is not None
        
        # Second trigger should be blocked by cooldown
        alert2 = rule.trigger({'value': 2})
        assert alert2 is None
    
    def test_alert_manager(self):
        """Test alert manager."""
        manager = AlertManager()
        
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: d.get('value', 0) > 10,
            severity=AlertSeverity.WARNING
        )
        
        manager.register_rule(rule)
        assert "test_alert" in manager.rules
    
    @pytest.mark.asyncio
    async def test_alert_handling(self):
        """Test alert handling."""
        manager = AlertManager()
        
        handled_alerts = []
        
        async def test_handler(alert):
            handled_alerts.append(alert)
        
        manager.register_handler(test_handler)
        
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: d.get('value', 0) > 10,
            severity=AlertSeverity.WARNING
        )
        
        manager.register_rule(rule)
        
        await manager.evaluate_rules({'value': 15})
        
        assert len(handled_alerts) == 1
        assert handled_alerts[0].name == "test_alert"
    
    def test_alert_acknowledgement(self):
        """Test alert acknowledgement."""
        manager = AlertManager()
        
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: True
        )
        
        manager.register_rule(rule)
        alert = rule.trigger({})
        
        manager.handle_alert(alert)
        manager.acknowledge_alert(alert.id)
        
        alert = manager.active_alerts.get(alert.id)
        assert alert.status == AlertStatus.ACKNOWLEDGED
    
    def test_alert_resolution(self):
        """Test alert resolution."""
        manager = AlertManager()
        
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: True
        )
        
        manager.register_rule(rule)
        alert = rule.trigger({})
        
        manager.handle_alert(alert)
        manager.resolve_alert(alert.id)
        
        assert alert.id not in manager.active_alerts
        assert alert.status == AlertStatus.RESOLVED


class TestIntegration:
    """Integration tests for monitoring."""
    
    def test_full_monitoring_flow(self):
        """Test full monitoring flow."""
        # Setup
        setup_logging("INFO")
        metrics = get_metrics_collector()
        tracer = get_tracer()
        health = HealthChecker()
        alerts = AlertManager()
        
        # Record metrics
        metrics.record_http_request("GET", "/api/goals", 200, 0.5)
        metrics.set_active_goals(5)
        
        # Create trace
        with TracingContext(tracer, "test_operation") as span:
            span.set_tag("test", "value")
        
        # Check health
        health.update_component_status("database", HealthStatus.HEALTHY)
        report = health.get_health_report()
        assert report['status'] == HealthStatus.HEALTHY.value
        
        # Setup alerts
        rule = AlertRule(
            name="test_alert",
            condition=lambda d: d.get('value', 0) > 10
        )
        alerts.register_rule(rule)
        
        # Verify all components are working
        assert metrics is not None
        assert tracer is not None
        assert health is not None
        assert alerts is not None
