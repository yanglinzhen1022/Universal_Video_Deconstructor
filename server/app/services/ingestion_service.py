import logging
from typing import List, Dict
from sqlalchemy.orm import Session
from server.app.db.models import Video
from server.app.services.crawler_service import CrawlerService

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.crawler_service = CrawlerService()

    def sync_trends(self, keyword: str = "猫咪"):
        """
        Fetch trends from platforms and upsert into the database.
        """
        douyin_trends = self.crawler_service.fetch_douyin_trends(keyword)
        toutiao_trends = self.crawler_service.fetch_toutiao_trends(keyword)
        
        all_trends = douyin_trends + toutiao_trends
        
        for item in all_trends:
            self._upsert_video(item)
        
        self.db.commit()
        logger.info(f"Synced {len(all_trends)} trends for keyword: {keyword}")

    def _upsert_video(self, item: Dict):
        # Check if video exists
        video = self.db.query(Video).filter(Video.external_id == item["external_id"]).first()
        
        if video:
            # Update existing video
            video.hot_score = item.get("hot_score", 0)
            video.title = item.get("title", video.title)
            video.cover_url = item.get("cover_url", video.cover_url)
        else:
            # Create new video
            new_video = Video(
                platform=item["platform"],
                external_id=item["external_id"],
                title=item["title"],
                url=item["url"],
                cover_url=item.get("cover_url"),
                hot_score=item.get("hot_score", 0)
            )
            self.db.add(new_video)
