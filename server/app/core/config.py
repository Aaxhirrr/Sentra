from pathlib import Path
from functools import lru_cache
from pydantic import BaseModel
import os


class Settings(BaseModel):
    data_root: Path = Path(__file__).resolve().parents[3] / 'WidgetCo_Handouts'
    artifact_cache: Path = Path(__file__).resolve().parents[3] / 'server_cache'
    enable_osint_lookup: bool = False
    timezone: str = 'UTC'
    gemini_api_key: str = os.getenv('GEMINI_API_KEY', '')
    gemini_model: str = os.getenv('GEMINI_MODEL', 'gemini-1.5-pro-latest')

    class Config:
        arbitrary_types_allowed = True


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.artifact_cache.mkdir(exist_ok=True)
    return settings

