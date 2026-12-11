from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

#__file__ is the current file path parent[2] represent going 3 level up 0 level is the current level
ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BACKEND_DIR / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  #Ignore extra env vars not defined in this class
    )

    groq_model: str = "openai/gpt-oss-20b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_history_tokens: int = 4500

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    max_upload_bytes: int = 10 * 1024 * 1024
    supported_upload_extensions: set[str] = {".pdf", ".doc", ".docx", ".txt", ".md"}

    data_dir: Path = DATA_DIR
    database_path: Path = DATA_DIR / "chatBoat.db"
    faiss_dir: Path = DATA_DIR / "faiss_indexes"

    zapier_mcp_url: str | None = Field(default=None, alias="connection_URL")
    zapier_bearer: str | None = Field(default=None, alias="Authorizatoin_header")
    zapier_allowed_tools: list[str] = [
        "inspect_zapier_actions",
        "discover_zapier_actions",
        "enable_zapier_action",
        "execute_zapier_write_action",
    ]


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
settings.faiss_dir.mkdir(parents=True, exist_ok=True)
