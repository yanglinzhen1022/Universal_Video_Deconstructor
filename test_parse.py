import asyncio
from server.app.services.parser_service import ParserService

async def main():
    service = ParserService()
    # Mocking a Douyin share text
    text = "这猫太搞笑了 https://v.douyin.com/ie6w9n/ 复制此链接，打开Douyin搜索，直接观看视频！"
    try:
        url = await service.resolve_video_url(text)
        print(f"Resolved URL: {url}")
    except Exception as e:
        print(f"Error: {e}")

asyncio.run(main())
