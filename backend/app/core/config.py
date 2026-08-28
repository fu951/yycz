"""应用配置：从环境变量加载，提供 .env.example 模板。"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore", frozen=True)

    # 数据库（本地 SQLite）
    DATABASE_URL: str = "sqlite:///local.db"

    # JWT
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h，首版简化
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    # 应用
    APP_NAME: str = "游愿 · 智慧文旅共识平台"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
