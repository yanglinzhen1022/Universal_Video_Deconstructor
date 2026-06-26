# CatAI Studio Phase 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the "Trending Radar" by building a crawler to fetch hot cat videos from Douyin/Toutiao and storing them in a local SQLite database.

**Architecture:** Add a Database layer using SQLAlchemy. Create a Crawler service using DrissionPage for resilient web scraping. Expose data via new FastAPI endpoints.

**Tech Stack:** Python 3.10+, SQLAlchemy, SQLite, DrissionPage, FastAPI.

---

## File Structure

- `server/app/db/base.py`: SQLAlchemy engine and session setup.
- `server/app/db/models.py`: Database models (Video, Analysis).
- `server/app/services/crawler_service.py`: Scraper logic for Douyin/Toutiao.
- `server/app/api/trends.py`: API endpoints for listing and fetching videos.
- `tests/backend/test_crawler.py`: Unit tests for scraper.
- `tests/backend/test_db.py`: Database CRUD tests.

---

## Tasks

### Task 1: Database Setup and Models

**Files:**
- Create: `server/app/db/base.py`
- Create: `server/app/db/models.py`
- Test: `tests/backend/test_db.py`

- [ ] **Step 1: Create base.py**
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from server.app.core.config import settings

SQLALCHEMY_DATABASE_URL = "sqlite:///./cataistudio.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 2: Create models.py**
```python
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
```

- [ ] **Step 3: Initialize DB in lifespan**
Modify `server/main.py` to call `Base.metadata.create_all(bind=engine)`.

- [ ] **Step 4: Commit**
```bash
git add server/app/db/ tests/backend/test_db.py
git commit -m "feat: add database layer and models"
```

### Task 2: Custom Crawler Service (DrissionPage)

**Files:**
- Create: `server/app/services/crawler_service.py`
- Test: `tests/backend/test_crawler.py`

- [ ] **Step 1: Implement CrawlerService**
```python
from drissionpage import SessionPage
import logging

logger = logging.getLogger(__name__)

class CrawlerService:
    def fetch_douyin_trends(self, keyword: str = "猫咪") -> list[dict]:
        # Implementation using DrissionPage SessionPage for light scraping
        page = SessionPage()
        url = f"https://www.douyin.com/search/{keyword}?type=video"
        # Logic to parse search results (title, video_id, url)
        # Note: In real implementation, this needs proper selectors
        return []

    def fetch_toutiao_trends(self, keyword: str = "猫咪") -> list[dict]:
        # Similar logic for Toutiao
        return []
```

- [ ] **Step 2: Commit**
```bash
git add server/app/services/crawler_service.py
git commit -m "feat: add light-weight crawler service"
```

### Task 3: Data Ingestion Logic

**Files:**
- Modify: `server/app/services/analyzer_service.py` (Add saving logic)
- Create: `server/app/services/ingestion_service.py`

- [ ] **Step 1: Create IngestionService**
```python
from sqlalchemy.orm import Session
from server.app.db.models import Video
from server.app.services.crawler_service import CrawlerService

class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.crawler = CrawlerService()

    def sync_trends(self):
        # 1. Fetch from crawler
        # 2. Upsert into database
        pass
```

- [ ] **Step 2: Commit**
```bash
git add server/app/services/ingestion_service.py
git commit -m "feat: add ingestion service to sync trends"
```

### Task 4: Trends API Endpoints

**Files:**
- Create: `server/app/api/trends.py`
- Modify: `server/main.py`

- [ ] **Step 1: Implement Trends API**
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from server.app.db.base import get_db
from server.app.db.models import Video

router = APIRouter()

@router.get("/videos")
def list_videos(db: Session = Depends(get_db)):
    return db.query(Video).order_by(Video.hot_score.desc()).all()

@router.post("/sync")
def trigger_sync(db: Session = Depends(get_db)):
    # Trigger ingestion
    return {"status": "sync_started"}
```

- [ ] **Step 2: Commit**
```bash
git add server/app/api/trends.py server/main.py
git commit -m "feat: add trends API endpoints"
```
