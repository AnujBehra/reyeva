"""Rayeva AI Systems – FastAPI application entry point."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import ai_logs, categories, impact, proposals, whatsapp

settings = get_settings()

# --- Logging setup ---
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# --- FastAPI app ---
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "AI-powered modules for sustainable commerce: "
        "auto-categorization, B2B proposal generation, "
        "impact reporting, and WhatsApp support."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# --- CORS middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Register routers ---
app.include_router(categories.router)
app.include_router(proposals.router)
app.include_router(impact.router)
app.include_router(whatsapp.router)
app.include_router(ai_logs.router)


# --- Startup event ---
@app.on_event("startup")
def on_startup():
    """Initialize database tables on startup."""
    logger.info("Starting %s v%s [%s]", settings.app_name, settings.app_version, settings.environment)
    init_db()
    logger.info("Database initialized")


# --- Health check ---
@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }


@app.get("/", tags=["System"])
def root():
    """Root endpoint with API overview."""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "modules": {
            "module_1": {
                "name": "AI Auto-Category & Tag Generator",
                "status": "fully_implemented",
                "endpoints": [
                    "POST /api/v1/products/categorize",
                    "GET /api/v1/products/{id}",
                    "GET /api/v1/categories",
                ],
            },
            "module_2": {
                "name": "AI B2B Proposal Generator",
                "status": "fully_implemented",
                "endpoints": [
                    "POST /api/v1/proposals/generate",
                    "GET /api/v1/proposals/{id}",
                    "GET /api/v1/proposals",
                ],
            },
            "module_3": {
                "name": "AI Impact Reporting Generator",
                "status": "architecture_outlined",
                "endpoints": ["POST /api/v1/orders/{order_id}/impact-report"],
            },
            "module_4": {
                "name": "AI WhatsApp Support Bot",
                "status": "architecture_outlined",
                "endpoints": ["POST /api/v1/whatsapp/webhook"],
            },
        },
    }
