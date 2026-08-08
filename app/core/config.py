"""Application configuration."""

from functools import lru_cache
from urllib.parse import urlparse

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = Field(default="ai-video-intelligence")
    app_env: str = Field(default="development")
    app_debug: bool = Field(default=False)
    app_host: str = Field(default="0.0.0.0")
    app_port: int = Field(default=8000)
    secret_key: str = Field(default="change-me")
    access_token_expire_minutes: int = Field(default=60)
    database_url: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/videointel")
    redis_url: str = Field(default="redis://localhost:6379/0")
    storage_root: str = Field(default="./data/uploads")
    frontend_origin: str = Field(default="http://localhost:5173")
    jwt_algorithm: str = Field(default="HS256")
    upload_max_mb: int = Field(default=2048)
    frame_interval_seconds: int = Field(default=2)
    processing_batch_size: int = Field(default=8)
    yolo_model_name: str = Field(default="yolo11n.pt")
    clip_model_name: str = Field(default="openai/clip-vit-base-patch32")
    vlm_model_name: str = Field(default="Qwen/Qwen2.5-VL-7B-Instruct")
    whisper_model_name: str = Field(default="base")
    videomae_model_name: str = Field(default="MCG-NJU/videomae-base")
    faiss_index_path: str = Field(default="./data/index/faiss.index")
    model_cache_dir: str = Field(default="./data/models")

    @property
    def frontend_origins(self) -> list[str]:
        """Return allowed frontend origins for local and loopback access."""
        parsed = urlparse(self.frontend_origin)
        origins = [self.frontend_origin]
        if parsed.hostname == "localhost":
            origins.append(self.frontend_origin.replace("localhost", "127.0.0.1"))
        elif parsed.hostname == "127.0.0.1":
            origins.append(self.frontend_origin.replace("127.0.0.1", "localhost"))
        return list(dict.fromkeys(origins))


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()


settings = get_settings()
