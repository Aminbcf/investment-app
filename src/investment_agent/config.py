"""Centralized configuration for the Personal Investment Agent."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class AppSettings(BaseSettings):
    """Application settings loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM configuration
    default_llm_provider: Literal["gemini", "openrouter"] = "gemini"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"
    gemini_embedding_model: str = "gemini-embedding-001"

    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-4o-mini"
    openrouter_site_url: str = "http://localhost:8000"
    openrouter_app_name: str = "PersonalInvestmentAgent"

    # Search providers (optional - zero-key fallback always available)
    serper_api_key: str = ""
    google_cse_api_key: str = ""
    google_cse_id: str = ""

    # Notification channels
    discord_webhook_url: str = ""
    slack_webhook_url: str = ""

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_to_email: str = ""
    smtp_use_tls: bool = True

    enable_desktop_notifications: bool = True

    # Agent & scheduler runtime settings
    rss_poll_interval_minutes: int = Field(default=30, ge=1, le=1440)
    auto_start_scheduler: bool = True
    min_impact_notify_threshold: float = Field(default=0.55, ge=0.0, le=1.0)
    base_currency: str = "EUR"
    country_profile: str = "FR"
    data_dir: Path = PROJECT_ROOT / "data" / "runtime"
    host: str = "127.0.0.1"
    port: int = 8000

    def ensure_dirs(self) -> Path:
        """Ensure runtime data directories exist and return the root data path."""
        resolved = self.data_dir if self.data_dir.is_absolute() else (PROJECT_ROOT / self.data_dir)
        resolved.mkdir(parents=True, exist_ok=True)
        (resolved / "vector_db").mkdir(parents=True, exist_ok=True)
        return resolved

    @property
    def sqlite_path(self) -> Path:
        return self.ensure_dirs() / "investment_agent.db"

    @property
    def vector_db_path(self) -> Path:
        return self.ensure_dirs() / "vector_db"

    @property
    def overrides_path(self) -> Path:
        return self.ensure_dirs() / "runtime_settings.json"

    def load_with_overrides(self) -> "AppSettings":
        """Merge persisted UI runtime settings on top of `.env` values."""
        if not self.overrides_path.exists():
            return self
        try:
            overrides: dict[str, Any] = json.loads(
                self.overrides_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError):
            return self
        merged = self.model_dump()
        for key, value in overrides.items():
            if key in merged and value is not None:
                # Don't overwrite a non-empty .env API key with an empty override
                if key.endswith("_api_key") or key.endswith("_password") or key.endswith("_webhook_url"):
                    if value == "":
                        continue
                merged[key] = value
        return AppSettings.model_validate(merged)

    def save_overrides(self, updates: dict[str, Any]) -> "AppSettings":
        """Persist runtime settings edited via the Web Dashboard."""
        existing: dict[str, Any] = {}
        if self.overrides_path.exists():
            try:
                existing = json.loads(self.overrides_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                existing = {}
        valid_fields = set(AppSettings.model_fields.keys())
        for key, val in updates.items():
            if key in valid_fields and val is not None:
                if isinstance(val, Path):
                    existing[key] = str(val)
                else:
                    existing[key] = val
        self.overrides_path.write_text(
            json.dumps(existing, indent=2), encoding="utf-8"
        )
        return self.load_with_overrides()

    def masked_dict(self) -> dict[str, Any]:
        """Return safe dictionary with secrets masked for frontend display."""
        raw = self.model_dump(mode="json")
        secret_fields = {
            "gemini_api_key",
            "openrouter_api_key",
            "serper_api_key",
            "google_cse_api_key",
            "smtp_password",
            "discord_webhook_url",
            "slack_webhook_url",
        }
        result: dict[str, Any] = {}
        for k, v in raw.items():
            if k in secret_fields:
                s = str(v or "")
                result[f"{k}_configured"] = bool(s.strip())
                if len(s) > 8:
                    result[k] = f"{s[:4]}...{s[-4:]}"
                elif s:
                    result[k] = "****"
                else:
                    result[k] = ""
            else:
                result[k] = v
        return result


def get_settings() -> AppSettings:
    """Load current application settings including saved UI overrides."""
    return AppSettings().load_with_overrides()
