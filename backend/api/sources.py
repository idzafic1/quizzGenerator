"""
Sources API - List and manage uploaded exams and textbooks.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import json
import os
import shutil
from pathlib import Path
from typing import List
from datetime import datetime

router = APIRouter(prefix="/api/sources", tags=["sources"])

EXAMS_DIR = Path("storage/exams")
TEXTBOOKS_DIR = Path("storage/textbooks")

# Ensure directories exist
EXAMS_DIR.mkdir(parents=True, exist_ok=True)
TEXTBOOKS_DIR.mkdir(parents=True, exist_ok=True)


def _get_exam_list() -> List[dict]:
    """Get list of all uploaded exams."""
    exams = []
    if not EXAMS_DIR.exists():
        return exams
    
    for exam_dir in EXAMS_DIR.iterdir():
        if exam_dir.is_dir():
            metadata_file = exam_dir / "metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                    metadata['id'] = exam_dir.name
                    exams.append(metadata)
    
    return sorted(exams, key=lambda x: x.get('upload_date', ''), reverse=True)


def _get_textbook_list() -> List[dict]:
    """Get list of all uploaded textbooks."""
    textbooks = []
    if not TEXTBOOKS_DIR.exists():
        return textbooks
    
    for tb_dir in TEXTBOOKS_DIR.iterdir():
        if tb_dir.is_dir():
            metadata_file = tb_dir / "metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                    metadata['id'] = tb_dir.name
                    textbooks.append(metadata)
    
    return sorted(textbooks, key=lambda x: x.get('upload_date', ''), reverse=True)


@router.get("/exams")
async def list_exams():
    """List all uploaded exams."""
    exams = _get_exam_list()
    return JSONResponse({
        "status": "success",
        "count": len(exams),
        "exams": exams
    })


@router.get("/textbooks")
async def list_textbooks():
    """List all uploaded textbooks."""
    textbooks = _get_textbook_list()
    return JSONResponse({
        "status": "success",
        "count": len(textbooks),
        "textbooks": textbooks
    })


@router.get("/exams/{exam_id}")
async def get_exam(exam_id: str):
    """Get details of a specific exam including style profile."""
    exam_dir = EXAMS_DIR / exam_id
    if not exam_dir.exists():
        raise HTTPException(status_code=404, detail="Exam not found")
    
    metadata_file = exam_dir / "metadata.json"
    style_file = exam_dir / "style_profile.json"
    
    result = {"id": exam_id}
    
    if metadata_file.exists():
        with open(metadata_file, 'r') as f:
            result.update(json.load(f))
    
    if style_file.exists():
        with open(style_file, 'r') as f:
            result['style_profile'] = json.load(f)
    
    return JSONResponse({"status": "success", "exam": result})


@router.get("/textbooks/{textbook_id}")
async def get_textbook(textbook_id: str):
    """Get details of a specific textbook."""
    tb_dir = TEXTBOOKS_DIR / textbook_id
    if not tb_dir.exists():
        raise HTTPException(status_code=404, detail="Textbook not found")
    
    metadata_file = tb_dir / "metadata.json"
    
    result = {"id": textbook_id}
    
    if metadata_file.exists():
        with open(metadata_file, 'r') as f:
            result.update(json.load(f))
    
    return JSONResponse({"status": "success", "textbook": result})


@router.delete("/exams/{exam_id}")
async def delete_exam(exam_id: str):
    """Delete an exam."""
    exam_dir = EXAMS_DIR / exam_id
    if not exam_dir.exists():
        raise HTTPException(status_code=404, detail="Exam not found")
    
    shutil.rmtree(exam_dir)
    return JSONResponse({"status": "success", "message": f"Exam '{exam_id}' deleted"})


@router.delete("/textbooks/{textbook_id}")
async def delete_textbook(textbook_id: str):
    """Delete a textbook."""
    tb_dir = TEXTBOOKS_DIR / textbook_id
    if not tb_dir.exists():
        raise HTTPException(status_code=404, detail="Textbook not found")
    
    shutil.rmtree(tb_dir)
    return JSONResponse({"status": "success", "message": f"Textbook '{textbook_id}' deleted"})


@router.get("/all")
async def get_all_sources():
    """Get all exams and textbooks."""
    exams = _get_exam_list()
    textbooks = _get_textbook_list()
    
    return JSONResponse({
        "status": "success",
        "exams": {
            "count": len(exams),
            "items": exams
        },
        "textbooks": {
            "count": len(textbooks),
            "items": textbooks
        }
    })
