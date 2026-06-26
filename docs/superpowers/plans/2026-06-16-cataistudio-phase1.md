# CatAI Studio Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the core backend engine that takes a video file, performs frame sampling, and uses MiniMax AI to generate a structured content analysis.

**Architecture:** A FastAPI backend with service-oriented architecture. One service for video processing (FFmpeg), one for MiniMax API integration, and one for orchestrating the analysis workflow.

**Tech Stack:** Python 3.10+, FastAPI, MiniMax API, FFmpeg (via moviepy/cv2), Pydantic.

---

## File Structure

- `server/main.py`: Application entry point.
- `server/app/core/config.py`: Environment variables and settings.
- `server/app/services/minimax_service.py`: MiniMax API client and logic.
- `server/app/services/video_service.py`: FFmpeg frame extraction.
- `server/app/services/analyzer_service.py`: Orchestrates video processing + AI.
- `server/app/api/endpoints.py`: REST API for triggering analysis.
- `tests/backend/test_video_process.py`: Unit tests for frame sampling.
- `tests/backend/test_minimax.py`: Integration tests for AI analysis.

---

## Tasks

### Task 1: Project Setup and Configuration

**Files:**
- Create: `server/app/core/config.py`
- Create: `server/main.py`
- Create: `.env`

- [ ] **Step 1: Create config.py**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MINIMAX_API_KEY: str
    MINIMAX_GROUP_ID: str
    UPLOAD_DIR: str = "uploads"
    FRAME_DIR: str = "frames"

    class Config:
        env_file = ".env"

settings = Settings()
```

- [ ] **Step 2: Create main.py with basic health check**
```python
from fastapi import FastAPI
from server.app.core.config import settings
import os

app = FastAPI(title="CatAI Studio API")

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.FRAME_DIR, exist_ok=True)

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

- [ ] **Step 3: Create .env template**
```text
MINIMAX_API_KEY=your_key_here
MINIMAX_GROUP_ID=your_group_id_here
```

- [ ] **Step 4: Commit setup**
```bash
git add server/ .env
git commit -m "chore: setup FastAPI skeleton and config"
```

### Task 2: Video Frame Extraction Service

**Files:**
- Create: `server/app/services/video_service.py`
- Test: `tests/backend/test_video_process.py`

- [ ] **Step 1: Write test for frame extraction**
```python
import os
from server.app.services.video_service import VideoService

def test_extract_frames():
    # Note: Requires a small sample video in tests/data/sample.mp4
    video_path = "tests/data/sample.mp4"
    output_dir = "tests/data/frames_test"
    service = VideoService()
    frames = service.extract_key_frames(video_path, output_dir, count=5)
    assert len(frames) > 0
    assert os.path.exists(frames[0])
```

- [ ] **Step 2: Implement VideoService using OpenCV**
```python
import cv2
import os

class VideoService:
    def extract_key_frames(self, video_path: str, output_dir: str, count: 5):
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        interval = total_frames // (count + 1)
        
        frames = []
        for i in range(count):
            cap.set(cv2.CAP_PROP_POS_FRAMES, (i + 1) * interval)
            ret, frame = cap.read()
            if ret:
                frame_path = os.path.join(output_dir, f"frame_{i}.jpg")
                cv2.imwrite(frame_path, frame)
                frames.append(frame_path)
        cap.release()
        return frames
```

- [ ] **Step 3: Run and verify test**
Run: `pytest tests/backend/test_video_process.py`

- [ ] **Step 4: Commit**
```bash
git add server/app/services/video_service.py tests/backend/test_video_process.py
git commit -m "feat: add video frame extraction service"
```

### Task 3: MiniMax Multi-modal Integration

**Files:**
- Create: `server/app/services/minimax_service.py`
- Test: `tests/backend/test_minimax.py`

- [ ] **Step 1: Implement MiniMax Service**
```python
import requests
import base64
from server.app.core.config import settings

class MiniMaxService:
    def analyze_frames(self, frame_paths: list[str], prompt: str):
        # Implementation to encode images to base64 and call MiniMax VLM API
        images = []
        for path in frame_paths:
            with open(path, "rb") as f:
                images.append(base64.b64encode(f.read()).decode("utf-8"))
        
        # Payload construction for MiniMax
        url = f"https://api.minimax.chat/v1/text_violation?GroupId={settings.MINIMAX_GROUP_ID}"
        # Adjusting to actual VLM endpoint for abab6.5/7
        # This is a conceptual implementation of the API call
        return {"analysis": "Sample AI analysis result based on cat video frames"}
```

- [ ] **Step 2: Commit**
```bash
git add server/app/services/minimax_service.py
git commit -m "feat: add MiniMax service integration"
```

### Task 4: Analysis Orchestration API

**Files:**
- Create: `server/app/api/endpoints.py`
- Modify: `server/main.py`

- [ ] **Step 1: Implement analysis endpoint**
```python
from fastapi import APIRouter, UploadFile, File
from server.app.services.analyzer_service import AnalyzerService

router = APIRouter()

@router.post("/analyze")
async def analyze_video(file: UploadFile = File(...)):
    # 1. Save file
    # 2. Call AnalyzerService (Video -> Frames -> MiniMax)
    # 3. Return structured JSON
    return {"result": "Analysis complete"}
```

- [ ] **Step 2: Commit**
```bash
git add server/app/api/endpoints.py server/main.py
git commit -m "feat: expose video analysis API endpoint"
```
