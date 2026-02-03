"""
Exam analysis API endpoints - Multi-source version.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
import aiofiles
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional

from services.pdf_extractor import PDFExtractor
from services.exam_analyzer import ExamAnalyzer


router = APIRouter(prefix="/api/exam", tags=["exam"])

# Initialize services
pdf_extractor = PDFExtractor()
exam_analyzer = ExamAnalyzer()

# Storage directories
EXAMS_DIR = Path("storage/exams")
EXAMS_DIR.mkdir(parents=True, exist_ok=True)

# Legacy storage for backward compatibility
LEGACY_STYLE_FILE = Path("storage/exam_style.json")


def _sanitize_id(name: str) -> str:
    """Convert name to safe directory name."""
    # Remove special chars, replace spaces with underscores
    safe = re.sub(r'[^\w\s-]', '', name.lower())
    safe = re.sub(r'[\s-]+', '_', safe)
    return safe[:50]  # Limit length


def _get_exam_list():
    """Get list of all exams."""
    exams = []
    if not EXAMS_DIR.exists():
        return exams
    
    for exam_dir in EXAMS_DIR.iterdir():
        if exam_dir.is_dir():
            metadata_file = exam_dir / "metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                    metadata['id'] = exam_dir.name
                    exams.append(metadata)
    
    return sorted(exams, key=lambda x: x.get('upload_date', ''), reverse=True)


@router.post("/upload")
async def upload_exam(
    file: UploadFile = File(...),
    name: Optional[str] = Form(None)
):
    """
    Upload and analyze exam file (PDF or TXT).
    
    Args:
        file: The exam file (PDF or TXT)
        name: Optional display name for the exam
    
    This endpoint:
    1. Saves the uploaded exam with unique ID
    2. Extracts text
    3. Analyzes exam style using LLM
    4. Saves style profile to exam's directory
    
    Returns exam style analysis.
    """
    try:
        # Validate file type
        allowed_extensions = {'.pdf', '.txt'}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Generate exam ID and name
        display_name = name or Path(file.filename).stem
        exam_id = _sanitize_id(display_name)
        
        # Ensure unique ID
        base_id = exam_id
        counter = 1
        while (EXAMS_DIR / exam_id).exists():
            exam_id = f"{base_id}_{counter}"
            counter += 1
        
        # Create exam directory
        exam_dir = EXAMS_DIR / exam_id
        exam_dir.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded file
        file_path = exam_dir / f"original{file_ext}"
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Extract text
        if file_ext == '.pdf':
            text = pdf_extractor.extract_text(str(file_path))
        else:
            # Try multiple encodings
            text = None
            encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'iso-8859-1']
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        text = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                raise HTTPException(
                    status_code=400, 
                    detail="Could not decode text file."
                )
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="Exam file appears to be empty")
        
        # Analyze exam style
        style_profile = exam_analyzer.analyze_exam(text)
        
        # Save style profile to exam directory
        style_file = exam_dir / "style_profile.json"
        with open(style_file, 'w', encoding='utf-8') as f:
            json.dump(style_profile, f, indent=2, ensure_ascii=False)
        
        # Save metadata
        metadata = {
            "name": display_name,
            "original_filename": file.filename,
            "upload_date": datetime.now().isoformat(),
            "question_types": style_profile.get('question_types', []),
            "difficulty_distribution": style_profile.get('difficulty_distribution', {}),
            "text_length": len(text)
        }
        metadata_file = exam_dir / "metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        # Also save to legacy location for backward compatibility
        exam_analyzer.save_style_profile(style_profile)
        
        return JSONResponse({
            "status": "success",
            "message": "Exam analyzed successfully",
            "exam_id": exam_id,
            "name": display_name,
            "style_profile": style_profile
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Exam analysis failed: {str(e)}")


@router.get("/list")
async def list_exams():
    """List all uploaded exams."""
    exams = _get_exam_list()
    return JSONResponse({
        "status": "success",
        "count": len(exams),
        "exams": exams
    })


@router.get("/style")
async def get_exam_style(exam_id: Optional[str] = None):
    """
    Get exam style profile.
    
    Args:
        exam_id: Optional exam ID. If not provided, returns legacy style.
    """
    if exam_id:
        exam_dir = EXAMS_DIR / exam_id
        style_file = exam_dir / "style_profile.json"
        
        if not style_file.exists():
            raise HTTPException(status_code=404, detail="Exam not found")
        
        with open(style_file, 'r', encoding='utf-8') as f:
            style_profile = json.load(f)
        
        return JSONResponse({
            "status": "loaded",
            "exam_id": exam_id,
            "style_profile": style_profile
        })
    else:
        # Legacy behavior
        style_profile = exam_analyzer.load_style_profile()
        
        if style_profile:
            return JSONResponse({
                "status": "loaded",
                "style_profile": style_profile
            })
        else:
            return JSONResponse({
                "status": "not_found",
                "style_profile": None
            })


@router.delete("/{exam_id}")
async def delete_exam(exam_id: str):
    """Delete an exam."""
    import shutil
    
    exam_dir = EXAMS_DIR / exam_id
    if not exam_dir.exists():
        raise HTTPException(status_code=404, detail="Exam not found")
    
    shutil.rmtree(exam_dir)
    return JSONResponse({
        "status": "success",
        "message": f"Exam '{exam_id}' deleted"
    })
