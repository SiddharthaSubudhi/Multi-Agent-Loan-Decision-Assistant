import os

from config import Config


def test_gemini_provider_validation(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("DB_PASSWORD", "test-password")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    assert Config.validate() is None
