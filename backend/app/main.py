"""
Shiksha Nigrani (शिक्षा निगरानी)
Master FastAPI Application
Tagline: "Every Issue. Every Authority. Every Action. Accountable."
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.config import settings
from app.core.database import engine, Base, get_db
import app.models  # Registers all 10 domain models with Base.metadata
from app.api.v1.router import api_v1_router

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database schema exists
    Base.metadata.create_all(bind=engine)
    # Ensure storage directories exist
    os.makedirs(settings.PRIVATE_STORAGE_DIR, exist_ok=True)
    os.makedirs(settings.PUBLIC_STORAGE_DIR, exist_ok=True)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="End-to-End Civic Accountability & Public Intelligence Platform for Government Schools in Bihar, India.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount public derivatives directory (redacted photos, PDFs)
os.makedirs(settings.PUBLIC_STORAGE_DIR, exist_ok=True)
app.mount("/static/public", StaticFiles(directory=settings.PUBLIC_STORAGE_DIR), name="public_static")

# Mount web client static directory
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="web_static")

# Mount API v1 Router
app.include_router(api_v1_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["System Health"])
def health_check(db: Session = Depends(get_db)):
    """
    Production health-check endpoint for load balancers and container orchestration.
    """
    try:
        db.execute(text("SELECT 1"))
        db_status = "HEALTHY"
    except Exception as e:
        db_status = f"UNHEALTHY: {str(e)}"

    return {
        "status": "ONLINE",
        "service": settings.PROJECT_NAME,
        "tagline": settings.PROJECT_TAGLINE,
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "database": db_status
    }


@app.get("/", tags=["Public Web Client"])
def serve_index():
    """Serves the complete interactive civic accountability web platform."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "initiative": "Shiksha Nigrani (शिक्षा निगरानी)",
        "tagline": "Every Issue. Every Authority. Every Action. Accountable.",
        "jurisdiction": "Bihar, India",
        "pilot_district": "Patna",
        "documentation": "/docs",
        "api_v1": "/api/v1"
    }
