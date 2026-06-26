from fastapi import APIRouter, HTTPException, File, UploadFile
from pathlib import Path
import shutil
import uuid
from server.app.services.analyzer_service import AnalyzerService
from server.app.services.parser_service import ParserService
from server.app.core.config import settings

router = APIRouter()
analyzer_service = AnalyzerService()
parser_service = ParserService()

@router.post("/analyze")
async def analyze_video_endpoint(video_path: str):
    try:
        resolved_url = await parser_service.resolve_video_url(video_path)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    
    is_url = resolved_url.startswith(("http://", "https://"))
    path = Path(resolved_url)
    if not is_url and not path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")
    
    try:
        # Pass the string to support both local paths and URLs
        result = await analyzer_service.analyze_video(resolved_url)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_and_analyze(file: UploadFile = File(...)):
    # 1. Save uploaded file to settings.UPLOAD_DIR
    file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'mp4'
    safe_filename = f"upload_{uuid.uuid4().hex}.{file_ext}"
    file_path = settings.UPLOAD_DIR / safe_filename
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Analyze using the local path
        result = await analyzer_service.analyze_video(str(file_path))
        
        # 3. Clean up (optional, but good practice for large videos)
        file_path.unlink(missing_ok=True) # Changed from commented out to active cleanup
        
        return result
    except Exception as e:
        if file_path.exists():
            file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=str(e))
