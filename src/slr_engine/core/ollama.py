"""Ollama model and runtime identity shared by all workflow stages."""

import json
import re

import httpx

from slr_engine.core.endpoints import ollama_base

_INNER_THINK_RE = re.compile(
    r"<think\b[^>]*>(?:(?!</?think\b).)*?</think>",
    re.IGNORECASE | re.DOTALL,
)
_UNCLOSED_THINK_RE = re.compile(r"<think\b[^>]*>.*$", re.IGNORECASE | re.DOTALL)
_FENCE_LINE_RE = re.compile(r"(?im)^[ \t]*```(?:json)?[ \t]*\r?(?:\n|$)")
_FENCE_TRAIL_LINE_RE = re.compile(r"(?im)\r?\n[ \t]*```[ \t]*$")
_OUTER_FENCE_RE = re.compile(
    r"^\s*```(?:json)?\s*(.*)\s*```\s*$",
    re.IGNORECASE | re.DOTALL,
)


def strip_think_tags(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("Phản hồi từ model phải là chuỗi văn bản.")
    cleaned = text
    while True:
        updated = _INNER_THINK_RE.sub("", cleaned)
        if updated == cleaned:
            break
        cleaned = updated
    cleaned = _UNCLOSED_THINK_RE.sub("", cleaned)
    cleaned = _FENCE_LINE_RE.sub("", cleaned)
    cleaned = _FENCE_TRAIL_LINE_RE.sub("", cleaned)
    if cleaned.lstrip().startswith("```") and cleaned.rstrip().endswith("```"):
        cleaned = _OUTER_FENCE_RE.sub(r"\1", cleaned)
    return cleaned.strip()


def _candidate_priority(value: dict | list) -> tuple[int, int]:
    if isinstance(value, dict):
        return (2, len(value))
    if any(isinstance(item, dict) for item in value):
        return (2, len(value))
    return (1, len(value))


def parse_json_response(raw_text: str) -> dict | list:
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise ValueError("Phản hồi JSON từ model trống hoặc không hợp lệ.")
    try:
        parsed = json.loads(raw_text)
        if isinstance(parsed, (dict, list)):
            return parsed
    except ValueError:
        pass
    cleaned = strip_think_tags(raw_text)
    if cleaned:
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, (dict, list)):
                return parsed
        except ValueError:
            pass
        decoder = json.JSONDecoder()
        candidates: list[tuple[tuple[int, int, int], dict | list]] = []
        idx = 0
        length = len(cleaned)
        while idx < length:
            ch = cleaned[idx]
            if ch not in "{[":
                idx += 1
                continue
            try:
                parsed, end = decoder.raw_decode(cleaned, idx)
            except json.JSONDecodeError as exc:
                if exc.pos >= length:
                    break
                if ch == "{":
                    close_idx = cleaned.find("}", idx + 1)
                    if close_idx == -1:
                        break
                    idx = close_idx + 1
                else:
                    idx += 1
                continue
            if isinstance(parsed, (dict, list)):
                candidates.append(((*_candidate_priority(parsed), end - idx), parsed))
            idx = end
        if candidates:
            return max(candidates, key=lambda item: item[0])[1]
    raise ValueError("Không phân tích được phản hồi JSON hợp lệ từ model.")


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
