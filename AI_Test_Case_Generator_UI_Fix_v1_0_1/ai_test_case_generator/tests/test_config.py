import pytest

from app.core.config import Settings


def test_settings_read_groq_configuration_from_environment(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "local-test-key")
    monkeypatch.setenv("GROQ_MODEL", "openai/gpt-oss-20b")
    monkeypatch.setenv("GROQ_TIMEOUT_SECONDS", "45")
    settings = Settings.from_env()
    assert settings.groq_api_key == "local-test-key"
    assert settings.groq_model == "openai/gpt-oss-20b"
    assert settings.groq_timeout_seconds == 45.0


def test_settings_reject_non_https_groq_endpoint(monkeypatch):
    monkeypatch.setenv("GROQ_BASE_URL", "http://example.com/chat")
    with pytest.raises(ValueError, match="HTTPS"):
        Settings.from_env()


def test_settings_reject_invalid_timeout(monkeypatch):
    monkeypatch.setenv("GROQ_TIMEOUT_SECONDS", "-1")
    with pytest.raises(ValueError, match="greater than 0 and at most 120"):
        Settings.from_env()
