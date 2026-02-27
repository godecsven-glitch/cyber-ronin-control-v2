"""FastAPI application bootstrap with production resilience."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from api.middleware.exception_handler import global_exception_handler
from api.middleware.request_id import REQUEST_ID_HEADER, RequestIdMiddleware
from api.middleware.metrics import PrometheusMiddleware, get_metrics, CONTENT_TYPE_LATEST
from api.routes import missions
from api.routes import call_sheets
from api.routes import documents
from api.routes import user_documents
from api.routes import auth
from api.routes import audit_logs
from api.routes import org_readiness
from api.routes import org_alerts
from api.routes import shogun
from api.routes import projects
from api.routes import storage_settings
from api.routes import document_generator
from api.routes import ui
from core.config import ConfigurationError, initialize_config
from core.logging_config import setup_logging
from api.lifecycle import lifespan, is_ready

# Initialize configuration at module load (fail fast)
try:
    config = initialize_config()
except ConfigurationError as e:
    # Use basic logging for startup errors
    import sys
    print(f"FATAL: Configuration error: {e}", file=sys.stderr)
    raise SystemExit(1)

# Setup structured logging
setup_logging(
    log_level=config.log_level,
    structured=config.structured_logging,
)

logger = logging.getLogger(__name__)

# Create FastAPI app with lifespan management
app = FastAPI(
    title="Cyber Ronin Control API",
    description="Multi-agent production coordination system",
    version="0.1.0",
    lifespan=lifespan,
)

# Add exception handler (must be before other handlers)
app.add_exception_handler(Exception, global_exception_handler)

# Add request ID middleware (must be before auth/rate limit)
app.add_middleware(RequestIdMiddleware)

# Add Prometheus metrics middleware (tracks all HTTP requests)
app.add_middleware(PrometheusMiddleware)

# Register routes
app.include_router(auth.router)
app.include_router(missions.router, prefix="/missions", tags=["missions"])
app.include_router(call_sheets.router)
app.include_router(documents.router)
app.include_router(user_documents.router)
app.include_router(audit_logs.router)
app.include_router(org_readiness.router)
app.include_router(org_alerts.router)
app.include_router(shogun.router)
app.include_router(projects.router)
app.include_router(storage_settings.router)
app.include_router(document_generator.router)
app.include_router(ui.router)

# Static assets — must be mounted after routers so /ui paths are not shadowed
app.mount("/static", StaticFiles(directory="static"), name="static")

_templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def landing_page(request: Request):
    """Serve the Cyberronin landing page."""
    return _templates.TemplateResponse("landing.html", {"request": request})


@app.get("/health")
def health_check():
    """
    Liveness probe.
    
    Returns 200 if app is running.
    Kubernetes/Cloud Run uses this to determine if container should be restarted.
    """
    return {
        "status": "healthy",
        "service": "cyber-ronin-control",
    }


@app.get("/ready")
def readiness_check():
    """
    Readiness probe.
    
    Returns 200 if app is ready to serve traffic.
    Checks configuration and repository initialization.
    """
    if not is_ready():
        logger.warning("Readiness check failed: not ready")
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "service": "cyber-ronin-control",
            },
        )

    # Check Firestore health if using Firestore backend
    if config.repository_backend == "firestore":
        try:
            from api.routes.missions import _get_repository
            repo = _get_repository()
            healthy, message = repo.check_health()
            if not healthy:
                logger.warning(f"Readiness check failed: {message}")
                return JSONResponse(
                    status_code=503,
                    content={
                        "status": "not_ready",
                        "service": "cyber-ronin-control",
                        "reason": message,
                    },
                )
        except Exception as e:
            logger.warning(f"Readiness check failed: repository error: {e}")
            return JSONResponse(
                status_code=503,
                content={
                    "status": "not_ready",
                    "service": "cyber-ronin-control",
                    "reason": str(e),
                },
            )

    return {
        "status": "ready",
        "service": "cyber-ronin-control",
        "repository_backend": config.repository_backend,
        "environment": config.environment,
    }


@app.get("/config")
def get_configuration():
    """Get current configuration (safe values only, no secrets)."""
    return {
        "environment": config.environment,
        "repository_backend": config.repository_backend,
        "rate_limit_per_minute": config.rate_limit_per_minute,
        "structured_logging": config.structured_logging,
        "log_level": config.log_level,
        "api_key_configured": config.has_api_key(),
        "anthropic_key_configured": config.anthropic_api_key is not None,
    }


@app.get("/metrics", response_class=PlainTextResponse)
def metrics_endpoint():
    """
    Prometheus metrics endpoint.
    
    Returns metrics in Prometheus text format for scraping.
    Includes HTTP request metrics, business metrics, and custom counters.
    """
    content, content_type = get_metrics()
    return PlainTextResponse(
        content=content.decode("utf-8"),
        media_type=content_type,
    )
