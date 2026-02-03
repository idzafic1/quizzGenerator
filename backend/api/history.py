"""
History API - Store and retrieve generated quizzes.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List

router = APIRouter(prefix="/api/history", tags=["history"])

HISTORY_DIR = Path("storage/history")
HISTORY_DIR.mkdir(parents=True, exist_ok=True)
HISTORY_FILE = HISTORY_DIR / "quizzes.json"


def _load_history() -> List[dict]:
    """Load quiz history from file."""
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    except:
        return []


def _save_history(history: List[dict]):
    """Save quiz history to file."""
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)


@router.get("/quizzes")
async def get_quiz_history():
    """Get all previously generated quizzes."""
    history = _load_history()
    return JSONResponse({
        "status": "success",
        "count": len(history),
        "quizzes": history
    })


@router.post("/quizzes")
async def save_quiz(quiz_data: dict):
    """Save a generated quiz to history."""
    history = _load_history()
    
    # Add metadata
    quiz_entry = {
        "id": len(history) + 1,
        "created_at": datetime.now().isoformat(),
        "num_questions": len(quiz_data.get("questions", [])),
        "config": quiz_data.get("config", {}),
        "questions": quiz_data.get("questions", [])
    }
    
    history.append(quiz_entry)
    _save_history(history)
    
    return JSONResponse({
        "status": "success",
        "message": "Quiz saved to history",
        "quiz_id": quiz_entry["id"]
    })


@router.get("/quizzes/{quiz_id}")
async def get_quiz(quiz_id: int):
    """Get a specific quiz by ID."""
    history = _load_history()
    
    for quiz in history:
        if quiz.get("id") == quiz_id:
            return JSONResponse({
                "status": "success",
                "quiz": quiz
            })
    
    raise HTTPException(status_code=404, detail="Quiz not found")


@router.delete("/quizzes/{quiz_id}")
async def delete_quiz(quiz_id: int):
    """Delete a quiz from history."""
    history = _load_history()
    history = [q for q in history if q.get("id") != quiz_id]
    _save_history(history)
    
    return JSONResponse({
        "status": "success",
        "message": f"Quiz {quiz_id} deleted"
    })


@router.delete("/quizzes")
async def clear_history():
    """Clear all quiz history."""
    _save_history([])
    return JSONResponse({
        "status": "success",
        "message": "History cleared"
    })


@router.get("/status")
async def get_system_status():
    """Get full system status including textbook, exam, and history."""
    from services.vector_store import VectorStore
    from services.exam_analyzer import ExamAnalyzer
    
    vector_store = VectorStore()
    textbook_stats = vector_store.get_stats()
    
    exam_style = ExamAnalyzer.load_style_profile()
    
    history = _load_history()
    
    return JSONResponse({
        "textbook": {
            "loaded": textbook_stats.get("total_chunks", 0) > 0,
            "chunks": textbook_stats.get("total_chunks", 0),
            "dimension": textbook_stats.get("dimension", 0)
        },
        "exam": {
            "loaded": exam_style is not None,
            "style": exam_style
        },
        "history": {
            "count": len(history),
            "last_quiz": history[-1].get("created_at") if history else None
        }
    })
