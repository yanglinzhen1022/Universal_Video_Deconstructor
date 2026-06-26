import pytest
from fastapi.testclient import TestClient
from server.main import app # Import the FastAPI app instance
from unittest.mock import AsyncMock, patch
from pathlib import Path
from server.app.core.config import settings
import os

# Use FastAPI's TestClient directly for all tests
client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@patch("server.app.api.endpoints.parser_service.resolve_video_url", new_callable=AsyncMock)
def test_analyze_endpoint_not_found(mock_resolve):
    mock_resolve.return_value = "/tmp/definitely_not_a_real_file.mp4" # Mock it to return a non-existent local path
    response = client.post("/analyze", params={"video_path": "non_existent.mp4"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Video file not found"

@patch("server.app.api.endpoints.parser_service.resolve_video_url", new_callable=AsyncMock)
def test_analyze_endpoint_bad_url(mock_resolve):
    mock_resolve.side_effect = ValueError("Invalid URL")
    response = client.post("/analyze", params={"video_path": "invalid_url"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid URL"

@patch("server.app.services.analyzer_service.AnalyzerService.analyze_video", new_callable=AsyncMock)
@patch("server.app.api.endpoints.parser_service.resolve_video_url", new_callable=AsyncMock)
def test_analyze_endpoint_success(mock_resolve, mock_analyze, tmp_path):
    video_path = tmp_path / "test_video.mp4"
    video_path.touch()
    
    mock_result = {"choices": [{"message": {"content": "result"}}]}
    
    mock_analyze.return_value = mock_result
    mock_resolve.return_value = str(video_path)
    
    response = client.post("/analyze", params={"video_path": str(video_path)})
    
    assert response.status_code == 200
    assert response.json() == mock_result
    mock_analyze.assert_called_once_with(str(video_path))
    mock_resolve.assert_called_once_with(str(video_path))

@patch("server.app.services.analyzer_service.AnalyzerService.analyze_video", new_callable=AsyncMock)
def test_upload_endpoint(mock_analyze):
    file_content = b"dummy video content"
    files = {"file": ("test.mp4", file_content, "video/mp4")}
    
    mock_analyze.return_value = {"choices": [{"message": {"content": "Uploaded analysis"}}]}
    
    # Ensure the UPLOAD_DIR exists for the test
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    response = client.post("/upload", files=files)
    
    assert response.status_code == 200
    assert response.json() == {"choices": [{"message": {"content": "Uploaded analysis"}}]}
    
    # Verify that the file was temporarily saved and then deleted
    assert not any(f.name.startswith("upload_") for f in settings.UPLOAD_DIR.iterdir())
