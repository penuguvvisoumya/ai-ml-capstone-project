from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


# Load a local .env file when running from the project root. Environment variables
# already present in the process take precedence over .env values.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    """Runtime settings. Secrets are read only from environment variables."""

    app_name: str = "AI Test Case Generator"
    app_version: str = "1.0.1"
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-20b"
    groq_base_url: str = "https://api.groq.com/openai/v1/chat/completions"
    groq_timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> "Settings":
        timeout_raw = os.getenv("GROQ_TIMEOUT_SECONDS", "30")
        try:
            timeout = float(timeout_raw)
        except ValueError as exc:
            raise ValueError("GROQ_TIMEOUT_SECONDS must be a number") from exc
        if timeout <= 0 or timeout > 120:
            raise ValueError("GROQ_TIMEOUT_SECONDS must be greater than 0 and at most 120")

        model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
        base_url = os.getenv(
            "GROQ_BASE_URL", "https://api.groq.com/openai/v1/chat/completions"
        ).strip()
        if not model:
            raise ValueError("GROQ_MODEL cannot be empty")
        if not base_url.startswith("https://"):
            raise ValueError("GROQ_BASE_URL must use HTTPS")

        return cls(
            groq_api_key=os.getenv("GROQ_API_KEY") or None,
            groq_model=model,
            groq_base_url=base_url,
            groq_timeout_seconds=timeout,
        )
