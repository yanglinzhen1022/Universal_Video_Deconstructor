import requests
import json
from server.app.core.config import settings

response = requests.get("https://apis.tianapi.com/douyinhot/index", params={"key": settings.TIANAPI_KEY})
print(json.dumps(response.json(), indent=2, ensure_ascii=False))
