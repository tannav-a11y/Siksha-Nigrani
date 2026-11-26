"""
Shiksha Nigrani - Core Settings & Configuration
Typed settings via Pydantic Settings.
"""
import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "shiksha_nigrani.db").replace("\\", "/")
DEFAULT_PRIVATE_STORAGE = os.path.join(BASE_DIR, "storage", "private_evidence")
DEFAULT_PUBLIC_STORAGE = os.path.join(BASE_DIR, "storage", "public_derivatives")


class Settings(BaseSettings):
    PROJECT_NAME: str = "Shiksha Nigrani"
    PROJECT_TAGLINE: str = "Every Issue. Every Authority. Every Action. Accountable."
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"  # development, staging, production
    DEBUG: bool = True

    # Database Configuration
    DATABASE_URL: str = Field(
        default=f"sqlite:///{DEFAULT_DB_PATH}",
        description="PostgreSQL / SQLite database connection URL"
    )
    POSTGRES_ASYNC_URL: str = Field(
        default="",
        description="Async connection URL if using async engine"
    )

    # Security & Tokens
    SECRET_KEY: str = Field(
        default="development-insecure-secret-key-change-in-production-sn2026",
        description="Cryptographic secret key for signing JWTs and sessions"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days session
    ARGON2_TIME_COST: int = 2
    ARGON2_MEMORY_COST: int = 19456
    ARGON2_PARALLELISM: int = 1

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Storage Paths (Private Vault vs Redacted Public Derivatives)
    STORAGE_BACKEND: str = "local"  # local, s3
    PRIVATE_STORAGE_DIR: str = DEFAULT_PRIVATE_STORAGE
    PUBLIC_STORAGE_DIR: str = DEFAULT_PUBLIC_STORAGE
    MAX_UPLOAD_SIZE_MB: int = 25
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    ALLOWED_DOC_TYPES: List[str] = ["application/pdf"]

    # Patna Pilot Configuration
    PILOT_STATE: str = "Bihar"
    PILOT_STATE_CODE: str = "BR"
    PILOT_DISTRICT: str = "Patna"
    PILOT_MONTHLY_BUDGET_INR: float = 3000.00
    PILOT_VOLUNTEER_MONTHLY_STIPEND_INR: float = 1000.00
    MAX_ADVANCE_FUNDING_MONTHS: int = 2  # Max 2 months advance target

    # External Gateway Configurations
    SMS_PROVIDER: str = "mock"  # mock, msg91, fast2sms
    PAYMENT_GATEWAY_PROVIDER: str = "sandbox"  # sandbox, razorpay, cashfree
    PAYMENT_GATEWAY_KEY: str = "rzp_test_mock_key"
    PAYMENT_GATEWAY_SECRET: str = "mock_secret_key"
    BIHAR_SAHYOG_BASE_URL: str = "https://sahyog.bihar.gov.in/Sahyog/Default.aspx"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
