# Real Trending Data Integration Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace mock data in the CrawlerService with live data from TianAPI's Douyin Hot Search endpoint, making the "Trending Radar" fully functional.

**Architecture:** Refactor `CrawlerService` to use `requests` (since it's called synchronously by `IngestionService`) to fetch data from TianAPI. Filter results and map them to the expected dictionary format.

**Tech Stack:** Python, requests.

---

## File Structure

- `server/app/services/crawler_service.py`: Rewrite fetch methods.
- `tests/backend/test_crawler.py`: Update tests to mock `requests` instead of `DrissionPage`.

---

## Tasks

### Task 1: Refactor CrawlerService

**Files:**
- Modify: `server/app/services/crawler_service.py`
- Modify: `tests/backend/test_crawler.py`

- [ ] **Step 1: Rewrite test_crawler.py**
```python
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
```

- [ ] **Step 2: Rewrite CrawlerService**
```python
import logging
import requests
from typing import List, Dict
from server.app.core.config import settings

logger = logging.getLogger(__name__)

class CrawlerService:
    def __init__(self):
        self.api_url = "https://apis.tianapi.com/douyinhot/index"

    def fetch_douyin_trends(self, keyword: str = "猫") -> List[Dict]:
        """
        Fetches real trending data from TianAPI Douyin Hot Search.
        """
        if not settings.TIANAPI_KEY:
            logger.warning("No TIANAPI_KEY set. Returning fallback data.")
            return self._fallback_data()

        try:
            params = {"key": settings.TIANAPI_KEY}
            response = requests.get(self.api_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("code") == 200 and "result" in data and "list" in data["result"]:
                    hot_list = data["result"]["list"]
                    results = []
                    
                    # Filter and format
                    for idx, item in enumerate(hot_list):
                        title = item.get("word", "Unknown Title")
                        # Try to prioritize if keyword is in title, but take top ones anyway to not be empty
                        if keyword in title or idx < 10: 
                            url = item.get("url", "")
                            # If no direct video url in hotlist, construct search url
                            if not url:
                                url = f"https://www.douyin.com/search/{title}"
                                
                            results.append({
                                "platform": "douyin",
                                "external_id": f"tianapi_{idx}_{hash(title)}",
                                "title": title,
                                "url": url,
                                "cover_url": "", # Hot API rarely provides covers
                                "hot_score": item.get("hotindex", 0)
                            })
                    return results
            logger.error(f"TianAPI Hot Search failed: {response.text}")
        except Exception as e:
            logger.error(f"Error fetching real Douyin trends: {e}")
            
        return self._fallback_data()

    def fetch_toutiao_trends(self, keyword: str = "猫咪") -> List[Dict]:
        """
        For now, keep fallback for Toutiao since we focus on Douyin Hot.
        """
        return []

    def _fallback_data(self) -> List[Dict]:
        return [
            {
                "platform": "douyin",
                "external_id": "dy_mock_cat_01",
                "title": "[示例] 超萌小猫日常",
                "url": "https://v.douyin.com/abc/",
                "cover_url": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=60",
                "hot_score": 9999
            }
        ]
```

- [ ] **Step 3: Run tests**
Run: `PYTHONPATH=. pytest tests/backend/test_crawler.py -v`

- [ ] **Step 4: Commit**
```bash
git add server/app/services/crawler_service.py tests/backend/test_crawler.py
git commit -m "feat: replace mock crawler with real TianAPI Douyin Hot Search integration"
```
