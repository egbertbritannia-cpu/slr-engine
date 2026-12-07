"""Automated retraction status screening via OpenAlex flags and local Retraction Watch data."""

from __future__ import annotations

import csv
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

_DOI_COLUMNS = ("retractiondoi", "originalpaperdoi", "doi")
_MAX_CACHE_ENTRIES = 16
_LOOKUP_CACHE: dict[tuple[str, int, int], frozenset[str]] = {}


def _normalize_doi(value: str | None) -> str | None:
    if not value or not isinstance(value, str):
        return None
    cleaned = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip(), flags=re.I).lower()
    return cleaned or None


def _extract_csv_dois(csv_path: Path) -> set[str]:
    dois: set[str] = set()
    with csv_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            return dois
        target_fields = [
            name for name in reader.fieldnames
            if name and name.strip().lower() in _DOI_COLUMNS
        ]
        if not target_fields:
            return dois
        for row in reader:
            for field in target_fields:
                norm = _normalize_doi(row.get(field))
                if norm:
                    dois.add(norm)
    return dois


def _load_lookup_set(path: Path) -> frozenset[str]:
    resolved = path.resolve()
    try:
        stat = resolved.stat()
    except OSError:
        return frozenset()
    if not resolved.is_file():
        return frozenset()
    cache_key = (str(resolved), stat.st_mtime_ns, stat.st_size)
    cached = _LOOKUP_CACHE.get(cache_key)
    if cached is not None:
        return cached

    with resolved.open("rb") as handle:
        magic = handle.read(16)

    if magic == b"SQLite format 3\x00":
        dois: set[str] = set()
        with closing(sqlite3.connect(str(resolved))) as conn:
            has_table = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='retractions'"
            ).fetchone()
            if has_table:
                for (raw_doi,) in conn.execute("SELECT doi FROM retractions"):
                    norm = _normalize_doi(raw_doi)
                    if norm:
                        dois.add(norm)
        result = frozenset(dois)
    else:
        result = frozenset(_extract_csv_dois(resolved))

    if len(_LOOKUP_CACHE) >= _MAX_CACHE_ENTRIES:
        _LOOKUP_CACHE.pop(next(iter(_LOOKUP_CACHE)))
    _LOOKUP_CACHE[cache_key] = result
    return result


def load_retraction_csv(csv_path: Path, sqlite_path: Path) -> int:
    """Index Retraction Watch CSV (RetractionDOI, OriginalPaperDOI, DOI) into local SQLite."""
    csv_file = Path(csv_path)
    sqlite_file = Path(sqlite_path)
    dois = sorted(_extract_csv_dois(csv_file))
    sqlite_file.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(str(sqlite_file))) as conn:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS retractions (doi TEXT PRIMARY KEY)")
            conn.execute("DELETE FROM retractions")
            conn.executemany(
                "INSERT OR IGNORE INTO retractions (doi) VALUES (?)",
                [(doi,) for doi in dois],
            )
    resolved_str = str(sqlite_file.resolve())
    for key in [k for k in _LOOKUP_CACHE if k[0] == resolved_str]:
        _LOOKUP_CACHE.pop(key, None)
    return len(dois)


def check_retraction(
    doi: str | None,
    metadata: dict | None = None,
    *,
    lookup_path: Path | None = None,
) -> tuple[str, str | None]:
    """Return (retraction_status, retraction_source) for a scholarly record."""
    is_retracted = metadata.get("is_retracted") if isinstance(metadata, dict) else None
    if is_retracted is True:
        return ("retracted", "openalex")

    norm_doi = _normalize_doi(doi)
    target: Path | None = None
    if lookup_path is not None:
        target = Path(lookup_path)
    else:
        env_path = os.environ.get("SLR_RETRACTION_DB", "").strip()
        if env_path:
            target = Path(env_path)

    if norm_doi and target is not None and norm_doi in _load_lookup_set(target):
        return ("retracted", "retraction_watch")

    if is_retracted is False:
        return ("clear", "openalex")

    return ("unknown", None)
