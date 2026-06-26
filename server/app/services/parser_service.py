import httpx
import re
import logging
from server.app.core.config import settings

logger = logging.getLogger(__name__)

class ParserService:
    async def resolve_video_url(self, input_text: str) -> str:
        """
        Takes raw input (direct URL, or share text containing a URL)
        and attempts to resolve it to a direct video URL via TianAPI.
        """
        # 1. Extract URL from text
        url_match = re.search(r'(https?://[^\s]+)', input_text)
        if not url_match:
            raise ValueError("No valid URL found in input")
        
        url = url_match.group(1)
        
        # 2. Check if it's already a direct video
        if url.endswith(('.mp4', '.webm', '.ogg')) or 'vjs.zencdn.net' in url:
            return url
            
        # 3. If it's a share link, call TianAPI
        if settings.TIANAPI_KEY and ("douyin" in url or "toutiao" in url):
            try:
                async with httpx.AsyncClient() as client:
                    payload = {
                        "key": settings.TIANAPI_KEY,
                        "url": url
                    }
                        
                    response = await client.post(
                        "https://apis.tianapi.com/shortvideo/index", 
                        data=payload,
                        timeout=15.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data.get("code") == 200 and "result" in data:
                            result_data = data["result"]
                            # Try different keys TianAPI might use
                            video_url = result_data.get("videourl") or result_data.get("video_url") or result_data.get("url")
                            if video_url:
                                return video_url
                        logger.warning(f"TianAPI failed or returned unexpected format: {data}")
                        raise ValueError("天行数据解析失败或您的 API 暂未开通该服务权限，无法获取视频直链。")
                    else:
                        logger.warning(f"TianAPI HTTP Error: {response.status_code}")
                        raise ValueError(f"天行数据接口报错: HTTP {response.status_code}")
            except ValueError:
                raise
            except Exception as e:
                logger.error(f"Error calling TianAPI: {e}")
                raise ValueError("调用天行数据解析接口时发生网络错误。")
                
        # Fallback
        return url
