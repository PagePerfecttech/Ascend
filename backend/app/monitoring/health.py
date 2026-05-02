"""Health check and status monitoring."""
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from enum import Enum
from app.core.config import settings


class HealthStatus(str, Enum):
    """Health status enumeration."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class ComponentHealth:
    """Health status of a component."""
    
    def __init__(self, name: str):
        self.name = name
        self.status = HealthStatus.HEALTHY
        self.last_check = datetime.utcnow()
        self.message = "OK"
        self.details: Dict[str, Any] = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'name': self.name,
            'status': self.status.value,
            'last_check': self.last_check.isoformat(),
            'message': self.message,
            'details': self.details
        }


class HealthChecker:
    """Monitors health of application components."""
    
    def __init__(self):
        self.components: Dict[str, ComponentHealth] = {}
        self._setup_components()
    
    def _setup_components(self):
        """Setup default components."""
        self.components['database'] = ComponentHealth('database')
        self.components['redis'] = ComponentHealth('redis')
        self.components['agents'] = ComponentHealth('agents')
        self.components['api'] = ComponentHealth('api')
    
    def register_component(self, name: str) -> ComponentHealth:
        """Register a new component."""
        component = ComponentHealth(name)
        self.components[name] = component
        return component
    
    def update_component_status(
        self,
        name: str,
        status: HealthStatus,
        message: str = "OK",
        details: Optional[Dict[str, Any]] = None
    ):
        """Update component health status."""
        if name not in self.components:
            self.register_component(name)
        
        component = self.components[name]
        component.status = status
        component.message = message
        component.last_check = datetime.utcnow()
        if details:
            component.details = details
    
    def get_component_status(self, name: str) -> Optional[ComponentHealth]:
        """Get component health status."""
        return self.components.get(name)
    
    def get_overall_status(self) -> HealthStatus:
        """Get overall application health status."""
        if not self.components:
            return HealthStatus.HEALTHY
        
        statuses = [c.status for c in self.components.values()]
        
        if any(s == HealthStatus.UNHEALTHY for s in statuses):
            return HealthStatus.UNHEALTHY
        elif any(s == HealthStatus.DEGRADED for s in statuses):
            return HealthStatus.DEGRADED
        else:
            return HealthStatus.HEALTHY
    
    def get_health_report(self) -> Dict[str, Any]:
        """Get complete health report."""
        return {
            'timestamp': datetime.utcnow().isoformat(),
            'status': self.get_overall_status().value,
            'app_name': settings.APP_NAME,
            'version': settings.APP_VERSION,
            'environment': settings.ENVIRONMENT,
            'components': {name: comp.to_dict() for name, comp in self.components.items()}
        }
    
    async def check_database(self) -> bool:
        """Check database connectivity."""
        try:
            # This would be implemented with actual database check
            self.update_component_status('database', HealthStatus.HEALTHY)
            return True
        except Exception as e:
            self.update_component_status(
                'database',
                HealthStatus.UNHEALTHY,
                f"Database check failed: {str(e)}"
            )
            return False
    
    async def check_redis(self) -> bool:
        """Check Redis connectivity."""
        try:
            # This would be implemented with actual Redis check
            if settings.REDIS_URL:
                self.update_component_status('redis', HealthStatus.HEALTHY)
                return True
            else:
                self.update_component_status('redis', HealthStatus.DEGRADED, "Redis not configured")
                return True
        except Exception as e:
            self.update_component_status(
                'redis',
                HealthStatus.UNHEALTHY,
                f"Redis check failed: {str(e)}"
            )
            return False
    
    async def check_agents(self) -> bool:
        """Check agent orchestration."""
        try:
            # This would be implemented with actual agent check
            self.update_component_status('agents', HealthStatus.HEALTHY)
            return True
        except Exception as e:
            self.update_component_status(
                'agents',
                HealthStatus.DEGRADED,
                f"Agent check failed: {str(e)}"
            )
            return False
    
    async def run_all_checks(self) -> Dict[str, Any]:
        """Run all health checks."""
        await asyncio.gather(
            self.check_database(),
            self.check_redis(),
            self.check_agents()
        )
        return self.get_health_report()


# Global health checker instance
_health_checker: Optional[HealthChecker] = None


def get_health_checker() -> HealthChecker:
    """Get or create health checker."""
    global _health_checker
    if _health_checker is None:
        _health_checker = HealthChecker()
    return _health_checker
