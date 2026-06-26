import pytest
from fastapi.testclient import TestClient
from server.main import app
from server.app.db.base import get_db, Base, engine, SessionLocal
from server.app.db.models import Video
from unittest.mock import patch

client = TestClient(app)

@pytest.fixture(scope="function")
def db_session():
    # Ensure tables are created
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    # Clean up videos table before each test
    session.query(Video).delete()
    session.commit()
    try:
        yield session
    finally:
        session.close()

def test_get_trends_videos_empty(db_session):
    response = client.get("/trends/videos")
    assert response.status_code == 200
    assert response.json() == []

def test_get_trends_videos_with_data(db_session):
    # Add some dummy data
    v1 = Video(
        platform="douyin",
        external_id="123",
        title="Video 1",
        url="http://v1",
        hot_score=100
    )
    v2 = Video(
        platform="toutiao",
        external_id="456",
        title="Video 2",
        url="http://v2",
        hot_score=200
    )
    db_session.add(v1)
    db_session.add(v2)
    db_session.commit()

    response = client.get("/trends/videos")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    # Should be sorted by hot_score desc
    assert data[0]["external_id"] == "456"
    assert data[1]["external_id"] == "123"

def test_sync_trends_success():
    with patch("server.app.services.ingestion_service.IngestionService.sync_trends") as mock_sync:
        response = client.post("/trends/sync")
        assert response.status_code == 200
        assert response.json()["status"] == "success"
        mock_sync.assert_called_once()

def test_sync_trends_failure():
    with patch("server.app.services.ingestion_service.IngestionService.sync_trends") as mock_sync:
        mock_sync.side_effect = Exception("Sync failed")
        response = client.post("/trends/sync")
        assert response.status_code == 500
        assert "Sync failed" in response.json()["detail"]
