"""
Settings API - API key management.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os
from pathlib import Path

router = APIRouter(prefix="/api/settings", tags=["settings"])


class ApiKeyRequest(BaseModel):
    api_key: str


@router.post("/api-key")
async def set_api_key(request: ApiKeyRequest):
    """
    Set a new Gemini API key.
    
    This updates the .env file and reloads the environment.
    """
    try:
        api_key = request.api_key.strip()
        
        # Validate format
        if not api_key.startswith('AIza'):
            raise HTTPException(
                status_code=400,
                detail="Invalid API key format. Gemini API keys start with 'AIza...'"
            )
        
        # Update .env file
        env_path = Path(".env")
        env_content = ""
        
        if env_path.exists():
            with open(env_path, 'r') as f:
                lines = f.readlines()
            
            # Replace or add API key
            found = False
            for i, line in enumerate(lines):
                if line.startswith('AI_API_KEY='):
                    lines[i] = f'AI_API_KEY={api_key}\n'
                    found = True
                    break
            
            if not found:
                lines.append(f'AI_API_KEY={api_key}\n')
            
            env_content = ''.join(lines)
        else:
            env_content = f'AI_API_KEY={api_key}\n'
        
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        # Update current environment
        os.environ['AI_API_KEY'] = api_key
        
        # Reinitialize Gemini
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        return JSONResponse({
            "status": "success",
            "message": "API key updated successfully"
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update API key: {str(e)}")


@router.get("/status")
async def get_settings_status():
    """Check if API key is configured."""
    api_key = os.getenv('AI_API_KEY', '')
    
    return JSONResponse({
        "api_key_configured": bool(api_key and api_key.startswith('AIza')),
        "api_key_preview": f"{api_key[:10]}..." if api_key else None
    })
