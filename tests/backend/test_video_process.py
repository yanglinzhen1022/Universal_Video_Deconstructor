import pytest
import cv2
import numpy as np
from pathlib import Path
from unittest.mock import MagicMock, patch
from server.app.services.video_service import VideoService

@pytest.fixture
def dummy_video(tmp_path):
    video_path = tmp_path / "test_video.mp4"
    # Create a simple video with 30 frames
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(video_path), fourcc, 10.0, (640, 480))
    for i in range(30):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, f"Frame {i}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        out.write(frame)
    out.release()
    return video_path

def test_extract_key_frames_success(dummy_video, tmp_path):
    output_dir = tmp_path / "frames"
    service = VideoService()
    count = 3
    frames = service.extract_key_frames(dummy_video, output_dir, count=count)
    
    assert len(frames) == count
    for frame_path in frames:
        assert frame_path.exists()
        assert frame_path.suffix == ".jpg"

def test_extract_key_frames_release_on_error(dummy_video, tmp_path):
    output_dir = tmp_path / "frames"
    service = VideoService()
    
    with patch("cv2.VideoCapture") as mock_vc:
        mock_cap = MagicMock()
        mock_vc.return_value = mock_cap
        mock_cap.isOpened.return_value = True
        # Simulate an error during processing
        mock_cap.get.side_effect = RuntimeError("Something went wrong")
        
        with pytest.raises(RuntimeError, match="Something went wrong"):
            service.extract_key_frames(dummy_video, output_dir)
            
        mock_cap.release.assert_called_once()
