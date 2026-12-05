
from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application runtime settings and environment variable bindings."""

    PROJECT_NAME: str = "TRAPSENSE"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring"
    API_V1_STR: str = "/api/v1"

    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000

    # Admin authentication
    ADMIN_USERNAME: str = ""
    ADMIN_PASSWORD_HASH: str = ""
    SESSION_SECRET: str = ""

    # CORS configuration
    ALLOWED_ORIGINS: Union[str, List[str]] = (
        "http://localhost:3000,http://localhost:5173,"
        "http://127.0.0.1:3000,http://127.0.0.1:5173"
    )

    # Database configuration
    DATABASE_URL: str = "sqlite+aiosqlite:///./trapsense.db"

    # HTTP Decoy Service Configuration
    DECOY_DEFAULT_HOST: str = "127.0.0.1"
    DECOY_DEFAULT_PORT: int = 8080
    DECOY_DEFAULT_NAME: str = "http-decoy-primary"
    DECOY_AUTO_START: bool = False

    # VirtualBox host-only access
    DECOY_LAB_MODE: bool = False
    DECOY_ALLOW_ALL_INTERFACES: bool = False

    @property
    def cors_origins(self) -> List[str]:
        if isinstance(self.ALLOWED_ORIGINS, list):
            return self.ALLOWED_ORIGINS

        if isinstance(self.ALLOWED_ORIGINS, str):
            return [
                origin.strip()
                for origin in self.ALLOWED_ORIGINS.split(",")
                if origin.strip()
            ]

        return []

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
