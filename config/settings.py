"""Application configuration and settings for NoveltyScout."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load .env if present
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseModel):
    """Central configuration class."""

    # Project Information
    PROJECT_NAME: str = "NoveltyScout"
    VERSION: str = "1.0.0"
    BASE_DIR: Path = BASE_DIR

    # API Keys
    GEMINI_API_KEY: Optional[str] = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))
    TAVILY_API_KEY: Optional[str] = Field(default_factory=lambda: os.getenv("TAVILY_API_KEY"))
    GITHUB_TOKEN: Optional[str] = Field(default_factory=lambda: os.getenv("GITHUB_TOKEN"))

    # Models
    DEFAULT_MODEL: str = Field(default_factory=lambda: os.getenv("DEFAULT_MODEL", "gemini-2.5-flash"))
    CRITIC_MODEL: str = Field(default_factory=lambda: os.getenv("CRITIC_MODEL", "gemini-2.5-flash"))

    # Modes
    DEMO_MODE: bool = Field(
        default_factory=lambda: os.getenv("DEMO_MODE", "false").lower() in ("true", "1", "yes")
    )

    # Database
    DATABASE_PATH: Path = Field(
        default_factory=lambda: BASE_DIR / os.getenv("DATABASE_PATH", "data/novelty_scout.db")
    )

    # Agent Limits
    MAX_ROUNDS_PER_CLAIM: int = Field(
        default_factory=lambda: int(os.getenv("MAX_RESEARCH_ROUNDS_PER_CLAIM", "3"))
    )
    GLOBAL_TOOL_BUDGET: int = Field(
        default_factory=lambda: int(os.getenv("GLOBAL_TOOL_BUDGET", "15"))
    )
    EXECUTION_TIMEOUT_SECONDS: int = Field(
        default_factory=lambda: int(os.getenv("EXECUTION_TIMEOUT_SECONDS", "120"))
    )

    def is_gemini_available(self) -> bool:
        """Check if a Gemini API key is configured."""
        return bool(self.GEMINI_API_KEY and self.GEMINI_API_KEY.strip() and not self.GEMINI_API_KEY.startswith("your_"))

    def is_tavily_available(self) -> bool:
        """Check if a Tavily API key is configured."""
        return bool(self.TAVILY_API_KEY and self.TAVILY_API_KEY.strip() and not self.TAVILY_API_KEY.startswith("your_"))


# Global singleton settings instance
settings = Settings()
