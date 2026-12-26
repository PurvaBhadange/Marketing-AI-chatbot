import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
ENV_PATH = REPO_ROOT / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH) if ENV_PATH.exists() else ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Core Security
    APP_SECRET_KEY: str = "default_secret_key_change_in_production"
    APP_ENV: str = "development"
    APP_PORT: int = 8000
    APP_HOST: str = "127.0.0.1"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    # LLM Provider ("hf" = Hugging Face Inference Router, "ollama" = local Ollama)
    LLM_PROVIDER: str = "hf"
    HF_API_URL: str = "https://router.huggingface.co/v1/chat/completions"
    HF_MODEL: str = "meta-llama/Llama-3.2-1B-Instruct"
    HF_TOKEN: str = ""
    HF_TIMEOUT_SECONDS: float = 30.0

    # Ollama LLM (used when LLM_PROVIDER=ollama)
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "llama3.2:1b"
    OLLAMA_FALLBACK_MODEL: str = "llama3.2:3b"
    OLLAMA_TIMEOUT_SECONDS: float = 60.0
    OLLAMA_NUM_THREAD: int | None = None

    # PostgreSQL Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "chatbot_db"
    DB_USER: str = "chatbot_user"
    DB_PASSWORD: str = ""

    # Vector Storage & Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    CHROMA_PERSIST_DIRECTORY: str = "./knowledge/chroma_db"
    RETRIEVAL_TOP_K: int = 4

    @property
    def chroma_persist_path(self) -> str:
        """Resolve CHROMA_PERSIST_DIRECTORY relative to REPO_ROOT if relative."""
        p = Path(self.CHROMA_PERSIST_DIRECTORY)
        if not p.is_absolute():
            return str((REPO_ROOT / p).resolve())
        return str(p.resolve())

    # Rate Limiting & Validation
    RATE_LIMIT_PER_MINUTE: int = 30
    MAX_INPUT_CHAR_LENGTH: int = 1000

    # Product URLs & Destination Links
    CJN_URL: str = "https://cjnnow.com/"
    CJN_SIGNUP_URL: str = "https://cjnnow.com/candidate-register"
    CJN_PORTAL_CANDIDATE: str = "https://cjnnow.com/candidate-login"
    CJN_PORTAL_DEMO: str = "https://cjnnow.com/for-employers"
    CJN_PORTAL_PARTNERSHIP: str = "https://cjnnow.com/for-colleges"
    CJN_PORTAL_BRAND: str = "https://cjnnow.com/advertiser-register"
    CJN_PORTAL_JOIN: str = "https://cjnnow.com/candidate-register"
    CJN_PORTAL_SUPPORT: str = "https://cjnnow.com/contact"
    CJN_PORTAL_ALL: str = "https://cjnnow.com/"
    CJN_PORTAL_COLLEGE: str = "https://cjnnow.com/school-admin-login"
    CJN_PORTAL_EMPLOYER: str = "https://cjnnow.com/employer-login"
    CJN_PORTAL_ALUMNI: str = "https://cjnnow.com/alumni-login"
    CJN_PORTAL_GROUP: str = "https://cjnnow.com/group-admin-login"
    CJN_PORTAL_ADVERTISER: str = "https://cjnnow.com/advertiser-login"
    CJN_TV_URL: str = "https://cjnnow.com/live"
    CJN_APP_URL: str = ""
    CJN_COLLEGE_URL: str = ""
    CJN_EMPLOYER_URL: str = ""
    CJNNOW_URL: str = "https://cjnnow.com/"  # backward compat alias
    UTM_SOURCE: str = "chatbot"
    UTM_MEDIUM: str = "widget"
    UTM_CAMPAIGN: str = "default"

    # Admin Portal Credentials (disabled if unset)
    ADMIN_USER: str | None = None
    ADMIN_PASSWORD: str | None = None

    # Privacy & Consent
    # Official CJN Leads API (DEV / TEST only; default DEV)
    CJN_LEADS_ENV: str = "DEV"
    CJN_LEADS_API_URL: str | None = None

    CONSENT_VERSION: str = "v1.0-2026"
    DATA_RETENTION_DAYS: int = 90

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    def get_database_url(self) -> URL:
        """
        Dynamically constructs the database URL using sqlalchemy.engine.URL.create.
        Handles special characters (e.g. '@', ':', '/') in the password safely.
        """
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )

    def get_sync_database_url(self) -> URL:
        """
        Constructs sync URL for Alembic migrations using psycopg or psycopg2.
        """
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )

settings = Settings()
