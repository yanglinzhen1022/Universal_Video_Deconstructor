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
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post, \
         patch("server.app.services.parser_service.settings.TIANAPI_KEY", "test_key"):
        mock_response = AsyncMock()
        mock_response.status_code = 200
        # Mocking TianAPI response format
        mock_response.json = lambda: {"code": 200, "result": {"videourl": "https://real-video.mp4"}}
        mock_post.return_value = mock_response
        
        result = await service.resolve_video_url(share_url)
        assert result == "https://real-video.mp4"
