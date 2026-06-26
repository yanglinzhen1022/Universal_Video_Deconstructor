import asyncio
import httpx
from server.app.core.config import settings

async def main():
    async with httpx.AsyncClient() as client:
        # urlencoded payload
        data = {"key": settings.TIANAPI_KEY, "url": "https://v.douyin.com/ie6w9n/"}
        response = await client.post("https://apis.tianapi.com/videoparse/index", data=data)
        print("videoparse/index:", response.status_code, response.text)
        
        response = await client.post("https://apis.tianapi.com/video/index", data=data)
        print("video/index:", response.status_code, response.text)
        
        response = await client.post("https://apis.tianapi.com/shortvideo/index", data=data)
        print("shortvideo/index:", response.status_code, response.text)
        
        response = await client.post("https://apis.tianapi.com/tiktok/index", data=data)
        print("tiktok/index:", response.status_code, response.text)

        response = await client.post("https://apis.tianapi.com/douyinvod/index", data=data)
        print("douyinvod/index:", response.status_code, response.text)

asyncio.run(main())
