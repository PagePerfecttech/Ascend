"""Alerting system for monitoring."""
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass
import asyncio


class AlertSeverity(str, Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    """Alert status."""
    ACTIVE = "active"
    RESOLVED = "resolved"
    ACKNOWLEDGED = "acknowledged"


@dataclass
class Alert:
    """Alert object."""
    id: str
    name: str
    severity: AlertSeverity
    message: str
    status: AlertStatus
    created_at: datetime
    resolved_at: Optional[datetime] = None
    acknowledged_at: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'severity': self.severity.value,
            'message': self.message,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'metadata': self.metadata or {}
        }


class AlertRule:
    """Alert rule definition."""
    
    def __init__(
        self,
        name: str,
        condition: Callable[[Dict[str, Any]], bool],
        severity: AlertSeverity = AlertSeverity.WARNING,
        message_template: str = "",
        cooldown_minutes: int = 5
    ):
        self.name = name
        self.condition = condition
        self.severity = severity
        self.message_template = message_template
        self.cooldown_minutes = cooldown_minutes
        self.last_triggered: Optional[datetime] = None
    
    def should_trigger(self, data: Dict[str, Any]) -> bool:
        """Check if alert should trigger."""
        # Check cooldown
        if self.last_triggered:
            cooldown_end = self.last_triggered + timedelta(minutes=self.cooldown_minutes)
            if datetime.utcnow() < cooldown_end:
                return False
        
        # Check condition
        try:
            return self.condition(data)
        except Exception:
            return False
    
    def trigger(self, data: Dict[str, Any]) -> Optional[Alert]:
        """Trigger the alert."""
        if not self.should_trigger(data):
            return None
        
        self.last_triggered = datetime.utcnow()
        
        # Format message
        message = self.message_template.format(**data) if self.message_template else self.name
        
        alert = Alert(
            id=f"{self.name}_{datetime.utcnow().timestamp()}",
            name=self.name,
            severity=self.severity,
            message=message,
            status=AlertStatus.ACTIVE,
            created_at=datetime.utcnow(),
            metadata=data
        )
        
        return alert


class AlertManager:
    """Manages alerts and alert rules."""
    
    def __init__(self):
        self.rules: Dict[str, AlertRule] = {}
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []
        self.handlers: List[Callable[[Alert], None]] = []
    
    def register_rule(self, rule: AlertRule):
        """Register an alert rule."""
        self.rules[rule.name] = rule
    
    def register_handler(self, handler: Callable[[Alert], None]):
        """Register an alert handler (e.g., email, Slack, etc.)."""
        self.handlers.append(handler)
    
    async def evaluate_rules(self, data: Dict[str, Any]):
        """Evaluate all rules against data."""
        for rule in self.rules.values():
            alert = rule.trigger(data)
            if alert:
                await self.handle_alert(alert)
    
    async def handle_alert(self, alert: Alert):
        """Handle a triggered alert."""
        self.active_alerts[alert.id] = alert
        self.alert_history.append(alert)
        
        # Call all handlers
        for handler in self.handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(alert)
                else:
                    handler(alert)
            except Exception as e:
                # Log handler error but continue
                pass
    
    def acknowledge_alert(self, alert_id: str):
        """Acknowledge an alert."""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.status = AlertStatus.ACKNOWLEDGED
            alert.acknowledged_at = datetime.utcnow()
    
    def resolve_alert(self, alert_id: str):
        """Resolve an alert."""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.status = AlertStatus.RESOLVED
            alert.resolved_at = datetime.utcnow()
            del self.active_alerts[alert_id]
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active alerts."""
        return list(self.active_alerts.values())
    
    def get_alert_history(self, limit: int = 100) -> List[Alert]:
        """Get alert history."""
        return self.alert_history[-limit:]
    
    def get_alerts_by_severity(self, severity: AlertSeverity) -> List[Alert]:
        """Get alerts by severity."""
        return [a for a in self.active_alerts.values() if a.severity == severity]


# Global alert manager instance
_alert_manager: Optional[AlertManager] = None


def get_alert_manager() -> AlertManager:
    """Get or create alert manager."""
    global _alert_manager
    if _alert_manager is None:
        _alert_manager = AlertManager()
        _setup_default_rules()
    return _alert_manager


def _setup_default_rules():
    """Setup default alert rules."""
    manager = _alert_manager
    
    # High error rate alert
    manager.register_rule(AlertRule(
        name="high_error_rate",
        condition=lambda d: d.get('error_rate', 0) > 0.05,
        severity=AlertSeverity.CRITICAL,
        message_template="Error rate is {error_rate:.2%}",
        cooldown_minutes=5
    ))
    
    # Database connection pool exhausted
    manager.register_rule(AlertRule(
        name="db_pool_exhausted",
        condition=lambda d: d.get('db_connections_active', 0) >= d.get('db_pool_size', 20),
        severity=AlertSeverity.CRITICAL,
        message_template="Database connection pool exhausted: {db_connections_active}/{db_pool_size}",
        cooldown_minutes=5
    ))
    
    # High response time
    manager.register_rule(AlertRule(
        name="high_response_time",
        condition=lambda d: d.get('p95_response_time_ms', 0) > 1000,
        severity=AlertSeverity.WARNING,
        message_template="P95 response time is {p95_response_time_ms}ms",
        cooldown_minutes=10
    ))
    
    # Agent task failure
    manager.register_rule(AlertRule(
        name="agent_task_failure",
        condition=lambda d: d.get('agent_status') == 'error',
        severity=AlertSeverity.WARNING,
        message_template="Agent {agent_type} failed: {error_message}",
        cooldown_minutes=5
    ))
    
    # Ranking drop alert
    manager.register_rule(AlertRule(
        name="ranking_drop",
        condition=lambda d: d.get('ranking_change', 0) < -5,
        severity=AlertSeverity.WARNING,
        message_template="Ranking dropped {ranking_change} positions for {keyword}",
        cooldown_minutes=60
    ))
    
    # Traffic drop alert
    manager.register_rule(AlertRule(
        name="traffic_drop",
        condition=lambda d: d.get('traffic_change_percent', 0) < -20,
        severity=AlertSeverity.WARNING,
        message_template="Organic traffic dropped {traffic_change_percent:.1f}%",
        cooldown_minutes=60
    ))


# Alert handlers
async def log_alert_handler(alert: Alert):
    """Log alert to console."""
    print(f"[{alert.severity.upper()}] {alert.name}: {alert.message}")


async def email_alert_handler(alert: Alert):
    """Send alert via email (placeholder)."""
    # This would be implemented with actual email service
    pass


async def slack_alert_handler(alert: Alert):
    """Send alert to Slack (placeholder)."""
    # This would be implemented with actual Slack integration
    pass
