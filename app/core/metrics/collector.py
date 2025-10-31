import time
import psutil
import asyncio
from typing import Dict, Any, Optional
from collections import defaultdict, deque
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class RequestMetric:
    timestamp: float
    method: str
    endpoint: str
    status_code: int
    response_time: float
    request_size: Optional[int] = None
    response_size: Optional[int] = None


@dataclass
class SystemMetrics:
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    disk_percent: float
    active_connections: int = 0


class MetricsCollector:
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.request_metrics: deque = deque(maxlen=max_history)
        self.system_metrics: deque = deque(maxlen=max_history)
        self.endpoint_counters = defaultdict(int)
        self.status_counters = defaultdict(int)
        self.error_counters = defaultdict(int)
        self._start_time = time.time()
        self._active_requests = 0
        self._metrics_task: Optional[asyncio.Task] = None

    def start(self):
        """Start the metrics collection task"""
        if self._metrics_task is None:
            self._metrics_task = asyncio.create_task(self._collect_system_metrics())
            logger.info("Metrics collection started")

    async def stop(self):
        """Stop the metrics collection task"""
        if self._metrics_task is not None:
            self._metrics_task.cancel()
            try:
                await self._metrics_task
            except asyncio.CancelledError:
                pass
            self._metrics_task = None
            logger.info("Metrics collection stopped")

    def record_request(
        self,
        method: str,
        endpoint: str,
        status_code: int,
        response_time: float,
        request_size: Optional[int] = None,
        response_size: Optional[int] = None
    ):
        """Record a request metric"""
        metric = RequestMetric(
            timestamp=time.time(),
            method=method,
            endpoint=endpoint,
            status_code=status_code,
            response_time=response_time,
            request_size=request_size,
            response_size=response_size
        )
        
        self.request_metrics.append(metric)
        self.endpoint_counters[f"{method} {endpoint}"] += 1
        self.status_counters[status_code] += 1
        
        if status_code >= 400:
            self.error_counters[f"{method} {endpoint}"] += 1

    def increment_active_requests(self):
        """Increment active request counter"""
        self._active_requests += 1

    def decrement_active_requests(self):
        """Decrement active request counter"""
        self._active_requests = max(0, self._active_requests - 1)

    async def _collect_system_metrics(self):
        """Collect system metrics periodically"""
        while True:
            try:
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                
                metric = SystemMetrics(
                    timestamp=time.time(),
                    cpu_percent=cpu_percent,
                    memory_percent=memory.percent,
                    memory_used_mb=memory.used / (1024 * 1024),
                    disk_percent=disk.percent,
                    active_connections=self._active_requests
                )
                
                self.system_metrics.append(metric)
                
            except Exception as e:
                logger.error(f"Error collecting system metrics: {e}")
            
            await asyncio.sleep(30)  # Collect every 30 seconds

    def get_request_stats(self, time_window_minutes: int = 5) -> Dict[str, Any]:
        """Get request statistics for the specified time window"""
        cutoff_time = time.time() - (time_window_minutes * 60)
        recent_metrics = [m for m in self.request_metrics if m.timestamp >= cutoff_time]
        
        if not recent_metrics:
            return {
                "total_requests": 0,
                "avg_response_time": 0,
                "min_response_time": 0,
                "max_response_time": 0,
                "p95_response_time": 0,
                "error_rate": 0,
                "requests_per_minute": 0
            }

        response_times = [m.response_time for m in recent_metrics]
        response_times.sort()
        
        total_requests = len(recent_metrics)
        error_requests = len([m for m in recent_metrics if m.status_code >= 400])
        
        p95_index = int(len(response_times) * 0.95)
        p95_response_time = response_times[p95_index] if p95_index < len(response_times) else response_times[-1]
        
        return {
            "total_requests": total_requests,
            "avg_response_time": sum(response_times) / len(response_times),
            "min_response_time": min(response_times),
            "max_response_time": max(response_times),
            "p95_response_time": p95_response_time,
            "error_rate": (error_requests / total_requests) * 100,
            "requests_per_minute": total_requests / time_window_minutes
        }

    def get_system_stats(self) -> Dict[str, Any]:
        """Get latest system statistics"""
        if not self.system_metrics:
            return {
                "cpu_percent": 0,
                "memory_percent": 0,
                "memory_used_mb": 0,
                "disk_percent": 0,
                "active_requests": 0,
                "uptime_seconds": 0
            }

        latest = self.system_metrics[-1]
        
        return {
            "cpu_percent": latest.cpu_percent,
            "memory_percent": latest.memory_percent,
            "memory_used_mb": latest.memory_used_mb,
            "disk_percent": latest.disk_percent,
            "active_requests": self._active_requests,
            "uptime_seconds": int(time.time() - self._start_time)
        }

    def get_endpoint_stats(self) -> Dict[str, Any]:
        """Get endpoint usage statistics"""
        total_requests = sum(self.endpoint_counters.values())
        
        if total_requests == 0:
            return {"endpoints": [], "most_used": None, "error_prone": []}
        
        # Sort endpoints by usage
        sorted_endpoints = sorted(
            self.endpoint_counters.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        # Get error-prone endpoints
        error_prone = sorted(
            [(endpoint, count) for endpoint, count in self.error_counters.items() if count > 0],
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            "endpoints": [
                {
                    "endpoint": endpoint,
                    "requests": count,
                    "percentage": (count / total_requests) * 100
                }
                for endpoint, count in sorted_endpoints[:10]  # Top 10
            ],
            "most_used": sorted_endpoints[0] if sorted_endpoints else None,
            "error_prone": error_prone[:5]  # Top 5 error-prone
        }

    def get_comprehensive_metrics(self) -> Dict[str, Any]:
        """Get all metrics in a comprehensive format"""
        return {
            "timestamp": datetime.now().isoformat(),
            "request_stats": self.get_request_stats(),
            "system_stats": self.get_system_stats(),
            "endpoint_stats": self.get_endpoint_stats(),
            "status_code_distribution": dict(self.status_counters),
            "total_endpoints_tracked": len(self.endpoint_counters),
            "total_requests_all_time": sum(self.endpoint_counters.values())
        }


# Global metrics collector instance
metrics_collector = MetricsCollector()