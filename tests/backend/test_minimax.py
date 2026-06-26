import pytest
import httpx
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock
from server.app.services.minimax_service import MiniMaxService
from server.app.core.config import settings

@pytest.mark.anyio
async def test_analyze_frames_success(tmp_path):
    # Setup dummy image
    img_path = tmp_path / "test.jpg"
    img_path.write_bytes(b"dummy image data")
    
    service = MiniMaxService()
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Analysis result"}}]
    }
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        result = await service.analyze_frames([img_path], "Analyze this")
        
        assert result["choices"][0]["message"]["content"] == "Analysis result"
        mock_post.assert_called_once()
        # Verify payload structure
        args, kwargs = mock_post.call_args
        payload = kwargs["json"]
        assert payload["model"] == settings.MINIMAX_MODEL
        assert payload["messages"][0]["role"] == "user"
        assert payload["messages"][0]["content"][0]["text"] == "Analyze this"
        assert "image_url" in payload["messages"][0]["content"][1]

@pytest.mark.anyio
async def test_analyze_frames_api_error(tmp_path):
    img_path = tmp_path / "test.jpg"
    img_path.write_bytes(b"dummy image data")
    
    service = MiniMaxService()
    
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
        "Unauthorized", request=MagicMock(), response=mock_response
    )

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        with pytest.raises(httpx.HTTPStatusError):
            await service.analyze_frames([img_path], "Analyze this")
