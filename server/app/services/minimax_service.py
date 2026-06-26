import base64
import httpx
import asyncio
from pathlib import Path
from server.app.core.config import settings

class MiniMaxService:
    def __init__(self):
        self.api_url = settings.MINIMAX_API_URL
        self.model = settings.MINIMAX_MODEL

    def _encode_image_sync(self, image_path: Path) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    async def analyze_frames(self, frame_paths: list[Path], prompt: str) -> dict:
        messages = [{"role": "user", "content": [{"type": "text", "text": prompt}]}]
        
        # Parallel encoding to speed up
        tasks = [asyncio.to_thread(self._encode_image_sync, path) for path in frame_paths]
        encoded_images = await asyncio.gather(*tasks)

        for base64_image in encoded_images:
            messages[0]["content"].append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}"
                }
            })

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7
        }

        headers = {
            "Authorization": f"Bearer {settings.MINIMAX_API_KEY}",
            "Content-Type": "application/json"
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(self.api_url, json=payload, headers=headers, timeout=60.0)
            response.raise_for_status()
            return response.json()
