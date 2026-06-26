from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict

from server.app.db.base import get_db
from server.app.db.models import Video
from server.app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/trends", tags=["trends"])

class VideoSchema(BaseModel):
    id: int
    platform: str
    external_id: str
    title: str
    url: str
    cover_url: Optional[str] = None
    hot_score: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

@router.get("/videos", response_model=List[VideoSchema])
def get_trending_videos(db: Session = Depends(get_db)):
    """
    List videos from the database sorted by hot_score and created_at.
    """
    videos = db.query(Video).order_by(Video.hot_score.desc(), Video.created_at.desc()).all()
    return videos

@router.post("/sync")
def sync_trends(db: Session = Depends(get_db)):
    """
    Trigger the trend synchronization process.
    """
    try:
        service = IngestionService(db)
        service.sync_trends()
        return {"status": "success", "message": "Trends synced successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
