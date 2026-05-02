"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "AI SEO Agent SaaS"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # Redis
    REDIS_URL: Optional[str] = None

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]

    # Logging
    LOG_LEVEL: str = "INFO"

    # Google APIs
    GOOGLE_CREDENTIALS_PATH: Optional[str] = None
    GOOGLE_CREDENTIALS_JSON: Optional[str] = None
    GOOGLE_SEARCH_CONSOLE_SITE_URL: Optional[str] = None

    # API Caching
    CACHE_TTL_RANKING_DATA: int = 3600  # 1 hour
    CACHE_TTL_TRAFFIC_DATA: int = 21600  # 6 hours
    CACHE_TTL_CAMPAIGN_DATA: int = 86400  # 24 hours

    # Retry Configuration
    MAX_RETRIES: int = 5
    INITIAL_RETRY_DELAY: float = 1.0  # seconds
    MAX_RETRY_DELAY: float = 16.0  # seconds

    # LLM Configuration
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LLM_DEFAULT_MODEL: str = "gpt-4"
    LLM_FALLBACK_MODELS: list = ["gpt-4", "claude-3-opus-20240229", "gpt-3.5-turbo"]
    LLM_CACHE_TTL: int = 86400  # 24 hours
    LLM_MAX_TOKENS: int = 4096
    LLM_TEMPERATURE: float = 0.7
    LLM_COST_THRESHOLD: Optional[float] = None  # Optional cost limit per request

    # Storage Configuration
    STORAGE_TYPE: str = "r2"  # Options: r2, s3, local
    R2_ACCOUNT_ID: Optional[str] = None
    R2_ACCESS_KEY_ID: Optional[str] = None
    R2_SECRET_ACCESS_KEY: Optional[str] = None
    R2_BUCKET_NAME: str = "aiseo"
    R2_ENDPOINT: Optional[str] = None
    R2_CUSTOM_DOMAIN: Optional[str] = None
    R2_REGION: str = "auto"
    
    # R2 Storage Paths
    R2_CONTENT_PATH: str = "content/"
    R2_ANALYTICS_PATH: str = "analytics/"
    R2_TEMPLATES_PATH: str = "templates/"
    R2_VARIATIONS_PATH: str = "content/variations/"
    R2_REPORTS_PATH: str = "reports/"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
