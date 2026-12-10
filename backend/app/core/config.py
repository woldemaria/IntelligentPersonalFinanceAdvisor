
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application configuration.

    Settings are loaded from environment variables and the .env file.
    Environment variables take precedence over values in .env.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        validate_default=True,
    )

    # Application
    APP_NAME: str = "Intelligent Personal Finance Advisor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: Literal[
        "development", "testing", "production"
    ] = "development"

    # Database
    DATABASE_URL: str = "sqlite:///./finance_advisor.db"

    # Gemini AI
    GEMINI_API_KEY: SecretStr = SecretStr("")
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Authentication and security
    SECRET_KEY: SecretStr = SecretStr("")
    JWT_SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, gt=0)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, gt=0)

    # Frontend
    FRONTEND_URL: str = "http://localhost:5173"

    # Financial defaults
    DEFAULT_CURRENCY: str = "ETB"
    DEFAULT_LANGUAGE: str = "en"

    @field_validator("APP_NAME", "APP_VERSION", "GEMINI_MODEL")
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "This configuration value cannot be empty."
            )

        return value

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("DATABASE_URL cannot be empty.")

        return value

    @field_validator("ALGORITHM")
    @classmethod
    def validate_algorithm(cls, value: str) -> str:
        if value != "HS256":
            raise ValueError(
                "This application currently supports HS256 for JWT signing."
            )

        return value

    @field_validator("DEFAULT_CURRENCY")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        value = value.strip().upper()

        if len(value) != 3 or not value.isalpha():
            raise ValueError(
                "DEFAULT_CURRENCY must be a three-letter currency code."
            )

        return value

    @field_validator("DEFAULT_LANGUAGE")
    @classmethod
    def validate_language(cls, value: str) -> str:
        value = value.strip().lower()

        if not value:
            raise ValueError(
                "DEFAULT_LANGUAGE cannot be empty."
            )

        return value

    @property
    def gemini_api_key_value(self) -> str:
        """Return the Gemini API key when needed."""
        return self.GEMINI_API_KEY.get_secret_value()

    @property
    def secret_key_value(self) -> str:
        """Return the configured JWT signing secret."""
        configured_secret = self.SECRET_KEY.get_secret_value()

        return configured_secret or self.JWT_SECRET_KEY

    def validate_production_security(self) -> None:
        """Reject insecure production configuration."""

        if self.ENVIRONMENT == "production":
            if len(self.JWT_SECRET_KEY.strip()) < 32:
                raise ValueError(
                    "Production JWT_SECRET_KEY must contain at least 32 characters."
                )

            if self.DEBUG:
                raise ValueError(
                    "DEBUG must be False in production."
                )

            if not self.FRONTEND_URL.startswith("https://"):
                raise ValueError(
                    "Production FRONTEND_URL must use HTTPS."
                )

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return one cached settings instance."""
    return Settings()


settings = get_settings()

