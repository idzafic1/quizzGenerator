"""
Textbook upload and processing API endpoints - Multi-source version.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
import os
import re
import json
import aiofiles
from pathlib import Path
from datetime import datetime
from typing import Optional

from services.pdf_extractor import PDFExtractor
from services.chunker import TextChunker
from services.embeddings import EmbeddingService
from services.vector_store import VectorStore


router = APIRouter(prefix="/api/textbook", tags=["textbook"])

# Initialize services
pdf_extractor = PDFExtractor()
chunker = TextChunker()
embedding_service = EmbeddingService()

# Storage directories
TEXTBOOKS_DIR = Path("storage/textbooks")
TEXTBOOKS_DIR.mkdir(parents=True, exist_ok=True)

# Legacy vector store for backward compatibility
legacy_vector_store = VectorStore()


def _sanitize_id(name: str) -> str:
    """Convert name to safe directory name."""
    safe = re.sub(r'[^\w\s-]', '', name.lower())
    safe = re.sub(r'[\s-]+', '_', safe)
    return safe[:50]


def _get_textbook_list():
    """Get list of all textbooks."""
    textbooks = []
    if not TEXTBOOKS_DIR.exists():
        return textbooks
    
    for tb_dir in TEXTBOOKS_DIR.iterdir():
        if tb_dir.is_dir():
            metadata_file = tb_dir / "metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                    metadata['id'] = tb_dir.name
                    textbooks.append(metadata)
    
    return sorted(textbooks, key=lambda x: x.get('upload_date', ''), reverse=True)


def _get_textbook_vector_store(textbook_id: str) -> VectorStore:
    """Get or create vector store for a specific textbook."""
    tb_dir = TEXTBOOKS_DIR / textbook_id / "faiss_index"
    return VectorStore(index_path=str(tb_dir))


@router.post("/upload")
async def upload_textbook(
    file: UploadFile = File(...),
    name: Optional[str] = Form(None)
):
    """
    Upload and process textbook file (PDF or TXT).
    
    Args:
        file: The textbook file (PDF or TXT)
        name: Optional display name for the textbook
    
    This endpoint:
    1. Saves the uploaded file with unique ID
    2. Extracts text (if PDF)
    3. Chunks the text
    4. Generates embeddings
    5. Stores in textbook-specific FAISS vector store
    
    Returns processing statistics.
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
        
        # Generate textbook ID and name
        display_name = name or Path(file.filename).stem
        textbook_id = _sanitize_id(display_name)
        
        # Ensure unique ID
        base_id = textbook_id
        counter = 1
        while (TEXTBOOKS_DIR / textbook_id).exists():
            textbook_id = f"{base_id}_{counter}"
            counter += 1
        
        # Create textbook directory
        tb_dir = TEXTBOOKS_DIR / textbook_id
        tb_dir.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded file
        file_path = tb_dir / f"original{file_ext}"
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Extract text
        if file_ext == '.pdf':
            text = pdf_extractor.extract_text(str(file_path))
        else:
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
            raise HTTPException(status_code=400, detail="File appears to be empty")
        
        # Chunk text
        chunks = chunker.chunk_text(text)
        
        if not chunks:
            raise HTTPException(status_code=400, detail="Failed to create chunks from text")
        
        # Generate embeddings
        chunk_texts = [chunk['text'] for chunk in chunks]
        embeddings = embedding_service.generate_embeddings_batch(chunk_texts)
        
        # Create textbook-specific FAISS index
        tb_vector_store = _get_textbook_vector_store(textbook_id)
        tb_vector_store.create_index(embeddings, chunks)
        
        # Also update legacy index for backward compatibility
        legacy_vector_store.create_index(embeddings, chunks)
        
        # Save chunks to JSON for reference
        chunks_file = tb_dir / "chunks.json"
        with open(chunks_file, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        
        # Save metadata
        metadata = {
            "name": display_name,
            "original_filename": file.filename,
            "upload_date": datetime.now().isoformat(),
            "total_chunks": len(chunks),
            "total_tokens": sum(c['token_count'] for c in chunks),
            "text_length": len(text)
        }
        metadata_file = tb_dir / "metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        return JSONResponse({
            "status": "success",
            "message": "Textbook processed successfully",
            "textbook_id": textbook_id,
            "name": display_name,
            "stats": {
                "total_chunks": len(chunks),
                "total_tokens": sum(c['token_count'] for c in chunks),
                "avg_chunk_size": sum(c['token_count'] for c in chunks) / len(chunks),
                "file_name": file.filename
            }
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.get("/list")
async def list_textbooks():
    """List all uploaded textbooks."""
    textbooks = _get_textbook_list()
    return JSONResponse({
        "status": "success",
        "count": len(textbooks),
        "textbooks": textbooks
    })


@router.get("/status")
async def get_textbook_status(textbook_id: Optional[str] = None):
    """
    Get textbook processing status.
    
    Args:
        textbook_id: Optional textbook ID. If not provided, returns legacy status.
    """
    if textbook_id:
        tb_dir = TEXTBOOKS_DIR / textbook_id
        if not tb_dir.exists():
            raise HTTPException(status_code=404, detail="Textbook not found")
        
        tb_vector_store = _get_textbook_vector_store(textbook_id)
        stats = tb_vector_store.get_stats()
        
        # Add metadata
        metadata_file = tb_dir / "metadata.json"
        if metadata_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
                stats.update(metadata)
        
        return JSONResponse({
            "status": "loaded" if stats.get('total_chunks', 0) > 0 else "empty",
            "textbook_id": textbook_id,
            "stats": stats
        })
    else:
        # Legacy behavior
        stats = legacy_vector_store.get_stats()
        return JSONResponse({
            "status": "loaded" if stats['total_chunks'] > 0 else "empty",
            "stats": stats
        })


@router.delete("/{textbook_id}")
async def delete_textbook(textbook_id: str):
    """Delete a textbook."""
    import shutil
    
    tb_dir = TEXTBOOKS_DIR / textbook_id
    if not tb_dir.exists():
        raise HTTPException(status_code=404, detail="Textbook not found")
    
    shutil.rmtree(tb_dir)
    return JSONResponse({
        "status": "success",
        "message": f"Textbook '{textbook_id}' deleted"
    })


@router.delete("/clear")
async def clear_textbook():
    """Clear the legacy textbook and vector index."""
    try:
        legacy_vector_store.clear()
        
        return JSONResponse({
            "status": "success",
            "message": "Legacy textbook cleared successfully"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear textbook: {str(e)}")
