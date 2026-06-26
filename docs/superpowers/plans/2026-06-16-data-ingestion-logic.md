# Data Ingestion Logic Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement data ingestion logic to sync trending cat videos from Douyin and Toutiao into the database and save video analysis results.

**Architecture:** 
1. Create `IngestionService` to handle fetching and upserting trends into the `videos` table.
2. Update `AnalyzerService` to save MiniMax analysis results into the `analysis_results` table.
3. Use SQLAlchemy for database interactions.

**Tech Stack:** Python, FastAPI, SQLAlchemy, SQLite, DrissionPage.

---

### Task 1: Create Ingestion Service

**Files:**
- Create: `server/app/services/ingestion_service.py`
- Test: `tests/backend/test_ingestion.py`

- [ ] **Step 1: Write the failing test for IngestionService**

```python
import pytest
from unittest.mock import MagicMock, patch
from server.app.services.ingestion_service import IngestionService
from server.app.db.models import Video

def test_sync_trends_logic():
    # Mock database session and CrawlerService
    db = MagicMock()
    crawler = MagicMock()
    
    # Mock crawler data
    crawler.fetch_douyin_trends.return_value = [
        {"platform": "douyin", "external_id": "v123", "title": "Cat 1", "url": "url1", "cover_url": "cover1", "hot_score": 100}
    ]
    crawler.fetch_toutiao_trends.return_value = []
    
    # Mock DB query to return None (video doesn't exist)
    db.query.return_value.filter.return_value.first.return_value = None
    
    service = IngestionService(db)
    service.crawler_service = crawler
    
    service.sync_trends(keyword="猫咪")
    
    # Verify add was called for new video
    assert db.add.called
    args, _ = db.add.call_args
    assert isinstance(args[0], Video)
    assert args[0].external_id == "v123"
    assert db.commit.called
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/backend/test_ingestion.py`
Expected: FAIL (ModuleNotFoundError or AttributeError)

- [ ] **Step 3: Implement IngestionService**

```python
import logging
from typing import List, Dict
from sqlalchemy.orm import Session
from server.app.db.models import Video
from server.app.services.crawler_service import CrawlerService

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.crawler_service = CrawlerService()

    def sync_trends(self, keyword: str = "猫咪"):
        """
        Fetch trends from platforms and upsert into the database.
        """
        douyin_trends = self.crawler_service.fetch_douyin_trends(keyword)
        toutiao_trends = self.crawler_service.fetch_toutiao_trends(keyword)
        
        all_trends = douyin_trends + toutiao_trends
        
        for item in all_trends:
            self._upsert_video(item)
        
        self.db.commit()
        logger.info(f"Synced {len(all_trends)} trends for keyword: {keyword}")

    def _upsert_video(self, item: Dict):
        # Check if video exists
        video = self.db.query(Video).filter(Video.external_id == item["external_id"]).first()
        
        if video:
            # Update existing video
            video.hot_score = item.get("hot_score", 0)
            video.title = item.get("title", video.title)
            video.cover_url = item.get("cover_url", video.cover_url)
        else:
            # Create new video
            new_video = Video(
                platform=item["platform"],
                external_id=item["external_id"],
                title=item["title"],
                url=item["url"],
                cover_url=item.get("cover_url"),
                hot_score=item.get("hot_score", 0)
            )
            self.db.add(new_video)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/backend/test_ingestion.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/app/services/ingestion_service.py tests/backend/test_ingestion.py
git commit -m "feat: implement IngestionService for syncing trends"
```

---

### Task 2: Update Analyzer Service to Save Results

**Files:**
- Modify: `server/app/services/analyzer_service.py`
- Test: `tests/backend/test_analyzer_save.py`

- [ ] **Step 1: Write the failing test for saving analysis results**

```python
import pytest
from unittest.mock import MagicMock, AsyncMock
from pathlib import Path
from server.app.services.analyzer_service import AnalyzerService
from server.app.db.models import AnalysisResult

@pytest.mark.asyncio
async def test_analyze_video_saves_to_db():
    db = MagicMock()
    service = AnalyzerService()
    
    # Mock dependencies
    service.video_service.extract_key_frames = MagicMock(return_value=["frame1.jpg"])
    service.minimax_service.analyze_frames = AsyncMock(return_value={"result": "cat is cute"})
    
    video_path = Path("test_video.mp4")
    video_id = 1
    
    result = await service.analyze_video(video_path, video_id=video_id, db=db)
    
    assert result == {"result": "cat is cute"}
    assert db.add.called
    args, _ = db.add.call_args
    assert isinstance(args[0], AnalysisResult)
    assert args[0].video_id == video_id
    assert db.commit.called
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/backend/test_analyzer_save.py`
Expected: FAIL (TypeError or assertion error)

- [ ] **Step 3: Update AnalyzerService**

```python
import json
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session
from server.app.services.video_service import VideoService
from server.app.services.minimax_service import MiniMaxService
from server.app.db.models import AnalysisResult
from server.app.core.config import settings

class AnalyzerService:
    def __init__(self):
        self.video_service = VideoService()
        self.minimax_service = MiniMaxService()

    async def analyze_video(self, video_path: Path, video_id: Optional[int] = None, db: Optional[Session] = None) -> dict:
        # 1. Extract frames
        output_dir = settings.FRAME_DIR / video_path.stem
        frames = self.video_service.extract_key_frames(video_path, output_dir, count=5)
        
        if not frames:
            return {"error": "No frames extracted"}

        # 2. Analyze with MiniMax
        prompt = """
        请分析这一组猫咪视频的关键帧截图，并提供以下信息：
        1. 核心卖点：为什么这个视频会吸引人？
        2. 视觉特征：猫的品种、动作、环境风格。
        3. 创作建议：基于此风格，给出一个全新的 AI 视频创作建议（包含提示词）。
        请用 JSON 格式返回。
        """
        
        analysis = await self.minimax_service.analyze_frames(frames, prompt)
        
        # 3. Save result if video_id and db are provided
        if video_id and db and "error" not in analysis:
            result = AnalysisResult(
                video_id=video_id,
                content=json.dumps(analysis, ensure_ascii=False)
            )
            db.add(result)
            db.commit()
            db.refresh(result)
            
        return analysis
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/backend/test_analyzer_save.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/app/services/analyzer_service.py tests/backend/test_analyzer_save.py
git commit -m "feat: update AnalyzerService to save results to database"
```
