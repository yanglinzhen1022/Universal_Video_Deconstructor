from fastapi import APIRouter, HTTPException, File, UploadFile, Depends, Request
from fastapi.responses import StreamingResponse
import httpx
from urllib.parse import urlparse
import socket
import ipaddress
from sqlalchemy.orm import Session
from pathlib import Path
import shutil
import uuid
import json
from server.app.services.analyzer_service import AnalyzerService
from server.app.services.parser_service import ParserService
from server.app.core.config import settings
from server.app.db.base import get_db
from server.app.db.models import Video, AnalysisResult

router = APIRouter()
analyzer_service = AnalyzerService()
parser_service = ParserService()

@router.post("/analyze")
async def analyze_video_endpoint(video_path: str, db: Session = Depends(get_db)):
    try:
        resolved_url = await parser_service.resolve_video_url(video_path)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    
    is_url = resolved_url.startswith(("http://", "https://"))
    path = Path(resolved_url)
    if not is_url and not path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")
    
    # 仅对网络视频链接进行缓存
    if is_url:
        # 1. 查找是否存在已解析的视频
        video = db.query(Video).filter(Video.url == resolved_url).first()
        if video:
            # 2. 查找是否有分析结果
            analysis_record = db.query(AnalysisResult).filter(AnalysisResult.video_id == video.id).first()
            if analysis_record:
                try:
                    return json.loads(analysis_record.content)
                except Exception:
                    pass
        
        # 3. 未命中缓存，开始分析并持久化
        try:
            # 创建 Video 记录
            if not video:
                platform = "douyin" if "douyin" in resolved_url else "toutiao" if "toutiao" in resolved_url else "other"
                video = Video(url=resolved_url, platform=platform)
                db.add(video)
                db.commit()
                db.refresh(video)
                
            result = await analyzer_service.analyze_video(resolved_url, video_id=video.id, db=db)
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        # 本地视频不缓存
        try:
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

@router.get("/proxy")
async def proxy_video(url: str, request: Request):
    try:
        parsed_url = urlparse(url)
        if parsed_url.scheme not in ("http", "https"):
            raise HTTPException(status_code=400, detail="Unsafe or invalid URL")
        
        host = parsed_url.hostname
        if not host:
            raise HTTPException(status_code=400, detail="Unsafe or invalid URL")
        
        try:
            ip_str = socket.gethostbyname(host)
            ip = ipaddress.ip_address(ip_str)
        except Exception:
            raise HTTPException(status_code=400, detail="Unsafe or invalid URL")
            
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast:
            raise HTTPException(status_code=400, detail="Unsafe or invalid URL")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Unsafe or invalid URL")

    http_client = request.app.state.http_client
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
    }
    
    # 转发客户端的 Range 头，这对视频拖动播放非常重要
    range_header = request.headers.get("range")
    if range_header:
        headers["Range"] = range_header

    response = None
    try:
        req = http_client.build_request("GET", url, headers=headers)
        response = await http_client.send(req, stream=True)
        
        status_code = response.status_code
        content_length = response.headers.get("content-length")
        content_range = response.headers.get("content-range")
        content_type = response.headers.get("content-type", "video/mp4")
        
        resp_headers = {
            "Accept-Ranges": "bytes",
            "Access-Control-Allow-Origin": "*",
        }
        if content_length:
            resp_headers["Content-Length"] = content_length
        if content_range:
            resp_headers["Content-Range"] = content_range
            
        async def stream_generator():
            try:
                async for chunk in response.aiter_bytes(chunk_size=1024 * 64):
                    yield chunk
            finally:
                await response.aclose()
                
        return StreamingResponse(
            stream_generator(),
            status_code=status_code,
            media_type=content_type,
            headers=resp_headers
        )
    except Exception as e:
        if response is not None:
            await response.aclose()
        raise HTTPException(status_code=500, detail=f"Proxy error: {str(e)}")

