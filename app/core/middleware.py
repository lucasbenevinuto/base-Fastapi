from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import time
import uuid
from urllib.parse import urlparse
from app.core.logging import get_logger
from app.core.metrics.collector import metrics_collector

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        start_time = time.time()
        
        request.state.request_id = request_id
        
        # Increment active requests counter
        metrics_collector.increment_active_requests()
        
        # Get request size if available
        request_size = None
        if hasattr(request, 'headers') and 'content-length' in request.headers:
            try:
                request_size = int(request.headers['content-length'])
            except ValueError:
                pass
        
        # Extract clean endpoint path
        endpoint_path = urlparse(str(request.url)).path
        
        logger.info(
            "Request started",
            extra={
                "request_id": request_id,
                "method": request.method,
                "url": str(request.url),
                "endpoint": endpoint_path,
                "client_host": request.client.host if request.client else None,
                "user_agent": request.headers.get("user-agent"),
                "request_size": request_size
            }
        )
        
        try:
            response: Response = await call_next(request)
        except Exception as e:
            # Handle unhandled exceptions
            metrics_collector.decrement_active_requests()
            logger.error(
                "Request failed with unhandled exception",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "url": str(request.url),
                    "endpoint": endpoint_path,
                    "error": str(e),
                    "process_time": round(time.time() - start_time, 4)
                }
            )
            raise
        
        process_time = time.time() - start_time
        
        # Get response size if available
        response_size = None
        if hasattr(response, 'headers') and 'content-length' in response.headers:
            try:
                response_size = int(response.headers['content-length'])
            except ValueError:
                pass
        
        # Record metrics
        metrics_collector.record_request(
            method=request.method,
            endpoint=endpoint_path,
            status_code=response.status_code,
            response_time=process_time,
            request_size=request_size,
            response_size=response_size
        )
        
        # Decrement active requests counter
        metrics_collector.decrement_active_requests()
        
        logger.info(
            "Request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "url": str(request.url),
                "endpoint": endpoint_path,
                "status_code": response.status_code,
                "process_time": round(process_time, 4),
                "response_size": response_size
            }
        )
        
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(round(process_time, 4))
        
        return response


def setup_middleware(app: FastAPI):
    from app.core.config import settings
    
    # CORS middleware with more restrictive settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=settings.cors_allow_methods,
        allow_headers=settings.cors_allow_headers,
    )
    
    # Trusted host middleware with specific allowed hosts
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts
    )
    
    # Request logging middleware
    app.add_middleware(RequestLoggingMiddleware)