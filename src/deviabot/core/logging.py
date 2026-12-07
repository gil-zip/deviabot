"""Centralized logging configuration with secret redaction."""

import logging
import os
from pathlib import Path
from typing import Any


class SecretRedactionFilter(logging.Filter):
    """Mask known API keys if they appear in log records."""

    def __init__(self, env_vars: tuple[str, ...] = ("OPENROUTER_API_KEY",)) -> None:
        super().__init__()
        self._env_vars = env_vars

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for var in self._env_vars:
            secret = os.getenv(var, "").strip()
            if secret and secret in message:
                message = message.replace(secret, "***REDACTED***")
        record.msg = message
        record.args = ()
        return True


def setup_logging(
    logging_config: dict[str, Any] | None = None,
    logger_name: str = "deviabot",
    secret_env_vars: tuple[str, ...] | list[str] | None = None,
) -> logging.Logger:
    """Configure and return the application logger."""
    cfg = logging_config or {}
    level_name = str(cfg.get("level", "INFO")).upper()
    level = getattr(logging, level_name, logging.INFO)

    logger = logging.getLogger(logger_name)
    logger.setLevel(level)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    vars_to_redact = tuple(secret_env_vars) if secret_env_vars else ("OPENROUTER_API_KEY",)
    redactor = SecretRedactionFilter(env_vars=vars_to_redact)

    if cfg.get("log_to_console", True):
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        console_handler.addFilter(redactor)
        logger.addHandler(console_handler)

    if cfg.get("log_to_file", False):
        log_dir = Path(cfg.get("directory", "logs"))
        log_dir.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_dir / "deviabot.log", encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        file_handler.addFilter(redactor)
        logger.addHandler(file_handler)

    return logger
