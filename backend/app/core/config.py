from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional, List
import os 
   
class Settings(BaseSettings):
    PROJECT_NAME: str = "VersionRAG"
    APP_VERSION: str = "1.4.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = Field(default="versionrag-super-secure-production-secret-key-change-in-prod-1234567890")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day for convenience
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    VERIFY_TOKEN_EXPIRE_HOURS: int = 24
    RESET_TOKEN_EXPIRE_HOURS: int = 2

    # SMTP Email (Gmail App Password) 
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_NAME: str = "VersionRAG Platform"
    EMAILS_FROM_EMAIL: Optional[str] = None
    OTP_ENABLED: bool = False
    OTP_EXPIRE_MINUTES: int = 15
    OTP_LENGTH: int = 6


    # Database (Postgres with SQLite automatic fallback)
    DATABASE_URL: str = Field(
        default="sqlite:///./versionrag.db",
        description="SQLAlchemy database connection URL (Postgres or SQLite fallback)"
    )
    SQL_DEBUG: bool = False

    # Redis / Job Queue
    REDIS_URL: Optional[str] = Field(default=None, description="Optional Redis URL for caching & rate limiting")
    
    # Storage
    STORAGE_LOCAL_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "storage_data")
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_EXTENSIONS: List[str] = ["pdf", "md", "markdown", "txt", "html", "htm", "docx", "json", "yaml", "yml"]


    # AI / LLM Providers
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    DEFAULT_EMBEDDING_MODEL: str = "text-embedding-3-small"
    DEFAULT_LLM_MODEL: str = "gpt-4o-mini"
    USE_MOCK_AI_IF_NO_KEY: bool = True

    # Rate Limiting
    RATE_LIMIT_LOGIN_MAX_ATTEMPTS: int = 5
    RATE_LIMIT_LOGIN_WINDOW_SECONDS: int = 60

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    @property
    def is_sqlite(self) -> bool:
        """Return True if currently configured with SQLite."""
        return self.DATABASE_URL.lower().startswith("sqlite")

    @property
    def max_upload_size_bytes(self) -> int:
        """Return maximum allowed upload size in bytes."""
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    def is_extension_allowed(self, ext_or_filename: str) -> bool:
        """Check whether an extension or filename matches ALLOWED_EXTENSIONS case-insensitively."""
        if not ext_or_filename:
            return False
        token = ext_or_filename.strip().lower()
        ext = token.rsplit(".", 1)[-1] if "." in token else token
        return ext in {e.lower() for e in self.ALLOWED_EXTENSIONS}

    @property
    def is_postgres(self) -> bool:
        """Return True if currently configured with PostgreSQL / pgvector."""
        return self.DATABASE_URL.lower().startswith("postgres")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
