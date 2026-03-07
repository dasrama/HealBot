from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GEMINI_API_TOKEN: str
    DISCORD_BOT_TOKEN: str

    # Redis: either provide REDIS_URL or host/port
    REDIS_URL: Optional[str] = None
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # Discord OAuth2
    DISCORD_CLIENT_ID: Optional[str] = None
    DISCORD_CLIENT_SECRET: Optional[str] = None
    OAUTH_REDIRECT_URI: Optional[str] = None
    APP_BASE_URL: Optional[str] = None

    # JWT configuration
    JWT_SECRET: Optional[str] = None
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_TTL_SECONDS: int = 3600
    REFRESH_TOKEN_TTL_SECONDS: int = 2592000
    SESSION_TTL_SECONDS: int = 3600

    # Rate limits
    RATE_LIMIT_USER_PER_MIN: int = 60
    RATE_LIMIT_GUILD_PER_MIN: int = 1000

    class Config:
        env_file = ".env"


settings = Settings()