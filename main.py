from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference
from app.api.v1.users import router as users_router
from app.core.config import settings
from app.core.middleware import setup_middleware
from app.core.exceptions import setup_exception_handlers
from app.core.logging import setup_logging
from app.core.health import health_checker
from app.core.metrics.collector import metrics_collector

setup_logging()

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Manage application lifespan events"""
    # Startup
    metrics_collector.start()
    yield
    # Shutdown
    await metrics_collector.stop()

app = FastAPI(
    title=settings.project_name,
    description="API assíncrona para sistema imobiliário",
    version=settings.version,
    debug=settings.debug,
    lifespan=lifespan
)

setup_middleware(app)
setup_exception_handlers(app)

app.include_router(users_router, prefix=f"{settings.api_v1_prefix}/users", tags=["users"])

@app.get("/")
async def root():
    return {"message": "Imobiliária API - FastAPI com SQLAlchemy e PostgreSQL"}

@app.get("/health")
async def health_check():
    return await health_checker.simple_health_check()

@app.get("/health/detailed")
async def detailed_health_check():
    return await health_checker.comprehensive_health_check()

@app.get("/metrics")
async def get_metrics():
    return metrics_collector.get_comprehensive_metrics()

@app.get("/scalar", response_class=HTMLResponse, include_in_schema=False)
async def scalar_html():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8007,
        reload=settings.debug
    )