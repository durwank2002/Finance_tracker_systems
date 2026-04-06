"""
main.py-Application entry point.
Creates the FastAPI app, registers routers, adds middleware, and sets up logging.
Run with: uvicorn app.main:app --reload
"""
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.api.routes import auth, records, analytics

# -------------------------------------------------------------------
# Logging Setup
# -------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# -------------------------------------------------------------------
# App lifespan (runs on startup / shutdown)
# -------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Finance Tracker API starting up...")
    yield
    logger.info("🛑 Finance Tracker API shutting down...")


# -------------------------------------------------------------------
# Create FastAPI app
# -------------------------------------------------------------------
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A Finance Tracking REST API with JWT auth, role-based access control, "
        "financial record CRUD, and analytics.\n\n"
        "**Roles:** admin > analyst > viewer\n\n"
        "**Auth:** Use `/auth/login` to get a token, then click 'Authorize' above."
    ),
    version="1.0.0",
    docs_url="/docs",       # Swagger UI /docs
    redoc_url="/redoc",     # Redoc at /redoc
    lifespan=lifespan,
)


# -------------------------------------------------------------------
# CORS Middleware - allow all origins for development
# -------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------------------------------------------
# Request logging middleware
# -------------------------------------------------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """ """
    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 2)
    logger.info(f"{request.method} {request.url.path} → {response.status_code} ({duration}ms)")
    return response


# -------------------------------------------------------------------
# Global error handler - catches unhandled exceptions
# -------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."},
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Database error. Please check your data and database connection."},
    )


# -------------------------------------------------------------------
# Register routers
# -------------------------------------------------------------------
app.include_router(auth.router,      prefix="/api/v1")
app.include_router(records.router,   prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")


# -------------------------------------------------------------------
# Root endpoint
# -------------------------------------------------------------------
@app.get("/", tags=["Health"])
def root():
    """Health Check Endpoint"""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs",
    }
