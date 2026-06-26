import pytest
from fastapi.testclient import TestClient
from server.main import app
from unittest.mock import AsyncMock, patch, MagicMock

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def active_lifespan():
    with client:
        yield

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

def test_proxy_ssrf_safety():
    # Test local/loopback IP address
    resp = client.get("/proxy", params={"url": "http://127.0.0.1/video.mp4"})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Unsafe or invalid URL"

    # Test localhost hostname
    resp = client.get("/proxy", params={"url": "http://localhost/video.mp4"})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Unsafe or invalid URL"

    # Test private IP address
    resp = client.get("/proxy", params={"url": "http://192.168.1.1/video.mp4"})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Unsafe or invalid URL"

    # Test invalid scheme
    resp = client.get("/proxy", params={"url": "ftp://example.com/video.mp4"})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Unsafe or invalid URL"

    # Test malformed/invalid URL
    resp = client.get("/proxy", params={"url": "not-a-url"})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Unsafe or invalid URL"
