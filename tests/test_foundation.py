"""Unit tests for Stage 1 foundation modules."""

import logging
from pathlib import Path
import pytest

from deviabot.core.config import get_api_key, load_settings
from deviabot.core.exceptions import ConfigurationError
from deviabot.core.logging import setup_logging
from deviabot.core.models import GenerationResponse
from deviabot.generation.providers import EmbeddingProvider, LLMProvider


def test_load_settings_valid():
    settings = load_settings()
    assert settings["app"]["name"] == "DevIABot"
    assert "providers" in settings


def test_load_settings_missing_file(tmp_path: Path):
    with pytest.raises(ConfigurationError, match="Configuration file not found"):
        load_settings(config_path=tmp_path / "missing.yaml")


def test_load_settings_missing_section(tmp_path: Path):
    bad_cfg = tmp_path / "bad.yaml"
    bad_cfg.write_text("app:\n  name: DevIABot\n", encoding="utf-8")
    with pytest.raises(ConfigurationError, match="Missing required configuration sections"):
        load_settings(config_path=bad_cfg)


def test_get_api_key_with_mock(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-mock-12345")
    settings = load_settings()
    assert get_api_key(settings) == "sk-or-mock-12345"


def test_get_api_key_missing(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    settings = load_settings(env_path=tmp_path / ".env")
    with pytest.raises(ConfigurationError, match="OPENROUTER_API_KEY"):
        get_api_key(settings)


def test_logging_redacts_api_key(monkeypatch, tmp_path: Path):
    secret = "sk-or-secret-value-999"
    other_secret = "other-provider-key-777"
    monkeypatch.setenv("OPENROUTER_API_KEY", secret)
    monkeypatch.setenv("CUSTOM_PROVIDER_KEY", other_secret)

    logger = setup_logging(
        {"level": "INFO", "log_to_console": False, "log_to_file": True, "directory": str(tmp_path)},
        logger_name="deviabot_test_redact",
        secret_env_vars=("OPENROUTER_API_KEY", "CUSTOM_PROVIDER_KEY"),
    )
    logger.info("Connecting with keys %s and %s", secret, other_secret)
    for handler in logger.handlers:
        handler.close()

    log_content = (tmp_path / "deviabot.log").read_text(encoding="utf-8")
    assert secret not in log_content
    assert other_secret not in log_content
    assert log_content.count("***REDACTED***") == 2


def test_provider_interfaces_mock():
    class MockLLM(LLMProvider):
        def generate(self, messages, temperature=None, max_tokens=None, **kwargs):
            return GenerationResponse(content="ok", model="mock", provider="mock")

    class MockEmbeddings(EmbeddingProvider):
        def embed_texts(self, texts):
            return [[0.1, 0.2] for _ in texts]

    llm = MockLLM()
    emb = MockEmbeddings()
    assert llm.generate([{"role": "user", "content": "hi"}]).content == "ok"
    assert emb.embed_query("hi") == [0.1, 0.2]
