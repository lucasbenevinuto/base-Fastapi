import asyncio
import time
import psutil
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.database import AsyncSessionLocal
from app.core.logging import get_logger
from app.core.metrics.collector import metrics_collector

logger = get_logger(__name__)


class HealthChecker:
    def __init__(self):
        self.start_time = time.time()

    async def check_database(self) -> Dict[str, Any]:
        """Check database connection and performance"""
        try:
            start_time = time.time()
            
            async with AsyncSessionLocal() as session:
                # Simple query to check connection
                await session.execute(text("SELECT 1"))
                
                # Check if we can create a transaction
                await session.execute(text("SELECT NOW()"))
                
                query_time = time.time() - start_time
                
                return {
                    "status": "healthy",
                    "response_time_ms": round(query_time * 1000, 2),
                    "connection": "active"
                }
                
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "connection": "failed"
            }

    def check_system_resources(self) -> Dict[str, Any]:
        """Check system resource usage"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=0.1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Determine health status based on thresholds
            status = "healthy"
            warnings = []
            
            if cpu_percent > 80:
                status = "warning"
                warnings.append("High CPU usage")
            
            if memory.percent > 85:
                status = "warning"
                warnings.append("High memory usage")
            
            if disk.percent > 90:
                status = "critical"
                warnings.append("Low disk space")
            
            return {
                "status": status,
                "warnings": warnings,
                "cpu": {
                    "usage_percent": round(cpu_percent, 2),
                    "count": psutil.cpu_count()
                },
                "memory": {
                    "usage_percent": round(memory.percent, 2),
                    "used_mb": round(memory.used / (1024 * 1024), 2),
                    "available_mb": round(memory.available / (1024 * 1024), 2),
                    "total_mb": round(memory.total / (1024 * 1024), 2)
                },
                "disk": {
                    "usage_percent": round(disk.percent, 2),
                    "used_gb": round(disk.used / (1024 * 1024 * 1024), 2),
                    "free_gb": round(disk.free / (1024 * 1024 * 1024), 2),
                    "total_gb": round(disk.total / (1024 * 1024 * 1024), 2)
                }
            }
            
        except Exception as e:
            logger.error(f"System resource check failed: {e}")
            return {
                "status": "error",
                "error": str(e)
            }

    def get_application_info(self) -> Dict[str, Any]:
        """Get application-specific information"""
        uptime_seconds = int(time.time() - self.start_time)
        
        # Convert uptime to human readable format
        days = uptime_seconds // 86400
        hours = (uptime_seconds % 86400) // 3600
        minutes = (uptime_seconds % 3600) // 60
        seconds = uptime_seconds % 60
        
        uptime_str = f"{days}d {hours}h {minutes}m {seconds}s"
        
        return {
            "version": "1.0.0",
            "environment": "development",  # This could come from config
            "uptime_seconds": uptime_seconds,
            "uptime_human": uptime_str,
            "python_version": psutil.PROCFS_PATH,  # Could get actual Python version
            "process_id": psutil.Process().pid
        }

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics from collector"""
        try:
            return {
                "status": "healthy",
                "metrics": metrics_collector.get_request_stats(time_window_minutes=5),
                "active_requests": metrics_collector._active_requests
            }
        except Exception as e:
            logger.error(f"Performance metrics check failed: {e}")
            return {
                "status": "error",
                "error": str(e)
            }

    async def comprehensive_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        health_data = {
            "timestamp": time.time(),
            "overall_status": "healthy",
            "checks": {}
        }
        
        # Database check
        db_health = await self.check_database()
        health_data["checks"]["database"] = db_health
        
        # System resources check
        system_health = self.check_system_resources()
        health_data["checks"]["system"] = system_health
        
        # Application info
        app_info = self.get_application_info()
        health_data["checks"]["application"] = app_info
        
        # Performance metrics
        performance = self.get_performance_metrics()
        health_data["checks"]["performance"] = performance
        
        # Determine overall status
        statuses = [
            db_health.get("status", "unknown"),
            system_health.get("status", "unknown"),
            performance.get("status", "unknown")
        ]
        
        if "unhealthy" in statuses or "critical" in statuses:
            health_data["overall_status"] = "unhealthy"
        elif "warning" in statuses or "error" in statuses:
            health_data["overall_status"] = "warning"
        else:
            health_data["overall_status"] = "healthy"
        
        return health_data

    async def simple_health_check(self) -> Dict[str, str]:
        """Simple health check for basic monitoring"""
        try:
            # Quick database ping
            async with AsyncSessionLocal() as session:
                await session.execute(text("SELECT 1"))
            
            return {"status": "healthy", "message": "All systems operational"}
            
        except Exception as e:
            logger.error(f"Simple health check failed: {e}")
            return {"status": "unhealthy", "message": f"System issue: {str(e)}"}


# Global health checker instance
health_checker = HealthChecker()