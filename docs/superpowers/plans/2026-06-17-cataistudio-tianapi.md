# TianAPI Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrate TianAPI's short video parsing endpoint to allow real extraction of direct MP4 URLs from Douyin/Toutiao share links.

**Architecture:** Update the existing `ParserService` to call `https://apis.tianapi.com/videoparse/index` with the user's TianAPI Key. Enhance `AnalyzerService`'s video downloading logic to bypass basic anti-hotlinking by setting common mobile User-Agent headers.

**Tech Stack:** FastAPI, httpx.

---

## File Structure

- `server/app/core/config.py`: Add `TIANAPI_KEY` setting.
- `server/app/services/parser_service.py`: Implement TianAPI logic.
- `server/app/services/analyzer_service.py`: Enhance download headers.
- `tests/backend/test_parser.py`: Update tests for TianAPI integration.

---

## Tasks

### Task 1: Configuration Update

**Files:**
- Modify: `server/app/core/config.py`
- Modify: `.env`

- [ ] **Step 1: Update config.py**
```python
# In server/app/core/config.py
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MINIMAX_API_KEY: str
    MINIMAX_GROUP_ID: str
    MINIMAX_API_URL: str = "https://api.minimax.chat/v1/text/chatcompletion_v2"
    MINIMAX_MODEL: str = "Minimax-Text-01"
    TIANAPI_KEY: str = "" # Add this line
    PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent.parent
    UPLOAD_DIR: Path = PROJECT_ROOT / "uploads"
    FRAME_DIR: Path = PROJECT_ROOT / "frames"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
```

- [ ] **Step 2: Update .env template**
Append `TIANAPI_KEY=your_tianapi_key_here` to `.env`.

- [ ] **Step 3: Commit**
```bash
git add server/app/core/config.py .env
git commit -m "chore: add TIANAPI_KEY to configuration"
```

### Task 2: Implement TianAPI in ParserService

**Files:**
- Modify: `server/app/services/parser_service.py`
- Modify: `tests/backend/test_parser.py`

- [ ] **Step 1: Update test_parser.py**
```python
import pytest
from unittest.mock import AsyncMock, patch
from server.app.services.parser_service import ParserService

@pytest.mark.anyio
async def test_parse_direct_url():
    service = ParserService()
    url = "https://example.com/video.mp4"
    result = await service.resolve_video_url(url)
    assert result == url

@pytest.mark.anyio
async def test_parse_share_url_tianapi():
    service = ParserService()
    share_url = "https://v.douyin.com/abc/"
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_response = AsyncMock()
        mock_response.status_code = 200
        # Mocking TianAPI response format
        mock_response.json.return_value = {"code": 200, "result": {"videourl": "https://real-video.mp4"}}
        mock_post.return_value = mock_response
        
        result = await service.resolve_video_url(share_url)
        assert result == "https://real-video.mp4"
```

- [ ] **Step 2: Implement ParserService**
```python
import httpx
import re
import logging
from server.app.core.config import settings

logger = logging.getLogger(__name__)

class ParserService:
    async def resolve_video_url(self, input_text: str) -> str:
        """
        Takes raw input (direct URL, or share text containing a URL)
        and attempts to resolve it to a direct video URL via TianAPI.
        """
        # 1. Extract URL from text
        url_match = re.search(r'(https?://[^\s]+)', input_text)
        if not url_match:
            raise ValueError("No valid URL found in input")
        
        url = url_match.group(1)
        
        # 2. Check if it's already a direct video
        if url.endswith(('.mp4', '.webm', '.ogg')) or 'vjs.zencdn.net' in url:
            return url
            
        # 3. If it's a share link, call TianAPI
        if settings.TIANAPI_KEY and ("douyin" in url or "toutiao" in url):
            try:
                async with httpx.AsyncClient() as client:
                    payload = {
                        "key": settings.TIANAPI_KEY,
                        "url": url
                    }
                        
                    response = await client.post(
                        "https://apis.tianapi.com/videoparse/index", 
                        data=payload,
                        timeout=15.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data.get("code") == 200 and "result" in data:
                            result_data = data["result"]
                            # Try different keys TianAPI might use
                            video_url = result_data.get("videourl") or result_data.get("video_url") or result_data.get("url")
                            if video_url:
                                return video_url
                        logger.warning(f"TianAPI failed or returned unexpected format: {data}")
                    else:
                        logger.warning(f"TianAPI HTTP Error: {response.status_code}")
            except Exception as e:
                logger.error(f"Error calling TianAPI: {e}")
                
        # Fallback
        return url
```

- [ ] **Step 3: Run tests**
Run: `PYTHONPATH=. pytest tests/backend/test_parser.py -v`

- [ ] **Step 4: Commit**
```bash
git add server/app/services/parser_service.py tests/backend/test_parser.py
git commit -m "feat: implement TianAPI integration for video parsing"
```

### Task 3: Enhance Download Headers in AnalyzerService

Some parsed direct URLs still check the `User-Agent`. We need to add a generic mobile user agent when downloading the video to avoid 403 Forbidden errors.

**Files:**
- Modify: `server/app/services/analyzer_service.py`

- [ ] **Step 1: Update download logic in AnalyzerService**
Find the `async with httpx.AsyncClient() as client:` block in `analyze_video` and update it:
```python
            # In AnalyzerService.analyze_video, around line 35
            headers = {
                "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
            }
            async with httpx.AsyncClient() as client:
                async with client.stream("GET", video_url, follow_redirects=True, headers=headers) as response:
                    if response.status_code == 200:
                        with open(local_path, "wb") as f:
                            async for chunk in response.aiter_bytes():
                                f.write(chunk)
                    else:
                        return {"error": f"Failed to download video: {response.status_code}"}
```

- [ ] **Step 2: Commit**
```bash
git add server/app/services/analyzer_service.py
git commit -m "fix: add User-Agent headers to video download to bypass hotlink protection"
```
