"""
YES_CHEF FastAPI Application
Main API entry point with all routes.
"""

from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from typing import Optional
import uuid
from datetime import datetime
from pathlib import Path

from .routes import palate, recipe, fix_my_dish, menu, operations, beverage, chef_intelligence, investor_pitch, bar_chef, canon, document_ingestion, rag, education, line_cook
from .copilot_routes import router as copilot_router
from .middleware import auth_middleware, error_handler
from main import __version__

# Initialize FastAPI app
app = FastAPI(
    title="YES_CHEF API",
    description="Production-grade culinary intelligence system",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": str(exc),
            "request_id": request.headers.get("X-Request-ID", str(uuid.uuid4()))
        }
    )

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": __version__,
        "timestamp": datetime.utcnow().isoformat()
    }

# Root endpoint
@app.get("/")
async def root():
    """API root with system information."""
    return {
        "name": "YES_CHEF API",
        "version": __version__,
        "status": "operational",
        "documentation": "/docs",
        "endpoints": {
            "palate": "/palate/*",
            "recipe": "/recipe/*",
            "fix": "/fix/*",
            "menu": "/menu/*",
            "operations": "/operations/*",
            "beverage": "/beverage/*",
            "chef_intelligence": "/chef/*",
            "investor_pitch": "/pitch/*",
            "bar_chef": "/bar/*",
            "canon": "/canon/*",
            "document_ingestion": "/ingest/*",
            "rag": "/rag/*",
            "education": "/education/*",
            "line_cook": "/line-cook/*",
            "copilot": "/api/v1/copilot/*"
        }
    }

# Include routers
app.include_router(palate.router, prefix="/palate", tags=["Palate & Calibration"])
app.include_router(recipe.router, prefix="/recipe", tags=["Recipe Intelligence"])
app.include_router(fix_my_dish.router, prefix="/fix", tags=["Fix My Dish"])
app.include_router(menu.router, prefix="/menu", tags=["Menu Engineering"])
app.include_router(operations.router, prefix="/operations", tags=["Operations Validation"])
app.include_router(beverage.router, prefix="/beverage", tags=["Beverage Pairing"])
app.include_router(chef_intelligence.router, prefix="/chef", tags=["Chef Intelligence"])
app.include_router(investor_pitch.router, prefix="/pitch", tags=["Investor Pitch"])
app.include_router(bar_chef.router, prefix="/bar", tags=["Bar Chef & Cocktails"])
app.include_router(canon.router, prefix="/canon", tags=["Canon Enforcement"])
app.include_router(document_ingestion.router, prefix="/ingest", tags=["Document Ingestion"])
app.include_router(rag.router, prefix="/rag", tags=["RAG Engine"])
app.include_router(education.router, prefix="/education", tags=["Education Mode"])
app.include_router(line_cook.router, prefix="/line-cook", tags=["Line Cook Mode"])

# Serve Kitchen Copilot frontend
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")
    
    @app.get("/copilot-ui")
    async def copilot_ui():
        """Kitchen Copilot web interface"""
        index_path = frontend_path / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        raise HTTPException(status_code=404, detail="Frontend not found")

# Favicon
@app.get("/favicon.ico")
async def favicon():
    """Serve favicon"""
    # Try SVG first, then ICO
    if frontend_path.exists():
        svg_path = frontend_path / "favicon.svg"
        ico_path = frontend_path / "favicon.ico"
        if svg_path.exists():
            return FileResponse(str(svg_path), media_type="image/svg+xml")
        if ico_path.exists():
            return FileResponse(str(ico_path))
    # Return 204 No Content if no favicon exists
    return JSONResponse(content={}, status_code=204)

app.include_router(copilot_router)  # Kitchen Copilot with its own prefix
