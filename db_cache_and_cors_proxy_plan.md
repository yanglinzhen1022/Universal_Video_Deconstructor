# 数据库缓存与防盗链代理实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现视频分析结果的 SQLite 缓存机制，以节省大模型 API 消耗；同时开发支持 Range 分片请求的后端防盗链代理接口，并与前端 `<video>` 播放器完美对接，解决跨域及播放限制问题。

**Architecture:** 
1. 在 FastAPI 中引入 `get_db` 会话注入，通过查询 `videos` 和 `analysis_results` 表判断是否存在命中，并在首发解析时将结果持久化。
2. 开发异步 Range 代理端点，利用 `httpx.AsyncClient` 双向转发 Range 请求和分片流数据。
3. 前端判断若是网络视频直链，则自动路由至后端代理接口播放。

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, React, Axios, httpx

## Global Constraints

- 所有分析类、总结类及计划类 Markdown 文档都必须直接创建并保存在项目根目录下，绝对不能仅保存在临时 Artifacts 目录。
- 保证后端 24/24 既有测试在改造后依然能够全部通过。
- 使用 `PYTHONPATH=. pytest` 运行测试套件。

---

### Task 1: 数据库缓存 (DB Cache) 开发与验证

**Files:**
- Modify: `server/app/api/endpoints.py`
- Test: `tests/backend/test_api_cache.py`

**Interfaces:**
- Consumes: `get_db` from `server/app/db/base.py`
- Produces: `/analyze` 接口的数据库缓存匹配机制与持久化

- [ ] **Step 1: 编写测试用例验证二次请求缓存命中**

创建测试文件 `tests/backend/test_api_cache.py`：
```python
import pytest
import json
from fastapi.testclient import TestClient
from server.main import app
from server.app.db.base import SessionLocal, engine, Base
from server.app.db.models import Video, AnalysisResult
from unittest.mock import AsyncMock, patch

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.query(AnalysisResult).delete()
    db.query(Video).delete()
    db.commit()
    db.close()
    yield
    db = SessionLocal()
    db.query(AnalysisResult).delete()
    db.query(Video).delete()
    db.commit()
    db.close()

@patch("server.app.services.analyzer_service.AnalyzerService.analyze_video", new_callable=AsyncMock)
@patch("server.app.api.endpoints.parser_service.resolve_video_url", new_callable=AsyncMock)
def test_analyze_caching(mock_resolve, mock_analyze):
    video_url = "https://example.com/cute_cat.mp4"
    mock_resolve.return_value = video_url
    
    # 模拟第一次 AI 分析的返回
    first_response = {"choices": [{"message": {"content": "First Analysis Result"}}]}
    mock_analyze.return_value = first_response
    
    # 1. 第一次请求 - 应触发分析并入库
    resp1 = client.post("/analyze", params={"video_path": video_url})
    assert resp1.status_code == 200
    assert resp1.json() == first_response
    assert mock_analyze.call_count == 1
    
    # 2. 第二次请求相同的 URL - 应直接走缓存，不调用 analyze_video
    resp2 = client.post("/analyze", params={"video_path": video_url})
    assert resp2.status_code == 200
    assert resp2.json() == first_response
    assert mock_analyze.call_count == 1  # 依然是 1 次，说明走了缓存
```

- [ ] **Step 2: 运行测试以验证其失败**

运行：`PYTHONPATH=. pytest tests/backend/test_api_cache.py -v`
预期结果：测试失败，因为 `/analyze` 接口还没有对接数据库，两次请求都会调用大模型服务。

- [ ] **Step 3: 实现 `/analyze` 接口的缓存及存库逻辑**

修改 `server/app/api/endpoints.py`，完整导入 `Depends`、`Session`、`get_db` 和 `Video`、`AnalysisResult` 模型，并改造接口：
```python
from fastapi import APIRouter, HTTPException, File, UploadFile, Depends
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
```

- [ ] **Step 4: 运行测试验证缓存测试通过**

运行：`PYTHONPATH=. pytest tests/backend/test_api_cache.py -v`
预期结果：测试通过 (PASS)。

- [ ] **Step 5: 验证项目所有既有测试通过**

运行：`PYTHONPATH=. pytest`
预期结果：24 个既有测试 + 1 个新增缓存测试，全部 25 个测试通过。

- [ ] **Step 6: 提交更改**

```bash
git add server/app/api/endpoints.py tests/backend/test_api_cache.py
git commit -m "feat: implement sqlite caching for /analyze endpoint"
```

---

### Task 2: 后端 Range-aware CORS 代理 (CORS Proxy) 开发

**Files:**
- Modify: `server/app/api/endpoints.py`
- Test: `tests/backend/test_proxy.py`

**Interfaces:**
- Produces: `GET /proxy` 接口，支持 Range 头与分片流转发

- [ ] **Step 1: 编写代理测试用例**

创建测试文件 `tests/backend/test_proxy.py`：
```python
import pytest
from fastapi.testclient import TestClient
from server.main import app
from unittest.mock import AsyncMock, patch, MagicMock

client = TestClient(app)

def test_proxy_not_found():
    # 模拟没有参数时报 422
    response = client.get("/proxy")
    assert response.status_code == 422

@patch("httpx.AsyncClient.send")
def test_proxy_success_200(mock_send):
    # 模拟常规 200 OK 响应
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.headers = {
        "content-type": "video/mp4",
        "content-length": "100"
    }
    
    async def mock_aiter_bytes(*args, **kwargs):
        yield b"chunk1"
        yield b"chunk2"
        
    mock_resp.aiter_bytes = mock_aiter_bytes
    mock_resp.aclose = AsyncMock()
    mock_send.return_value = mock_resp
    
    response = client.get("/proxy", params={"url": "https://example.com/video.mp4"})
    assert response.status_code == 200
    assert response.headers.get("content-type") == "video/mp4"
    assert response.headers.get("content-length") == "100"
    assert response.headers.get("accept-ranges") == "bytes"
    assert response.content == b"chunk1chunk2"

@patch("httpx.AsyncClient.send")
def test_proxy_success_206(mock_send):
    # 模拟支持 Range 的 206 响应
    mock_resp = MagicMock()
    mock_resp.status_code = 206
    mock_resp.headers = {
        "content-type": "video/mp4",
        "content-length": "50",
        "content-range": "bytes 50-99/100"
    }
    
    async def mock_aiter_bytes(*args, **kwargs):
        yield b"chunk_slice"
        
    mock_resp.aiter_bytes = mock_aiter_bytes
    mock_resp.aclose = AsyncMock()
    mock_send.return_value = mock_resp
    
    response = client.get(
        "/proxy", 
        params={"url": "https://example.com/video.mp4"},
        headers={"Range": "bytes=50-99"}
    )
    assert response.status_code == 206
    assert response.headers.get("content-range") == "bytes 50-99/100"
    assert response.headers.get("content-length") == "50"
    assert response.content == b"chunk_slice"
```

- [ ] **Step 2: 运行测试验证失败**

运行：`PYTHONPATH=. pytest tests/backend/test_proxy.py -v`
预期结果：失败，因为 `/proxy` 路由尚未定义。

- [ ] **Step 3: 实现 `/proxy` 代理路由**

在 `server/app/api/endpoints.py` 中添加代理接口：
```python
from fastapi import Request
from fastapi.responses import StreamingResponse
import httpx

# 在 endpoints.py 的适当位置插入该路由
@router.get("/proxy")
async def proxy_video(url: str, request: Request):
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
    }
    
    # 转发客户端的 Range 头，这对视频拖动播放非常重要
    range_header = request.headers.get("range")
    if range_header:
        headers["Range"] = range_header

    client = httpx.AsyncClient()
    
    try:
        req = client.build_request("GET", url, headers=headers)
        response = await client.send(req, stream=True)
        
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
                await client.aclose()
                
        return StreamingResponse(
            stream_generator(),
            status_code=status_code,
            media_type=content_type,
            headers=resp_headers
        )
    except Exception as e:
        await client.aclose()
        raise HTTPException(status_code=500, detail=f"Proxy error: {str(e)}")
```

- [ ] **Step 4: 运行代理测试以验证其通过**

运行：`PYTHONPATH=. pytest tests/backend/test_proxy.py -v`
预期结果：通过 (PASS)。

- [ ] **Step 5: 验证所有测试都通过**

运行：`PYTHONPATH=. pytest`
预期结果：所有 27 个测试用例全部通过。

- [ ] **Step 6: 提交更改**

```bash
git add server/app/api/endpoints.py tests/backend/test_proxy.py
git commit -m "feat: add video streaming CORS proxy with Range support"
```

---

### Task 3: 前端页面对接代理

**Files:**
- Modify: `client/src/App.tsx`

- [ ] **Step 1: 改造前端视频路径绑定**

在 `client/src/App.tsx` 中定位到 `<video>` 播放器的部分，并实现代理路径转换。

找到第 166 行左右的：
```tsx
              {videoUrl ? (
                <video src={videoUrl} controls autoPlay muted loop className="w-full h-full object-contain"></video>
              ) : (
                <span className="text-gray-400 text-sm font-medium">视频将在此处播放</span>
              )}
```

修改为使用代理转换逻辑：
```tsx
              {videoUrl ? (
                (() => {
                  const API_BASE = 'http://localhost:8000';
                  // 仅对以 http:// 或 https:// 开头的网络视频直链启用代理
                  const isNetworkUrl = 
                    (videoUrl.startsWith('http://') || videoUrl.startsWith('https://')) && 
                    !videoUrl.startsWith(window.location.origin);
                  
                  const videoSrc = isNetworkUrl 
                    ? `${API_BASE}/proxy?url=${encodeURIComponent(videoUrl)}` 
                    : videoUrl;
                    
                  return (
                    <video 
                      src={videoSrc} 
                      controls 
                      autoPlay 
                      muted 
                      loop 
                      className="w-full h-full object-contain"
                    ></video>
                  );
                })()
              ) : (
                <span className="text-gray-400 text-sm font-medium">视频将在此处播放</span>
              )}
```

- [ ] **Step 2: 编译前端以验证没有 TS 类型错误**

在 `client` 目录下运行编译：
```bash
cd client
npm run build
```
预期结果：编译成功，无任何 TS 错误。

- [ ] **Step 3: 提交更改**

```bash
git add client/src/App.tsx
git commit -m "feat: integrate CORS video proxy in React frontend"
```
