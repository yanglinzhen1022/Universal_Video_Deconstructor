from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from .base import Base

class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String) # douyin, toutiao
    external_id = Column(String, unique=True, index=True)
    title = Column(String)
    url = Column(String)
    cover_url = Column(String)
    hot_score = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    content = Column(Text) # JSON string of MiniMax result
    created_at = Column(DateTime(timezone=True), server_default=func.now())
