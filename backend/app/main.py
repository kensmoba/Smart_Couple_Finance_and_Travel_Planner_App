"""
FastAPI entry point for Smart Couple Finance & Travel Planner App.

Configures CORS, mounts static assets and Jinja2 frontend templates,
initializes the SQLite database on startup, and registers modular API routers.
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.app.database import init_db
from backend.app.routes import finance, ocr, travel

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"
TEMPLATES_DIR = FRONTEND_DIR / "templates"
STATIC_DIR = FRONTEND_DIR / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database tables on application startup."""
    init_db()
    yield


app = FastAPI(
    title=os.getenv("APP_NAME", "Smart Couple Finance & Travel Planner"),
    version="0.1.0",
    description="API & Web App kolaboratif untuk manajemen keuangan pasangan, split bill, OCR struk, dan travel planner.",
    lifespan=lifespan,
)

# CORS setup (ready for future Next.js frontend upgrade)
raw_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:8000,http://127.0.0.1:8000,http://localhost:3000",
)
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(finance.router)
app.include_router(travel.router)
app.include_router(ocr.router)

# Mount frontend static files & Jinja2 templates
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/health", tags=["Health"])
def health_check():
    """Simple healthcheck endpoint."""
    return {"status": "ok", "service": "couple-finance-planner"}


@app.get("/", response_class=HTMLResponse, tags=["Frontend"])
def page_dashboard(request: Request):
    """Render the main couple finance & savings dashboard."""
    return templates.TemplateResponse(request, "dashboard.html", {"active_page": "dashboard"})


@app.get("/transactions", response_class=HTMLResponse, tags=["Frontend"])
def page_transactions(request: Request):
    """Render the transactions, split bill, and OCR receipt scanner page."""
    return templates.TemplateResponse(request, "transactions.html", {"active_page": "transactions"})


@app.get("/travel", response_class=HTMLResponse, tags=["Frontend"])
def page_travel(request: Request):
    """Render the travel & itinerary planner page."""
    return templates.TemplateResponse(request, "travel.html", {"active_page": "travel"})
