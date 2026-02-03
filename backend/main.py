"""
Quiz Generator API - Main application.
"""
# CRITICAL: Load .env BEFORE any other imports
from dotenv import load_dotenv
load_dotenv()  # This must run before importing services that use env vars

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path

from api.textbook import router as textbook_router
from api.exam import router as exam_router
from api.quiz import router as quiz_router
from api.history import router as history_router
from api.sources import router as sources_router
from api.settings import router as settings_router


# Create FastAPI app
app = FastAPI(
    title="Quiz Generator API",
    description="RAG-based quiz generation from textbook materials",
    version="1.0.0"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(textbook_router)
app.include_router(exam_router)
app.include_router(quiz_router)
app.include_router(history_router)
app.include_router(sources_router)
app.include_router(settings_router)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    # Create storage directories
    Path("storage/uploads").mkdir(parents=True, exist_ok=True)
    Path("storage/faiss_index").mkdir(parents=True, exist_ok=True)
    
    print("✅ Quiz Generator API started successfully")
    print(f"📚 Storage directory: {Path('storage').absolute()}")
    print(f"🔑 Gemini API key: {'Set' if os.getenv('AI_API_KEY') else 'NOT SET'}")
    print(f"🔑 Fallback API key: {'Set' if os.getenv('AI_API_KEY_FALLBACK') else 'NOT SET'}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("👋 Quiz Generator API shutting down")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Quiz Generator API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "textbook_upload": "/api/textbook/upload",
            "textbook_status": "/api/textbook/status",
            "exam_upload": "/api/exam/upload",
            "exam_style": "/api/exam/style",
            "quiz_generate": "/api/quiz/generate",
            "quiz_regenerate": "/api/quiz/regenerate-question",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "gemini_primary_configured": bool(os.getenv('AI_API_KEY')),
        "gemini_fallback_configured": bool(os.getenv('AI_API_KEY_FALLBACK'))
    }


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
