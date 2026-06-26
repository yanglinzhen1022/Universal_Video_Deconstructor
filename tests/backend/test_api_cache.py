import pytest
import json
from fastapi.testclient import TestClient
from server.main import app
from server.app.db.base import SessionLocal, engine, Base
from server.app.db.models import Video, AnalysisResult
from unittest.mock import AsyncMock, patch

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def active_lifespan():
    with client:
        yield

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
    
    async def mock_analyze_side_effect(resolved_url, video_id=None, db=None):
        if video_id and db:
            result = AnalysisResult(
                video_id=video_id,
                content=json.dumps(first_response, ensure_ascii=False)
            )
            db.add(result)
            db.commit()
        return first_response
        
    mock_analyze.side_effect = mock_analyze_side_effect
    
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
