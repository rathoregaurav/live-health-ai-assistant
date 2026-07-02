"""Application configuration using Pydantic Settings (M1, M0)."""

from pydantic_settings import BaseSettings
from pathlib import Path
import os


class Settings(BaseSettings):
    """Centralized configuration. All env vars loaded via .env (M0)."""

    # Groq (free LLM API)
    groq_api_key: str = ""
    llm_model: str = "mixtral-8x7b-32768"

    # App
    app_name: str = "HealthAI Assistant"
    debug: bool = True
    log_level: str = "INFO"

    # LLM Parameters
    max_tokens: int = 4096
    temperature: float = 0.3

    # Paths
    db_path: str = "data/healthai.db"
    vector_db_path: str = "data/faiss_index"
    cache_dir: str = "data/cache"
    seed_data_path: str = "app/seed_data/medical_knowledge.py"

    # Security
    max_input_length: int = 2000
    rate_limit_per_minute: int = 30

    # Agent
    max_agent_iterations: int = 10
    agent_timeout_seconds: int = 60

    # Observability
    enable_tracing: bool = True
    cost_per_1k_input_tokens: float = 0.0002  # Groq Mixtral approximate
    cost_per_1k_output_tokens: float = 0.0002

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def has_groq_key(self) -> bool:
        return bool(self.groq_api_key) and self.groq_api_key != "gsk_your_groq_api_key_here"

    def ensure_dirs(self):
        """Create all required directories (M0 - project structure)."""
        for path in [Path(self.db_path).parent, self.vector_db_path, self.cache_dir]:
            Path(path).mkdir(parents=True, exist_ok=True)


settings = Settings()