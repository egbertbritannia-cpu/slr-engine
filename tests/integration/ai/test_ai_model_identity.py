"""Ollama's default tag is accepted without weakening explicit versions."""

import pytest
from slr_engine.core import ollama


def test_default_tag_resolves_and_explicit_tag_stays_exact(monkeypatch):
    class Response:
        def raise_for_status(self):
            pass
        def json(self):
            return {"models": [{"name": "nomic-embed-text:latest", "digest": "digest"}]}
    monkeypatch.setattr(ollama, "ollama_base", lambda: "http://127.0.0.1:12345")
    monkeypatch.setattr(ollama.httpx, "get", lambda *args, **kwargs: Response())
    assert ollama.model_identity("nomic-embed-text") == "digest"
    assert ollama.model_identity("nomic-embed-text:latest") == "digest"
    with pytest.raises(ValueError):
        ollama.model_identity("nomic-embed-text:other")
