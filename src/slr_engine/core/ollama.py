"""Ollama model and runtime identity shared by all workflow stages."""

import httpx

from slr_engine.core.endpoints import ollama_base


def model_identity(model: str) -> str:
    model = model.strip()
    canonical = model if ":" in model.rsplit("/", 1)[-1] else model + ":latest"
    response = httpx.get(ollama_base() + "/api/tags", timeout=15)
    response.raise_for_status()
    for item in response.json().get("models", []):
        if model in (item.get("name"), item.get("model")) or canonical in (item.get("name"), item.get("model")):
            return item.get("digest") or ""
    raise ValueError("Không tìm thấy model Ollama đã chọn.")


def ollama_version() -> str:
    response = httpx.get(ollama_base() + "/api/version", timeout=15)
    response.raise_for_status()
    version = response.json().get("version")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("Không xác định được phiên bản Ollama.")
    return version.strip()
