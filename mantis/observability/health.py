"""Health check system for monitoring system status."""

from typing import Dict, Any, List, Callable, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import threading


class HealthStatus(Enum):
    """Health check status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class HealthCheck:
    """Represents a health check result."""
    name: str
    status: HealthStatus
    message: str
    timestamp: datetime
    details: Dict[str, Any] = None


class HealthChecker:
    """Health check system."""
    
    def __init__(self):
        """Initialize health checker."""
        self.checks: Dict[str, Callable[[], HealthCheck]] = {}
        self._lock = threading.Lock()
    
    def register_check(self, name: str, check_func: Callable[[], HealthCheck]):
        """
        Register a health check.
        
        Args:
            name: Name of the health check
            check_func: Function that returns HealthCheck
        """
        with self._lock:
            self.checks[name] = check_func
    
    def unregister_check(self, name: str):
        """Unregister a health check."""
        with self._lock:
            if name in self.checks:
                del self.checks[name]
    
    def run_check(self, name: str) -> Optional[HealthCheck]:
        """
        Run a specific health check.
        
        Args:
            name: Name of the check to run
        
        Returns:
            HealthCheck result or None if check not found
        """
        with self._lock:
            check_func = self.checks.get(name)
        
        if not check_func:
            return None
        
        try:
            return check_func()
        except Exception as e:
            return HealthCheck(
                name=name,
                status=HealthStatus.UNHEALTHY,
                message=f"Health check failed: {str(e)}",
                timestamp=datetime.now(),
                details={"error": str(e)}
            )
    
    def run_all_checks(self) -> Dict[str, HealthCheck]:
        """
        Run all registered health checks.
        
        Returns:
            Dictionary of check name to HealthCheck result
        """
        results = {}
        with self._lock:
            check_names = list(self.checks.keys())
        
        for name in check_names:
            results[name] = self.run_check(name)
        
        return results
    
    def get_overall_status(self) -> HealthStatus:
        """
        Get overall system health status.
        
        Returns:
            HealthStatus based on all checks
        """
        results = self.run_all_checks()
        
        if not results:
            return HealthStatus.UNKNOWN
        
        statuses = [check.status for check in results.values() if check]
        
        if HealthStatus.UNHEALTHY in statuses:
            return HealthStatus.UNHEALTHY
        elif HealthStatus.DEGRADED in statuses:
            return HealthStatus.DEGRADED
        elif all(s == HealthStatus.HEALTHY for s in statuses):
            return HealthStatus.HEALTHY
        else:
            return HealthStatus.UNKNOWN
    
    def get_health_report(self) -> Dict[str, Any]:
        """
        Get comprehensive health report.
        
        Returns:
            Dictionary with overall status and all check results
        """
        checks = self.run_all_checks()
        overall_status = self.get_overall_status()
        
        return {
            "status": overall_status.value,
            "timestamp": datetime.now().isoformat(),
            "checks": {
                name: {
                    "status": check.status.value,
                    "message": check.message,
                    "timestamp": check.timestamp.isoformat(),
                    "details": check.details or {}
                }
                for name, check in checks.items()
            }
        }


# Predefined health checks

def create_vector_store_check(vector_store) -> Callable[[], HealthCheck]:
    """Create health check for vector store."""
    def check() -> HealthCheck:
        try:
            stats = vector_store.get_stats()
            total_docs = stats.get("total_documents", 0)
            
            if total_docs == 0:
                return HealthCheck(
                    name="vector_store",
                    status=HealthStatus.DEGRADED,
                    message="Vector store is empty",
                    timestamp=datetime.now(),
                    details=stats
                )
            
            return HealthCheck(
                name="vector_store",
                status=HealthStatus.HEALTHY,
                message=f"Vector store has {total_docs} documents",
                timestamp=datetime.now(),
                details=stats
            )
        except Exception as e:
            return HealthCheck(
                name="vector_store",
                status=HealthStatus.UNHEALTHY,
                message=f"Vector store check failed: {str(e)}",
                timestamp=datetime.now(),
                details={"error": str(e)}
            )
    return check


def create_disk_space_check(min_free_gb: float = 1.0) -> Callable[[], HealthCheck]:
    """Create health check for disk space."""
    def check() -> HealthCheck:
        try:
            import shutil
            total, used, free = shutil.disk_usage("/")
            free_gb = free / (1024 ** 3)
            
            if free_gb < min_free_gb:
                return HealthCheck(
                    name="disk_space",
                    status=HealthStatus.UNHEALTHY,
                    message=f"Low disk space: {free_gb:.2f} GB free",
                    timestamp=datetime.now(),
                    details={"free_gb": free_gb, "min_required_gb": min_free_gb}
                )
            
            return HealthCheck(
                name="disk_space",
                status=HealthStatus.HEALTHY,
                message=f"Disk space OK: {free_gb:.2f} GB free",
                timestamp=datetime.now(),
                details={"free_gb": free_gb}
            )
        except Exception as e:
            return HealthCheck(
                name="disk_space",
                status=HealthStatus.UNKNOWN,
                message=f"Could not check disk space: {str(e)}",
                timestamp=datetime.now(),
                details={"error": str(e)}
            )
    return check

