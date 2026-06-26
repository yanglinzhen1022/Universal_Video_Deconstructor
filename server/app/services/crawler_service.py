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
