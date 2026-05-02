"""Monitoring and health check endpoints."""
from fastapi import APIRouter, HTTPException
from app.monitoring.metrics import get_metrics_collector
from app.monitoring.health import get_health_checker, HealthStatus
from app.monitoring.alerts import get_alert_manager
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

router = APIRouter(prefix="/api/v1/monitoring", tags=["monitoring"])


@router.get("/metrics")
async def get_metrics():
    """Get Prometheus metrics."""
    metrics = get_metrics_collector()
    return generate_latest(metrics.get_registry()).decode('utf-8')


@router.get("/health")
async def health_check():
    """Get application health status."""
    health_checker = get_health_checker()
    report = await health_checker.run_all_checks()
    
    # Return 503 if unhealthy
    if report['status'] == HealthStatus.UNHEALTHY.value:
        raise HTTPException(status_code=503, detail=report)
    
    return report


@router.get("/health/components")
async def get_component_health():
    """Get health status of individual components."""
    health_checker = get_health_checker()
    return {
        name: component.to_dict()
        for name, component in health_checker.components.items()
    }


@router.get("/health/components/{component_name}")
async def get_component_health_detail(component_name: str):
    """Get health status of a specific component."""
    health_checker = get_health_checker()
    component = health_checker.get_component_status(component_name)
    
    if not component:
        raise HTTPException(status_code=404, detail=f"Component '{component_name}' not found")
    
    return component.to_dict()


@router.get("/alerts")
async def get_active_alerts():
    """Get active alerts."""
    alert_manager = get_alert_manager()
    return {
        'active_alerts': [alert.to_dict() for alert in alert_manager.get_active_alerts()],
        'count': len(alert_manager.get_active_alerts())
    }


@router.get("/alerts/history")
async def get_alert_history(limit: int = 100):
    """Get alert history."""
    alert_manager = get_alert_manager()
    return {
        'alerts': [alert.to_dict() for alert in alert_manager.get_alert_history(limit)],
        'count': len(alert_manager.get_alert_history(limit))
    }


@router.get("/alerts/severity/{severity}")
async def get_alerts_by_severity(severity: str):
    """Get alerts by severity."""
    from app.monitoring.alerts import AlertSeverity
    
    try:
        sev = AlertSeverity(severity)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid severity: {severity}")
    
    alert_manager = get_alert_manager()
    return {
        'severity': severity,
        'alerts': [alert.to_dict() for alert in alert_manager.get_alerts_by_severity(sev)],
        'count': len(alert_manager.get_alerts_by_severity(sev))
    }


@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    """Acknowledge an alert."""
    alert_manager = get_alert_manager()
    alert_manager.acknowledge_alert(alert_id)
    return {'status': 'acknowledged', 'alert_id': alert_id}


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    """Resolve an alert."""
    alert_manager = get_alert_manager()
    alert_manager.resolve_alert(alert_id)
    return {'status': 'resolved', 'alert_id': alert_id}


@router.get("/traces/{trace_id}")
async def get_trace(trace_id: str):
    """Get trace details."""
    from app.monitoring.tracing import get_tracer
    
    tracer = get_tracer()
    trace = tracer.get_trace(trace_id)
    
    if not trace['spans']:
        raise HTTPException(status_code=404, detail=f"Trace '{trace_id}' not found")
    
    return trace
