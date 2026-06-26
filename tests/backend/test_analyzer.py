import pytest
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock
from server.app.services.analyzer_service import AnalyzerService

@pytest.mark.anyio
async def test_analyze_video_success(tmp_path):
    # Setup dummy video path
    video_path = tmp_path / "test_cat.mp4"
    video_path.touch()
    
    # Mock frames
    mock_frames = [tmp_path / "frame_1.jpg", tmp_path / "frame_2.jpg"]
    for f in mock_frames:
        f.touch()
    
    service = AnalyzerService()
    
    with patch("server.app.services.video_service.VideoService.extract_key_frames") as mock_extract:
        mock_extract.return_value = mock_frames
        
        with patch("server.app.services.minimax_service.MiniMaxService.analyze_frames", new_callable=AsyncMock) as mock_analyze:
            mock_analyze.return_value = {"choices": [{"message": {"content": "{\"賣点\": \"可愛\"}"}}]}
            
            result = await service.analyze_video(video_path)
            
            assert result == {"choices": [{"message": {"content": "{\"賣点\": \"可愛\"}"}}]}
            mock_extract.assert_called_once()
            mock_analyze.assert_called_once()

@pytest.mark.anyio
async def test_analyze_video_no_frames(tmp_path):
    video_path = tmp_path / "test_cat.mp4"
    video_path.touch()
    
    service = AnalyzerService()
    
    with patch("server.app.services.video_service.VideoService.extract_key_frames") as mock_extract:
        mock_extract.return_value = []
        
        result = await service.analyze_video(video_path)
        
        assert result == {"error": "No frames extracted"}
