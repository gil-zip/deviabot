"""Centralized configuration loader and validator for DevIABot."""

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
import yaml

from deviabot.core.exceptions import ConfigurationError

REQUIRED_SECTIONS = (
    "app",
    "ui",
    "paths",
    "providers",
    "environment_variables",
    "chunking",
    "vector_store",
    "retrieval",
    "generation",
    "logging",
)


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent.parent.parent


def load_settings(
    config_path: Path | str | None = None,
    env_path: Path | str | None = None,
) -> dict[str, Any]:
    """Load and validate application settings from YAML and environment."""
    root = get_project_root()
    resolved_env = Path(env_path) if env_path else root / ".env"
    if resolved_env.exists():
        load_dotenv(dotenv_path=resolved_env, override=False)

    resolved_config = Path(config_path) if config_path else root / "config" / "settings.yaml"
    if not resolved_config.exists():
        raise ConfigurationError(f"Configuration file not found: {resolved_config}")

    try:
        with resolved_config.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        raise ConfigurationError(f"Invalid YAML in configuration file: {exc}") from exc

    if not isinstance(data, dict):
        raise ConfigurationError("Configuration root must be a YAML mapping.")

    missing = [section for section in REQUIRED_SECTIONS if section not in data]
    if missing:
        raise ConfigurationError(
            f"Missing required configuration sections: {', '.join(missing)}"
        )

    return data


def get_api_key(settings: dict[str, Any], key_name: str = "openrouter_api_key") -> str:
    """Resolve an API key from environment variables without logging its value."""
    env_var = settings.get("environment_variables", {}).get(key_name)
    if not env_var:
        raise ConfigurationError(f"Environment variable mapping not found for '{key_name}'.")

    value = os.getenv(env_var, "").strip()
    if not value:
        raise ConfigurationError(
            f"Required environment variable '{env_var}' is not set or is empty."
        )
    return value
