"""
Quiz generation API endpoints - Multi-source version.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import json
from pathlib import Path

from services.embeddings import EmbeddingService
from services.vector_store import VectorStore
from services.exam_analyzer import ExamAnalyzer
from services.quiz_generator import QuizGenerator


router = APIRouter(prefix="/api/quiz", tags=["quiz"])

# Directories
EXAMS_DIR = Path("storage/exams")
TEXTBOOKS_DIR = Path("storage/textbooks")

# Initialize services
embedding_service = EmbeddingService()
legacy_vector_store = VectorStore()
exam_analyzer = ExamAnalyzer()
quiz_generator = QuizGenerator()


class QuizRequest(BaseModel):
    """Quiz generation request model."""
    num_questions: int = Field(default=5, ge=1, le=50, description="Number of questions (1-50)")
    difficulty: Optional[str] = Field(default=None, description="Difficulty level: easy, medium, hard")
    question_type: Optional[str] = Field(default=None, description="Question type: multiple_choice, true_false, short_answer, essay")
    query: Optional[str] = Field(default=None, description="Optional topic/query to focus on")
    exam_id: Optional[str] = Field(default=None, description="Exam ID for question style (optional)")
    textbook_id: Optional[str] = Field(default=None, description="Textbook ID for answer source (optional)")


class RegenerateQuestionRequest(BaseModel):
    """Single question regeneration request."""
    difficulty: Optional[str] = Field(default=None, description="Difficulty level")
    question_type: Optional[str] = Field(default=None, description="Question type")
    query: Optional[str] = Field(default=None, description="Optional topic/query")
    exam_id: Optional[str] = Field(default=None, description="Exam ID for style")
    textbook_id: Optional[str] = Field(default=None, description="Textbook ID for content")


def _get_exam_style(exam_id: Optional[str]) -> Optional[dict]:
    """Load exam style profile by ID or use legacy."""
    if exam_id:
        style_file = EXAMS_DIR / exam_id / "style_profile.json"
        if style_file.exists():
            with open(style_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    else:
        return exam_analyzer.load_style_profile()


def _get_exam_name(exam_id: Optional[str]) -> str:
    """Get exam display name."""
    if exam_id:
        metadata_file = EXAMS_DIR / exam_id / "metadata.json"
        if metadata_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f).get('name', exam_id)
        return exam_id
    return "Default Style"


def _get_textbook_vector_store(textbook_id: Optional[str]) -> VectorStore:
    """Get vector store for specific textbook or legacy."""
    if textbook_id:
        tb_dir = TEXTBOOKS_DIR / textbook_id / "faiss_index"
        return VectorStore(index_path=str(tb_dir))
    return legacy_vector_store


def _get_textbook_name(textbook_id: Optional[str]) -> str:
    """Get textbook display name."""
    if textbook_id:
        metadata_file = TEXTBOOKS_DIR / textbook_id / "metadata.json"
        if metadata_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f).get('name', textbook_id)
        return textbook_id
    return "Default Textbook"


@router.post("/generate")
async def generate_quiz(request: QuizRequest):
    """
    Generate quiz using RAG with source selection.
    
    Args:
        request.exam_id: Optional exam ID for question style
        request.textbook_id: Optional textbook ID for answer content
    
    This endpoint:
    1. Loads exam style from selected exam (or legacy)
    2. Retrieves chunks from selected textbook (or legacy)
    3. Generates quiz questions styled like exam, answered from textbook
    4. Returns questions with source provenance
    """
    try:
        # Get vector store for selected textbook
        vector_store = _get_textbook_vector_store(request.textbook_id)
        
        # Check if textbook is loaded
        stats = vector_store.get_stats()
        if stats['total_chunks'] == 0:
            if request.textbook_id:
                raise HTTPException(
                    status_code=400,
                    detail=f"Textbook '{request.textbook_id}' not found or empty."
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail="No textbook loaded. Please upload textbook first."
                )
        
        # Generate query embedding and retrieve chunks
        top_k = int(os.getenv('TOP_K_CHUNKS', 5))
        
        if request.query:
            query_embedding = embedding_service.generate_embedding(request.query)
        else:
            generic_query = "general knowledge quiz questions exam assessment"
            query_embedding = embedding_service.generate_embedding(generic_query)
        
        retrieved_chunks = vector_store.search(query_embedding, top_k=top_k)
        
        if not retrieved_chunks:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve textbook content"
            )
        
        # Load exam style from selected exam
        exam_style = _get_exam_style(request.exam_id)
        
        # Generate quiz
        questions = quiz_generator.generate_quiz(
            retrieved_chunks=retrieved_chunks,
            exam_style=exam_style,
            num_questions=request.num_questions,
            difficulty=request.difficulty,
            question_type=request.question_type
        )
        
        # Add source info to each question
        textbook_name = _get_textbook_name(request.textbook_id)
        exam_name = _get_exam_name(request.exam_id)
        
        for q in questions:
            q['source_info'] = {
                'style_from': exam_name,
                'content_from': textbook_name
            }
        
        return JSONResponse({
            "status": "success",
            "questions": questions,
            "sources": {
                "exam": {
                    "id": request.exam_id,
                    "name": exam_name,
                    "style_applied": exam_style is not None
                },
                "textbook": {
                    "id": request.textbook_id,
                    "name": textbook_name,
                    "chunks_used": len(retrieved_chunks)
                }
            },
            "metadata": {
                "chunks_used": len(retrieved_chunks),
                "exam_style_applied": exam_style is not None,
                "query_used": request.query or "general"
            }
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")


@router.post("/regenerate-question")
async def regenerate_question(request: RegenerateQuestionRequest):
    """
    Regenerate a single question with source selection.
    """
    try:
        # Get vector store
        vector_store = _get_textbook_vector_store(request.textbook_id)
        
        stats = vector_store.get_stats()
        if stats['total_chunks'] == 0:
            raise HTTPException(
                status_code=400,
                detail="No textbook loaded."
            )
        
        # Retrieve chunks
        top_k = int(os.getenv('TOP_K_CHUNKS', 5))
        
        if request.query:
            query_embedding = embedding_service.generate_embedding(request.query)
        else:
            generic_query = "quiz question exam"
            query_embedding = embedding_service.generate_embedding(generic_query)
        
        retrieved_chunks = vector_store.search(query_embedding, top_k=top_k)
        
        # Load exam style
        exam_style = _get_exam_style(request.exam_id)
        
        # Generate single question
        question = quiz_generator.generate_single_question(
            retrieved_chunks=retrieved_chunks,
            exam_style=exam_style,
            difficulty=request.difficulty,
            question_type=request.question_type
        )
        
        if not question:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate question"
            )
        
        # Add source info
        question['source_info'] = {
            'style_from': _get_exam_name(request.exam_id),
            'content_from': _get_textbook_name(request.textbook_id)
        }
        
        return JSONResponse({
            "status": "success",
            "question": question
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Question regeneration failed: {str(e)}")
