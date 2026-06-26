import pytest
from unittest.mock import MagicMock, patch
from server.app.services.ingestion_service import IngestionService
from server.app.db.models import Video

def test_sync_trends_logic():
    # Mock database session and CrawlerService
    db = MagicMock()
    crawler = MagicMock()
    
    # Mock crawler data
    crawler.fetch_douyin_trends.return_value = [
        {"platform": "douyin", "external_id": "v123", "title": "Cat 1", "url": "url1", "cover_url": "cover1", "hot_score": 100}
    ]
    crawler.fetch_toutiao_trends.return_value = []
    
    # Mock DB query to return None (video doesn't exist)
    db.query.return_value.filter.return_value.first.return_value = None
    
    service = IngestionService(db)
    # We patch CrawlerService in the constructor or mock it after creation
    with patch('server.app.services.ingestion_service.CrawlerService', return_value=crawler):
        service = IngestionService(db)
        service.sync_trends(keyword="猫咪")
    
    # Verify add was called for new video
    assert db.add.called
    args, _ = db.add.call_args
    assert isinstance(args[0], Video)
    assert args[0].external_id == "v123"
    assert db.commit.called
