import pytest
from unittest.mock import MagicMock, AsyncMock
from pathlib import Path
from server.app.services.analyzer_service import AnalyzerService
from server.app.db.models import AnalysisResult

@pytest.mark.anyio
async def test_analyze_video_saves_to_db(tmp_path):
    db = MagicMock()
    service = AnalyzerService()
    
    # Mock dependencies
    service.video_service.extract_key_frames = MagicMock(return_value=["frame1.jpg"])
    service.minimax_service.analyze_frames = AsyncMock(return_value={"result": "cat is cute"})
    
    video_path = tmp_path / "test_video.mp4"
    video_path.touch()
    video_id = 1
    
    # This should fail if we haven't updated the method signature or implementation
    result = await service.analyze_video(video_path, video_id=video_id, db=db)
    
    assert result == {"result": "cat is cute"}
    assert db.add.called
    args, _ = db.add.call_args
    assert isinstance(args[0], AnalysisResult)
    assert args[0].video_id == video_id
    assert db.commit.called
