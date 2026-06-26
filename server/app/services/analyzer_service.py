import json
import httpx
import tempfile
import shutil
import logging
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session
from server.app.services.video_service import VideoService
from server.app.services.minimax_service import MiniMaxService
from server.app.db.models import AnalysisResult
from server.app.core.config import settings

logger = logging.getLogger(__name__)

class AnalyzerService:
    def __init__(self):
        self.video_service = VideoService()
        self.minimax_service = MiniMaxService()

    async def analyze_video(self, video_path: Path | str, video_id: Optional[int] = None, db: Optional[Session] = None) -> dict:
        video_url = str(video_path)
        
        # 1. Check for specific non-existent URLs or mock responses
        if "douyin.com/search/" in video_url or "toutiao.com/search" in video_url:
             return {
                 "error": "这是一个热搜话题链接，而非具体的视频。请点击左侧卡片的跳转按钮前往平台观看，挑选喜欢的具体视频后，复制其分享链接粘贴到顶部进行解析。"
             }

        # 2. Download remote video if it's a real URL
        is_url = video_url.startswith(("http://", "https://"))
        local_path = Path(video_path)
        temp_downloaded_file = None
        output_dir = None
        
        try:
            if is_url:
                temp_dir = Path(tempfile.gettempdir()) / "videodeconstructor_downloads"
                temp_dir.mkdir(parents=True, exist_ok=True)
                local_path = temp_dir / f"temp_{hash(video_url)}.mp4"
                temp_downloaded_file = local_path
                
                headers = {
                    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
                }
                async with httpx.AsyncClient() as client:
                    async with client.stream("GET", video_url, follow_redirects=True, headers=headers) as response:
                        if response.status_code == 200:
                            with open(local_path, "wb") as f:
                                async for chunk in response.aiter_bytes():
                                    f.write(chunk)
                        else:
                            return {"error": f"Failed to download video: {response.status_code}"}

            if not local_path.exists():
                return {"error": f"File not found: {local_path}"}

            # 3. Extract frames
            output_dir = settings.FRAME_DIR / local_path.stem
            frames = self.video_service.extract_key_frames(local_path, output_dir, count=5)
            
            if not frames:
                return {"error": "No frames extracted"}

            # 4. Analyze with MiniMax
            prompt = """
            请仔细分析这一组视频的关键帧截图，并提供以下结构化的信息：
            1. 核心卖点：这个视频的核心吸引力或情绪价值是什么？
            2. 视觉特征：画面的主体内容、人物/动物动作、环境背景、光影和色彩风格。
            3. 创作建议：基于此风格，给出一个全新的 AI 视频创作建议。
            4. 提示词 (Prompt)：请直接给出一整段可以直接用于 Midjourney 或 Kling/Runway 生成类似风格的英文提示词。
            
            请用简洁的 Markdown 格式返回。
            """
            
            analysis = await self.minimax_service.analyze_frames(frames, prompt)
            
            # 5. Save result if video_id and db are provided
            if video_id and db and "error" not in analysis:
                result = AnalysisResult(
                    video_id=video_id,
                    content=json.dumps(analysis, ensure_ascii=False)
                )
                db.add(result)
                db.commit()
                db.refresh(result)
                
            return analysis
            
        except Exception as e:
            logger.error(f"Error during video analysis: {e}")
            raise e
            
        finally:
            # Clean up temporary downloaded video file
            if temp_downloaded_file and temp_downloaded_file.exists():
                try:
                    temp_downloaded_file.unlink()
                    logger.info(f"Cleaned up temporary downloaded video: {temp_downloaded_file}")
                except Exception as e:
                    logger.error(f"Failed to delete temporary video file {temp_downloaded_file}: {e}")
            
            # Clean up extracted key frames
            if output_dir and output_dir.exists():
                try:
                    shutil.rmtree(output_dir)
                    logger.info(f"Cleaned up extracted frames directory: {output_dir}")
                except Exception as e:
                    logger.error(f"Failed to delete extracted frames folder {output_dir}: {e}")
