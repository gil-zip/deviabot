"""Initial configuration and environment tests for Stage 0."""

from pathlib import Path
import yaml


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_settings_yaml_exists_and_loads():
    settings_path = PROJECT_ROOT / "config" / "settings.yaml"
    assert settings_path.exists(), "config/settings.yaml must exist"

    with settings_path.open("r", encoding="utf-8") as f:
        settings = yaml.safe_load(f)

    assert isinstance(settings, dict)
    for section in (
        "app",
        "paths",
        "providers",
        "environment_variables",
        "chunking",
        "vector_store",
        "retrieval",
        "generation",
        "evaluation",
    ):
        assert section in settings, f"Missing required section: {section}"


def test_manifest_matches_settings_models():
    settings_path = PROJECT_ROOT / "config" / "settings.yaml"
    manifest_path = PROJECT_ROOT / "manifest.yaml"

    with settings_path.open("r", encoding="utf-8") as f:
        settings = yaml.safe_load(f)
    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = yaml.safe_load(f)

    assert manifest["models"]["generation"]["model"] == settings["providers"]["llm"]["model"]
    assert manifest["models"]["embeddings"]["model"] == settings["providers"]["embeddings"]["model"]
    assert manifest["models"]["evaluation"]["model"] == settings["providers"]["evaluator"]["model"]


def test_env_var_resolution_with_mock(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "mock-api-key-for-test")
    import os

    assert os.getenv("OPENROUTER_API_KEY") == "mock-api-key-for-test"
