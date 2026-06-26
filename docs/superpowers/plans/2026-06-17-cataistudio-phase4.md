# CatAI Studio Phase 4 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement real video parsing support, allowing users to analyze videos via direct MP4 URLs or platform share links (using a third-party parsing API strategy).

**Architecture:** 
1. Backend: Add `VideoParserService` to resolve share links to direct MP4 URLs. We will implement a mockable third-party API integration (e.g., Tenapi pattern) that can be easily configured with a real key.
2. Frontend: Add a "Quick Parse" input field in the Header to submit custom URLs to the `/analyze` endpoint.

**Tech Stack:** FastAPI, httpx, React, TailwindCSS.

---

## File Structure

- `server/app/core/config.py`: Add parser API configuration.
- `server/app/services/parser_service.py`: Service to resolve share links to direct URLs.
- `server/app/api/endpoints.py`: Update `/analyze` to use parser service before analysis.
- `client/src/App.tsx`: Update header with input field and submit button.
- `tests/backend/test_parser.py`: Unit tests for parser logic.

---

## Tasks

### Task 1: Backend Parser Service

**Files:**
- Modify: `server/app/core/config.py`
- Create: `server/app/services/parser_service.py`
- Create: `tests/backend/test_parser.py`

- [ ] **Step 1: Update config.py**
Add `PARSER_API_URL` and `PARSER_API_KEY`.
```python
# In settings class
    PARSER_API_URL: str = "https://api.tenapi.cn/v2/video"
    PARSER_API_KEY: str = "" # Optional, some basic endpoints are free or require a key
```

- [ ] **Step 2: Write test for parser service**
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
async def test_parse_share_url():
    service = ParserService()
    share_url = "https://v.douyin.com/abc/"
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"code": 200, "data": {"url": "https://real-video.mp4"}}
        mock_post.return_value = mock_response
        
        result = await service.resolve_video_url(share_url)
        assert result == "https://real-video.mp4"
```

- [ ] **Step 3: Implement ParserService**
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
        and attempts to resolve it to a direct video URL.
        """
        # 1. Extract URL from text
        url_match = re.search(r'(https?://[^\s]+)', input_text)
        if not url_match:
            raise ValueError("No valid URL found in input")
        
        url = url_match.group(1)
        
        # 2. Check if it's already a direct video
        if url.endswith(('.mp4', '.webm', '.ogg')) or 'vjs.zencdn.net' in url:
            return url
            
        # 3. If it's a share link (e.g., douyin), call parser API
        if "douyin" in url or "toutiao" in url:
            try:
                # Example using a generic watermark-removal API pattern (e.g. Tenapi)
                # In production, replace with your specific provider's payload
                async with httpx.AsyncClient() as client:
                    payload = {"url": url}
                    if settings.PARSER_API_KEY:
                        payload["key"] = settings.PARSER_API_KEY
                        
                    response = await client.post(
                        settings.PARSER_API_URL, 
                        data=payload,
                        timeout=10.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data.get("code") == 200 and "data" in data and "url" in data["data"]:
                            return data["data"]["url"]
                    
                    logger.warning(f"Parser API failed or returned unexpected format: {response.text}")
            except Exception as e:
                logger.error(f"Error calling parser API: {e}")
                
        # Fallback: return the original URL and hope AnalyzerService can handle it or mock it
        return url
```

- [ ] **Step 4: Run test to verify it passes**
Run: `PYTHONPATH=. pytest tests/backend/test_parser.py -v`

- [ ] **Step 5: Commit**
```bash
git add server/app/core/config.py server/app/services/parser_service.py tests/backend/test_parser.py
git commit -m "feat: add video parser service for share links"
```

### Task 2: Update Analyze Endpoint

**Files:**
- Modify: `server/app/api/endpoints.py`
- Modify: `tests/backend/test_api.py`

- [ ] **Step 1: Integrate ParserService in endpoints.py**
```python
from fastapi import APIRouter, HTTPException, Body
from pathlib import Path
from server.app.services.analyzer_service import AnalyzerService
from server.app.services.parser_service import ParserService

router = APIRouter()
analyzer_service = AnalyzerService()
parser_service = ParserService()

@router.post("/analyze")
async def analyze_video_endpoint(video_path: str):
    try:
        # 1. Resolve URL if it's a share link
        resolved_url = await parser_service.resolve_video_url(video_path)
        
        # 2. Check if local path logic applies
        is_url = resolved_url.startswith(("http://", "https://"))
        path = Path(resolved_url)
        if not is_url and not path.exists():
            raise HTTPException(status_code=404, detail="Video file not found")
        
        # 3. Analyze
        result = await analyzer_service.analyze_video(resolved_url)
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

- [ ] **Step 2: Commit**
```bash
git add server/app/api/endpoints.py
git commit -m "feat: integrate parser service into analyze endpoint"
```

### Task 3: Frontend Header Input

**Files:**
- Modify: `client/src/App.tsx`

- [ ] **Step 1: Add input state and UI**
In `App.tsx`:
Add state: `const [customUrl, setCustomUrl] = useState('');`
Add function:
```tsx
  const handleCustomAnalyze = async () => {
    if (!customUrl.trim()) return;
    
    // Create a temporary mock video object to satisfy AnalysisPanel
    const tempVideo: Video = {
      id: 9999,
      platform: 'custom',
      external_id: 'custom',
      title: '自定义解析视频',
      url: customUrl,
      cover_url: '',
      hot_score: 0
    };
    
    setSelectedVideo(tempVideo);
    setAnalysis(null);
    setPrompt('');
    setIsAnalyzing(true);
    
    try {
      const result = await analyzeVideo(customUrl);
      setAnalysis(result);
      if (result.choices && result.choices.length > 0) {
        setPrompt(result.choices[0].message.content);
      }
    } catch (err) {
      console.error('Custom analysis failed:', err);
      alert("解析失败，请检查链接或后端配置。");
    } finally {
      setIsAnalyzing(false);
    }
  };
```

- [ ] **Step 2: Update Header JSX**
```tsx
      <header className="h-16 border-b flex items-center justify-between px-8 shrink-0 bg-white z-10">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-orange-400 to-red-500 rounded-xl flex items-center justify-center text-2xl shadow-md">
            🐱
          </div>
          <h1 className="text-2xl font-black bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent tracking-tight">
            CatAI Studio
          </h1>
        </div>
        
        {/* New Input Section */}
        <div className="flex-1 max-w-xl mx-8 flex items-center gap-2">
           <input 
             type="text" 
             value={customUrl}
             onChange={(e) => setCustomUrl(e.target.value)}
             placeholder="粘贴直链或抖音分享口令..."
             className="flex-1 px-4 py-2 border rounded-full text-sm focus:outline-none focus:ring-2 focus:ring-orange-300"
             disabled={isAnalyzing}
           />
           <button 
             onClick={handleCustomAnalyze}
             disabled={!customUrl.trim() || isAnalyzing}
             className="bg-orange-500 text-white px-4 py-2 rounded-full text-sm font-bold shadow-md hover:bg-orange-600 disabled:opacity-50 transition-colors shrink-0"
           >
             解析并分析
           </button>
        </div>

        <div className="flex items-center gap-4">
           <span className="text-xs font-medium text-gray-400 bg-gray-100 px-3 py-1 rounded-full">
             {videos.length > 0 ? `已加载 ${videos.length} 个视频` : '准备就绪'}
           </span>
        </div>
      </header>
```

- [ ] **Step 3: Commit**
```bash
git add client/src/App.tsx
git commit -m "feat: add quick parse input to frontend header"
```
