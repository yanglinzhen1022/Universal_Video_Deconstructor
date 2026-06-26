import pytest
from unittest.mock import MagicMock, patch
from server.app.services.crawler_service import CrawlerService

@pytest.fixture
def crawler_service():
    return CrawlerService()

def test_fetch_douyin_trends_mock(crawler_service):
    with patch('server.app.services.crawler_service.requests.get') as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "code": 200,
            "result": {
                "list": [
                    {"word": "可爱猫咪", "hotindex": 5000000, "url": "https://v.douyin.com/mock1/"},
                    {"word": "时事新闻", "hotindex": 8000000, "url": "https://v.douyin.com/mock2/"}
                ]
            }
        }
        mock_get.return_value = mock_response
        
        # Test with filtering
        results = crawler_service.fetch_douyin_trends()
        assert len(results) > 0
        assert results[0]['platform'] == 'douyin'
        # The word '猫' is in '可爱猫咪', so it should be prioritized or included

def test_fetch_toutiao_trends_mock(crawler_service):
    results = crawler_service.fetch_toutiao_trends("猫咪")
    # For now, it might be fallback or empty, just basic test
    assert isinstance(results, list)
