from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MINIMAX_API_KEY: str
    MINIMAX_GROUP_ID: str
    MINIMAX_API_URL: str = "https://api.minimax.chat/v1/text/chatcompletion_v2"
    MINIMAX_MODEL: str = "Minimax-Text-01"
    TIANAPI_KEY: str = ""
    PARSER_API_URL: str = "https://api.tenapi.cn/v2/video"
    PARSER_API_KEY: str = ""
    PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent.parent
    UPLOAD_DIR: Path = PROJECT_ROOT / "uploads"
    FRAME_DIR: Path = PROJECT_ROOT / "frames"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
