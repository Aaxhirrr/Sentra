from pathlib import Path
from functools import lru_cache
from pydantic import BaseModel


class Settings(BaseModel):
    data_root: Path = Path(__file__).resolve().parents[3] / 'WidgetCo_Handouts'
    artifact_cache: Path = Path(__file__).resolve().parents[3] / 'server_cache'
    enable_osint_lookup: bool = False
    timezone: str = 'UTC'

    class Config:
        arbitrary_types_allowed = True


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.artifact_cache.mkdir(exist_ok=True)
    return settings
