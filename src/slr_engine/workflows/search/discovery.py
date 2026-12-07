"""Import scholarly metadata with source provenance."""

import csv
import hashlib
import html
import io
import json
import os
import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

import bibtexparser
import httpx
import rispy
from pylatexenc.latex2text import LatexNodes2Text
from rapidfuzz.fuzz import ratio

from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.search.retraction import check_retraction
from slr_engine.core.jobs import RetryLater, enqueue
from slr_engine.core.endpoints import openalex_base

_LATEX_CONVERTER = LatexNodes2Text()
_MOJIBAKE_CHUNK_RE = re.compile(
    r"[\x20-\xff\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u02c6\u02dc\u2013-\u2022\u2026\u2030\u2039\u203a\u20ac\u2122]+"
)
_LATEX_ACCENT_RE = re.compile(r"\\(?:[\"'`^~=.uvHcCdbrtk]|ss\b|ae\b|oe\b|aa\b|o\b|l\b|i\b|&|%|_|\$)")


def _fix_mojibake_chunk(match: re.Match[str]) -> str:
    chunk = match.group(0)
    if chunk.isascii():
        return chunk
    for _ in range(2):
        fixed = None
        try:
            raw = chunk.encode("latin-1")
            decoded = raw.decode("utf-8")
            if decoded != chunk:
                fixed = decoded
        except (UnicodeEncodeError, UnicodeDecodeError):
            try:
                raw = chunk.encode("cp1252")
                decoded = raw.decode("utf-8")
                if decoded != chunk:
                    fixed = decoded
            except (UnicodeEncodeError, UnicodeDecodeError):
                fixed = None
        if fixed is None:
            break
        chunk = fixed
    return chunk


_LATEX_SPAN_RE = re.compile(
    r"\{(?:[^{}]|\{[^{}]*\})*\\(?:[\"'`^~=.uvHcCdbrtk]|ss\b|ae\b|oe\b|aa\b|o\b|l\b|i\b)(?:[^{}]|\{[^{}]*\})*\}"
    r"|\\[\"'`^~=.](?:\{[A-Za-z\\]+\}|[A-Za-z])"
    r"|\\(?:ss|ae|oe|aa|o|l|i)\b"
)


def _fix_latex_span(match: re.Match[str]) -> str:
    span = match.group(0)
    try:
        return _LATEX_CONVERTER.latex_to_text(span)
    except Exception:
        return span


def repair_unicode(text: str) -> str:
    if not text:
        return ""
    value = html.unescape(str(text))
    if not value.isascii():
        value = _MOJIBAKE_CHUNK_RE.sub(_fix_mojibake_chunk, value)
    if "\\" in value and _LATEX_ACCENT_RE.search(value):
        value = _LATEX_SPAN_RE.sub(_fix_latex_span, value)
    value = unicodedata.normalize("NFKC", value)
    value = "".join(
        ch for ch in value
        if ch in ("\n", "\t", " ") or unicodedata.category(ch) not in ("Cc", "Cf")
    )
    return " ".join(value.split())


def normalize_doi(value: str | None) -> str | None:
    if not value:
        return None
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip(), flags=re.I).lower() or None


def _parse_enw(text: str) -> list[dict]:
    records: list[dict] = []
    current_tags: list[tuple[str, str]] = []

    def _flush() -> None:
        if not current_tags:
            return
        authors: list[str] = []
        rec: dict = {}
        venue_j = ""
        venue_b = ""
        for tag, val in current_tags:
            v = val.strip()
            if not v:
                continue
            if tag == "A":
                authors.append(v)
            elif tag == "T":
                rec["title"] = v
            elif tag == "D":
                rec["year"] = v
            elif tag == "X":
                rec["abstract"] = v
            elif tag == "R":
                rec["doi"] = v
            elif tag == "J":
                venue_j = v
            elif tag == "B":
                venue_b = v
            elif tag == "V":
                rec["volume"] = v
            elif tag == "P":
                rec["pages"] = v
            elif tag == "U":
                rec["url"] = v
            elif tag == "0":
                rec["type"] = v
            elif tag == "K":
                rec["keywords"] = (rec["keywords"] + "; " + v) if "keywords" in rec else v
        if authors:
            rec["authors"] = authors
        if venue_j or venue_b:
            rec["venue"] = venue_j or venue_b
        if rec:
            records.append(rec)
        current_tags.clear()

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\r\n")
        if not line.strip():
            _flush()
            continue
        m = re.match(r"^%([A-Za-z0-9])\s*(.*)$", line)
        if m:
            tag, val = m.group(1), m.group(2)
            if tag == "0" and current_tags:
                _flush()
            current_tags.append((tag, val))
        elif current_tags:
            prev_tag, prev_val = current_tags[-1]
            current_tags[-1] = (prev_tag, f"{prev_val} {line.strip()}".strip())
    _flush()
    return records


def _parse_nbib(text: str) -> list[dict]:
    records: list[dict] = []
    buckets: dict[str, list[str]] = {}
    last_tag: str | None = None

    def _flush() -> None:
        nonlocal last_tag
        if not buckets:
            return
        rec: dict = {}
        if buckets.get("PMID"):
            rec["pmid"] = buckets["PMID"][0]
        if buckets.get("TI"):
            rec["title"] = " ".join(buckets["TI"])
        if buckets.get("AB"):
            rec["abstract"] = " ".join(buckets["AB"])
        authors = buckets.get("FAU") or buckets.get("AU") or []
        if authors:
            rec["authors"] = list(authors)
        if buckets.get("DP"):
            rec["year"] = buckets["DP"][0]
        for aid_val in buckets.get("AID", []) + buckets.get("LID", []):
            m = re.match(r"^(.*?)\s*\[doi\]$", aid_val.strip(), re.I)
            if m and m.group(1).strip():
                rec["doi"] = m.group(1).strip()
                break
        if buckets.get("JT") or buckets.get("TA"):
            rec["venue"] = (buckets.get("JT") or buckets.get("TA"))[0]
        if buckets.get("VI"):
            rec["volume"] = buckets["VI"][0]
        if buckets.get("PG"):
            rec["pages"] = buckets["PG"][0]
        if rec:
            records.append(rec)
        buckets.clear()
        last_tag = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\r\n")
        if not line.strip():
            _flush()
            continue
        m = re.match(r"^([A-Z]{2,4})\s*-\s*(.*)$", line)
        if m:
            tag, val = m.group(1), m.group(2).strip()
            if tag == "PMID" and buckets:
                _flush()
            buckets.setdefault(tag, []).append(val)
            last_tag = tag
        elif last_tag and line.startswith(" "):
            buckets[last_tag][-1] = f"{buckets[last_tag][-1]} {line.strip()}".strip()
    _flush()
    return records


def parse_import(blob: bytes, format: str) -> list[dict]:
    text = blob.decode("utf-8-sig")
    kind = format.strip().lstrip(".").lower()
    if kind == "csv":
        return list(csv.DictReader(io.StringIO(text)))
    if kind == "ris":
        return rispy.loads(text)
    if kind in ("bib", "bibtex"):
        library = bibtexparser.parse_string(text)
        if library.failed_blocks:
            raise ValueError("Không đọc được một hoặc nhiều mục BibTeX; kiểm tra tệp trước khi nhập.")
        return [{key: field.value for key, field in entry.fields_dict.items()} for entry in library.entries]
    if kind == "enw":
        return _parse_enw(text)
    if kind == "nbib":
        return _parse_nbib(text)
    raise ValueError("Chỉ hỗ trợ CSV, RIS, BibTeX, ENW và NBIB.")


def _value(record: dict, *keys: str) -> str:
    normalized = {re.sub(r"[^a-z0-9]", "", str(key).casefold()): value for key, value in record.items()}
    for key in keys:
        value = record.get(key, normalized.get(re.sub(r"[^a-z0-9]", "", key.casefold())))
        if hasattr(value, "value"):
            value = value.value
        if isinstance(value, list):
            value = ", ".join(str(item) for item in value)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def normalize_title(value: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFKC", value).casefold()).split())


def normalize_year(value: str) -> str:
    match = re.match(r"^\s*((?:1|2)\d{3})(?:\D|$)", value)
    return match.group(1) if match else value.strip()


def _confidence_tier(score: float) -> str:
    if score >= 0.95:
        return "very_high"
    if score >= 0.85:
        return "high"
    if score >= 0.70:
        return "medium"
    return "low"


def _first_author_surname(authors_raw: object, authors_str: str) -> str:
    first = ""
    if isinstance(authors_raw, list) and authors_raw:
        first = str(authors_raw[0] or "").strip()
    elif authors_str:
        if ";" in authors_str:
            first = authors_str.split(";", 1)[0].strip()
        elif "," in authors_str:
            left, right = authors_str.split(",", 1)
            left_words = left.strip().split()
            right_words = right.strip().split()
            if len(left_words) == 1 and right_words:
                first = left.strip()
            else:
                first = left.strip()
        else:
            first = authors_str.strip()
    first = repair_unicode(first)
    if not first:
        return ""
    if "," in first:
        before_comma = first.split(",", 1)[0].strip()
        tokens = re.findall(r"[^\W_]+", before_comma, re.UNICODE)
        return tokens[-1].casefold() if tokens else ""
    parts = first.split()
    tail_clean = parts[-1].rstrip(".") if parts else ""
    if len(parts) >= 2 and tail_clean and (len(tail_clean) == 1 or (tail_clean.isupper() and len(tail_clean) <= 3)) and len(parts[0]) > 2:
        # PubMed style: "Smith J" or "Smith JR"
        tokens = re.findall(r"[^\W_]+", parts[0], re.UNICODE)
        return tokens[-1].casefold() if tokens else ""
    tokens = re.findall(r"[^\W_]+", parts[-1], re.UNICODE)
    return tokens[-1].casefold() if tokens else ""


def _normalize_pages(value: str) -> str:
    if not value:
        return ""
    return re.sub(r"\s*[-–—]\s*", "-", value.strip().lower())


def _extract_meta_attrs(record: dict) -> tuple[str, str, str]:
    volume = _value(record, "volume", "VL", "VI")
    if not volume and isinstance(record.get("biblio"), dict):
        volume = str(record["biblio"].get("volume") or "").strip()
    pages = _value(record, "pages", "page", "PG")
    if not pages:
        sp = _value(record, "start_page", "SP")
        ep = _value(record, "end_page", "EP")
        if sp and ep:
            pages = f"{sp}-{ep}"
        elif sp:
            pages = sp
        elif isinstance(record.get("biblio"), dict):
            fp = str(record["biblio"].get("first_page") or "").strip()
            lp = str(record["biblio"].get("last_page") or "").strip()
            pages = f"{fp}-{lp}" if fp and lp else (fp or lp)
    venue = _value(record, "venue", "journal", "JT", "TA", "JO", "T2", "JF", "container_title")
    if not venue and isinstance(record.get("primary_location"), dict):
        src = record["primary_location"].get("source")
        if isinstance(src, dict):
            venue = str(src.get("display_name") or "").strip()
    venue_short = normalize_title(repair_unicode(venue))[:20] if venue else ""
    return volume.strip().lower(), _normalize_pages(pages), venue_short


@dataclass(slots=True)
class _BlockEntry:
    id: str
    title: str
    title_norm: str
    year: str
    authors: str
    authors_norm: str
    first_surname: str
    doi: str | None
    volume: str
    pages: str
    venue_short: str
    abstract_norm: str
    prefix_20: str
    first_word: str
    retraction_status: str
    metadata_json: str

    def block_keys(self) -> list[str]:
        keys: list[str] = []
        if self.doi:
            keys.append(f"doi:{self.doi}")
        if self.first_surname and self.year:
            keys.append(f"ay:{self.first_surname}:{self.year}")
        if self.prefix_20 and self.pages:
            keys.append(f"tp:{self.prefix_20}:{self.pages}")
        if self.venue_short and self.volume and self.year:
            keys.append(f"vvy:{self.venue_short}:{self.volume}:{self.year}")
        if self.year and self.first_word:
            keys.append(f"yp:{self.year}:{self.first_word}")
        return keys


def _make_block_entry(
    paper_id: str,
    title: str,
    year: str,
    authors: str,
    authors_raw: object,
    doi: str | None,
    abstract: str,
    record: dict,
    retraction_status: str = "unknown",
    metadata_json: str = "{}",
) -> _BlockEntry:
    title_norm = normalize_title(title)
    year_norm = normalize_year(year or "")
    authors_norm = normalize_title(authors or "")
    volume, pages, venue_short = _extract_meta_attrs(record)
    return _BlockEntry(
        id=paper_id,
        title=title,
        title_norm=title_norm,
        year=year_norm,
        authors=authors,
        authors_norm=authors_norm,
        first_surname=_first_author_surname(authors_raw, authors),
        doi=doi,
        volume=volume,
        pages=pages,
        venue_short=venue_short,
        abstract_norm=normalize_title(abstract or "")[:400],
        prefix_20=title_norm[:20],
        first_word=title_norm.split(" ", 1)[0] if title_norm else "",
        retraction_status=retraction_status,
        metadata_json=metadata_json,
    )


def _has_contradiction(a: _BlockEntry, b: _BlockEntry) -> bool:
    if a.volume and b.volume and a.volume != b.volume:
        return True
    if a.pages and b.pages and a.pages != b.pages:
        return True
    doi_match = bool(a.doi and b.doi and a.doi == b.doi)
    if not doi_match and a.year.isdigit() and b.year.isdigit():
        if abs(int(a.year) - int(b.year)) > 1:
            return True
    return False


def _score_candidate(a: _BlockEntry, b: _BlockEntry, title_sim: float) -> tuple[float, str]:
    doi_match = bool(a.doi and b.doi and a.doi == b.doi)
    doi_mismatch = bool(a.doi and b.doi and a.doi != b.doi)
    contradiction = _has_contradiction(a, b)
    if doi_match:
        if contradiction:
            score = min(0.68, 0.45 + 0.23 * title_sim)
        elif title_sim >= 0.94:
            score = 0.95 + 0.04 * ((title_sim - 0.94) / 0.06)
        elif title_sim >= 0.70:
            score = 0.75 + 0.18 * ((title_sim - 0.70) / 0.24)
        else:
            score = 0.55 + 0.15 * title_sim
        reason = "DOI trùng nhưng metadata khác"
    else:
        score = title_sim * 0.88
        same_ay = bool(a.first_surname and b.first_surname and a.first_surname == b.first_surname and a.year and b.year and a.year == b.year)
        same_tp = bool(a.prefix_20 and b.prefix_20 and a.prefix_20 == b.prefix_20 and a.pages and b.pages and a.pages == b.pages)
        same_vvy = bool(a.venue_short and b.venue_short and a.venue_short == b.venue_short and a.volume and b.volume and a.volume == b.volume and a.year and b.year and a.year == b.year)
        if same_ay:
            score += 0.09
        elif a.year and b.year and a.year == b.year:
            score += 0.02
        if same_tp:
            score += 0.05
        if same_vvy:
            score += 0.04
        if a.abstract_norm and b.abstract_norm and ratio(a.abstract_norm, b.abstract_norm) >= 90:
            score += 0.03
        if doi_mismatch or contradiction:
            score = min(score, 0.65)
        if a.title_norm == b.title_norm:
            reason = "Tiêu đề giống nhưng tác giả khác"
        elif same_ay or same_tp or same_vvy:
            reason = "Khớp nhiều khóa chặn metadata; cần kiểm tra trùng lặp"
        else:
            reason = "Tiêu đề gần giống; cần kiểm tra DOI và phiên bản"
    clamped = round(max(0.0, min(0.99, score)), 4)
    return clamped, reason


def _candidate(db, project_id: str, left: str, right: str, reason: str,
               *, confidence_score: float | None = None, confidence_tier: str | None = None) -> None:
    if left == right:
        return
    left, right = sorted((left, right))
    db.connection.execute(
        """INSERT OR IGNORE INTO dedup_candidates
           (id,project_id,paper_a,paper_b,reason,status,created_at,confidence_score,confidence_tier)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (str(uuid4()), project_id, left, right, reason, "open",
         datetime.now(timezone.utc).isoformat(), confidence_score, confidence_tier),
    )


def _index_paper(db, project_id: str, paper_id: str, title: str, year: str) -> None:
    normalized = normalize_title(title)
    prefix = normalized.split(" ", 1)[0] if normalized else ""
    db.connection.execute("INSERT OR IGNORE INTO paper_search_index VALUES (?,?,?,?,?)",
                          (paper_id, project_id, normalize_year(year or ""), normalized, prefix))


def saved_source_bytes(db, run_id: str) -> bytes | None:
    row = db.connection.execute("SELECT raw_path,raw_sha256 FROM source_runs WHERE id=?", (run_id,)).fetchone()
    if not row:
        return None
    if not row[0]:
        raise ValueError("Nguồn đã lưu không có tệp gốc; cần kiểm tra dữ liệu trước khi tiếp tục.")
    try:
        data = Path(row[0]).read_bytes()
    except OSError as exc:
        raise ValueError("Không đọc được tệp gốc của nguồn đã lưu.") from exc
    if row[1] and hashlib.sha256(data).hexdigest() != row[1]:
        raise ValueError("Tệp gốc của nguồn đã thay đổi so với hash đã lưu.")
    return data


def verify_legacy_source(db, project_id: str, revision: str, run_id: str,
                         expected_sha256: str, reviewer: str, reason: str) -> None:
    expected = expected_sha256.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected) or not reviewer.strip() or not reason.strip():
        raise ValueError("Cần SHA-256 gốc gồm 64 ký tự, người xác nhận và lý do.")
    row = db.connection.execute("""
        SELECT raw_sha256 FROM source_runs WHERE id=? AND project_id=? AND protocol_id=?
    """, (run_id, project_id, revision)).fetchone()
    if not row or row[0]:
        raise ValueError("Nguồn không tồn tại hoặc đã có hash gốc; không thể thay thế hash đó.")
    data = saved_source_bytes(db, run_id)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Hash do bạn cung cấp không khớp tệp nguồn hiện tại.")
    with db.connection:
        updated = db.connection.execute("UPDATE source_runs SET raw_sha256=? WHERE id=? AND raw_sha256 IS NULL",
                                        (expected, run_id)).rowcount
        if not updated:
            raise ValueError("Nguồn đã được cập nhật; hãy tải lại trước khi xác nhận.")
        db.connection.execute("INSERT INTO source_integrity_reviews VALUES (?,?,?,?,?,?)",
            (str(uuid4()), run_id, expected, reviewer.strip(), reason.strip(), datetime.now(timezone.utc).isoformat()))


def import_records(db, project_id: str, revision: str, source: str, records: list[dict], *, raw: bytes, query: str = "", filename: str = "import", run_id: str | None = None, on_import=None, scope: str = "official") -> dict:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    if not source.strip():
        raise ValueError("Cần tên nguồn.")
    if scope not in ("official", "exploratory"):
        raise ValueError("Phạm vi nguồn không hợp lệ.")
    run_id = run_id or str(uuid4())
    previous = db.connection.execute(
        "SELECT project_id, protocol_id, source, query, scope FROM source_runs WHERE id=?", (run_id,)
    ).fetchone()
    if previous:
        if previous != (project_id, revision, source.strip(), query, scope):
            raise ValueError("Mã lượt nhập đã được dùng cho dữ liệu khác.")
        saved = saved_source_bytes(db, run_id)
        if saved != raw:
            raise ValueError("Lượt nhập đã tồn tại với dữ liệu gốc khác; không thể ghi đè.")
        valid = db.connection.execute("SELECT COUNT(*) FROM source_records WHERE run_id=?", (run_id,)).fetchone()[0]
        invalid = db.connection.execute("SELECT COUNT(*) FROM source_errors WHERE run_id=?", (run_id,)).fetchone()[0]
        counts = db.connection.execute("""
            SELECT COALESCE(SUM(d.reason='Bản ghi mới'),0),COALESCE(SUM(d.reason='EC-D: khớp metadata'),0)
            FROM dedup_links d JOIN source_records s ON s.id=d.source_record_id
            WHERE s.run_id=? AND d.original_paper_id IS NULL
        """, (run_id,)).fetchone()
        if counts[0] + counts[1] != valid:
            raise ValueError("Không đủ liên kết khử trùng gốc để phục hồi số đếm của nguồn.")
        received = valid + invalid
        if on_import:
            with db.connection:
                on_import(run_id)
        return {"run_id": run_id, "received": received, "created": counts[0], "duplicates": counts[1], "invalid": invalid}
    directory = db.artifact_dir(project_id) / "sources"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{run_id}.raw"
    path.write_bytes(raw)
    created = duplicates = invalid = 0
    try:
        with db.connection:
            missing_index = db.connection.execute("""
                SELECT p.id,p.title,p.year FROM papers p LEFT JOIN paper_search_index i ON i.paper_id=p.id
                WHERE p.project_id=? AND i.paper_id IS NULL
            """, (project_id,)).fetchall()
            for paper_id, title, year in missing_index:
                _index_paper(db, project_id, paper_id, title, year)

            # Preload all non-aliased project papers once into O(1) in-memory multi-key buckets.
            buckets: dict[str, list[str]] = {}
            bucket_seen: dict[str, set[str]] = {}
            papers_by_id: dict[str, _BlockEntry] = {}

            def _add_to_buckets(entry: _BlockEntry) -> None:
                papers_by_id[entry.id] = entry
                for bkey in entry.block_keys():
                    seen_set = bucket_seen.setdefault(bkey, set())
                    if entry.id not in seen_set:
                        seen_set.add(entry.id)
                        buckets.setdefault(bkey, []).append(entry.id)

            existing_rows = db.connection.execute(
                """SELECT id,title,year,authors,doi,metadata,abstract,retraction_status
                   FROM papers
                   WHERE project_id=? AND id NOT IN (SELECT duplicate_id FROM paper_aliases)""",
                (project_id,),
            ).fetchall()
            for p_id, p_title, p_year, p_authors, p_doi, p_meta, p_abstract, p_retraction in existing_rows:
                try:
                    meta_dict = json.loads(p_meta or "{}")
                except (TypeError, ValueError):
                    meta_dict = {}
                if not isinstance(meta_dict, dict):
                    meta_dict = {}
                entry = _make_block_entry(
                    p_id, p_title or "", p_year or "", p_authors or "",
                    meta_dict.get("authors") or meta_dict.get("author") or meta_dict.get("AU"),
                    normalize_doi(p_doi), p_abstract or "", meta_dict,
                    retraction_status=p_retraction or "unknown",
                    metadata_json=p_meta or "{}",
                )
                _add_to_buckets(entry)

            official_paper_ids = {
                r[0] for r in db.connection.execute(
                    """SELECT DISTINCT s.paper_id FROM source_records s
                       JOIN source_runs r ON r.id=s.run_id
                       WHERE r.project_id=? AND r.scope='official'""",
                    (project_id,),
                ).fetchall()
            }
            decided_paper_ids = {
                r[0] for r in db.connection.execute(
                    "SELECT DISTINCT paper_id FROM screening_decisions WHERE project_id=?",
                    (project_id,),
                ).fetchall()
            }
            has_frozen_input = bool(db.connection.execute(
                "SELECT 1 FROM screening_inputs WHERE project_id=? AND protocol_id=? AND is_exploratory=0 LIMIT 1",
                (project_id, revision),
            ).fetchone())

            db.connection.execute(
                "INSERT INTO source_runs (id,project_id,protocol_id,source,query,status,raw_path,created_at,error,scope,raw_sha256) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, project_id, revision, source.strip(), query, "complete", str(path),
                 datetime.now(timezone.utc).isoformat(), None, scope, hashlib.sha256(raw).hexdigest()),
            )
            for record in records:
                title = repair_unicode(_value(record, "title", "primary_title", "TI", "Title", "display_name", "article_title", "document_title"))
                if not title:
                    db.connection.execute(
                        "INSERT INTO source_errors (id,run_id,raw,reason,status,created_at) VALUES (?,?,?,?,?,?)",
                        (str(uuid4()), run_id, json.dumps(record, ensure_ascii=False, default=str),
                         "Thiếu tiêu đề", "pending", datetime.now(timezone.utc).isoformat()),
                    )
                    invalid += 1
                    continue
                doi = normalize_doi(_value(record, "doi", "DOI"))
                year = normalize_year(_value(record, "year", "publication_year", "publication_date", "PY"))
                authors_raw = record.get("authors") or record.get("author") or record.get("AU")
                authors = repair_unicode(_value(record, "authors", "author", "AU"))
                abstract = repair_unicode(_value(record, "abstract", "AB", "Abstract"))
                incoming = _make_block_entry(
                    "", title, year, authors, authors_raw, doi, abstract, record,
                )

                doi_matches = [papers_by_id[pid] for pid in buckets.get(f"doi:{doi}", ())] if doi else []
                block_peers: list[_BlockEntry] = []
                seen_peer_ids: set[str] = set()
                for bkey in incoming.block_keys():
                    for pid in buckets.get(bkey, ()):
                        if pid not in seen_peer_ids:
                            seen_peer_ids.add(pid)
                            block_peers.append(papers_by_id[pid])

                candidate: _BlockEntry | None = None
                if doi:
                    candidate = next(
                        (
                            r for r in doi_matches
                            if r.title_norm == incoming.title_norm
                            and (not year or not r.year or year == r.year)
                            and not _has_contradiction(incoming, r)
                        ),
                        None,
                    )
                else:
                    if year and incoming.authors_norm and incoming.first_word:
                        candidate = next(
                            (
                                r for r in block_peers
                                if r.title_norm == incoming.title_norm
                                and r.year == year
                                and r.authors_norm == incoming.authors_norm
                                and not _has_contradiction(incoming, r)
                            ),
                            None,
                        )
                if candidate and scope == "official":
                    if candidate.id not in official_paper_ids and candidate.id in decided_paper_ids:
                        # Preserve historical exploratory decisions; ask the researcher to reconcile.
                        candidate = None
                retraction_status, retraction_source = check_retraction(doi, record)
                # Conflicting metadata stays separate for manual resolution.
                if candidate:
                    paper_id = candidate.id
                    duplicates += 1
                else:
                    paper_id = str(uuid4())
                    meta_json = json.dumps(record, ensure_ascii=False, default=str)
                    db.connection.execute(
                        "INSERT INTO papers (id,project_id,title,abstract,doi,year,authors,metadata,retraction_status,retraction_source) VALUES (?,?,?,?,?,?,?,?,?,?)",
                        (paper_id, project_id, title, abstract, doi, year, authors,
                         meta_json, retraction_status, retraction_source),
                    )
                    new_entry = _BlockEntry(
                        id=paper_id,
                        title=title,
                        title_norm=incoming.title_norm,
                        year=incoming.year,
                        authors=authors,
                        authors_norm=incoming.authors_norm,
                        first_surname=incoming.first_surname,
                        doi=doi,
                        volume=incoming.volume,
                        pages=incoming.pages,
                        venue_short=incoming.venue_short,
                        abstract_norm=incoming.abstract_norm,
                        prefix_20=incoming.prefix_20,
                        first_word=incoming.first_word,
                        retraction_status=retraction_status,
                        metadata_json=meta_json,
                    )
                    for other in block_peers:
                        doi_match = bool(doi and other.doi and doi == other.doi)
                        title_sim = ratio(new_entry.title_norm, other.title_norm) / 100.0
                        same_ay = bool(new_entry.first_surname and other.first_surname and new_entry.first_surname == other.first_surname and new_entry.year and other.year and new_entry.year == other.year)
                        same_tp = bool(new_entry.prefix_20 and other.prefix_20 and new_entry.prefix_20 == other.prefix_20 and new_entry.pages and other.pages and new_entry.pages == other.pages)
                        same_vvy = bool(new_entry.venue_short and other.venue_short and new_entry.venue_short == other.venue_short and new_entry.volume and other.volume and new_entry.volume == other.volume and new_entry.year and other.year and new_entry.year == other.year)
                        should_flag = (
                            doi_match
                            or new_entry.title_norm == other.title_norm
                            or title_sim >= 0.94
                            or (title_sim >= 0.85 and (same_ay or same_tp or same_vvy))
                            or (title_sim >= 0.78 and same_tp)
                        )
                        if should_flag:
                            score, reason = _score_candidate(new_entry, other, title_sim)
                            _candidate(
                                db, project_id, paper_id, other.id, reason,
                                confidence_score=score, confidence_tier=_confidence_tier(score),
                            )
                    _index_paper(db, project_id, paper_id, title, year)
                    _add_to_buckets(new_entry)
                    created += 1
                record_id = str(uuid4())
                db.connection.execute(
                    "INSERT INTO source_records VALUES (?,?,?,?)",
                    (record_id, run_id, paper_id, json.dumps(record, ensure_ascii=False, default=str)),
                )
                db.connection.execute("INSERT INTO dedup_links VALUES (?,?,?,?,?,?,?)",
                    (str(uuid4()), record_id, None, paper_id,
                     "EC-D: khớp metadata" if candidate else "Bản ghi mới", None,
                     datetime.now(timezone.utc).isoformat()))
                if candidate:
                    has_decision = paper_id in decided_paper_ids
                    previous_official = paper_id in official_paper_ids
                    if scope == "official":
                        official_paper_ids.add(paper_id)
                    first_official = scope == "official" and not previous_official
                    if scope == "official" or not previous_official:
                        cur_retraction = candidate.retraction_status
                        if ((cur_retraction == "unknown" and retraction_status in ("retracted", "clear"))
                                or (cur_retraction == "clear" and retraction_status == "retracted")):
                            db.connection.execute(
                                "UPDATE papers SET retraction_status=?,retraction_source=? WHERE id=?",
                                (retraction_status, retraction_source, paper_id),
                            )
                            candidate.retraction_status = retraction_status
                    if (not has_decision and (scope == "official" or not previous_official)
                            and (first_official or not has_frozen_input)):
                        old_year, old_authors, old_abstract = candidate.year, candidate.authors, None
                        try:
                            metadata = json.loads(candidate.metadata_json or "{}")
                        except (TypeError, ValueError):
                            metadata = {}
                        if not isinstance(metadata, dict):
                            metadata = {}
                        old_row = db.connection.execute(
                            "SELECT year,authors,abstract FROM papers WHERE id=?", (paper_id,)
                        ).fetchone()
                        old_year, old_authors, old_abstract = old_row
                        changed = {}
                        for key, old_value, new_value in (("year", old_year, year), ("authors", old_authors, authors),
                                                          ("abstract", old_abstract, abstract)):
                            if (first_official and (old_value or "") != (new_value or "")) or (not old_value and new_value):
                                changed[key] = {"old": "[nguồn thăm dò]" if first_official else old_value,
                                                "new": new_value}
                        if first_official:
                            metadata = dict(record)
                            changed["metadata.source"] = {"old": "exploratory", "new": "official"}
                        metadata_fields = {}
                        for key in ("url", "venue", "openalex_id", "cited_by_count", "open_access", "best_oa_location",
                                    "issn", "eissn", "issn_l", "issns", "primary_location", "biblio", "volume", "pages"):
                            if not metadata.get(key) and record.get(key) not in (None, "", [], {}):
                                metadata_fields[key] = record[key]
                                changed["metadata." + key] = {"old": metadata.get(key), "new": record[key]}
                        if changed:
                            metadata.update(metadata_fields)
                            new_year = year if first_official else old_year or year
                            new_authors = authors if first_official else old_authors or authors
                            new_abstract = abstract if first_official else old_abstract or abstract
                            new_meta_json = json.dumps(metadata, ensure_ascii=False, default=str)
                            db.connection.execute("UPDATE papers SET year=?,authors=?,abstract=?,metadata=? WHERE id=?",
                                (new_year, new_authors, new_abstract, new_meta_json, paper_id))
                            if first_official or (not old_year and year):
                                db.connection.execute("UPDATE paper_search_index SET year=? WHERE paper_id=?", (year, paper_id))
                            db.connection.execute("INSERT INTO paper_metadata_updates VALUES (?,?,?,?,?)",
                                (str(uuid4()), paper_id, record_id, json.dumps(changed, ensure_ascii=False, default=str),
                                 datetime.now(timezone.utc).isoformat()))
                            updated_entry = _make_block_entry(
                                paper_id, candidate.title, new_year or "", new_authors or "",
                                metadata.get("authors") or metadata.get("author") or metadata.get("AU"),
                                candidate.doi, new_abstract or "", metadata,
                                retraction_status=candidate.retraction_status,
                                metadata_json=new_meta_json,
                            )
                            _add_to_buckets(updated_entry)
                elif scope == "official":
                    official_paper_ids.add(paper_id)
            if invalid:
                db.connection.execute("UPDATE source_runs SET status='needs_review' WHERE id=?", (run_id,))
            if on_import:
                on_import(run_id)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"run_id": run_id, "received": len(records), "created": created, "duplicates": duplicates, "invalid": invalid}


def resolve_source_error(db, project_id: str, error_id: str, reviewer: str, reason: str) -> None:
    if not reviewer.strip() or not reason.strip():
        raise ValueError("Cần reviewer và lý do xử lý.")
    with db.connection:
        row = db.connection.execute("""
            SELECT e.run_id FROM source_errors e JOIN source_runs r ON r.id=e.run_id
            WHERE e.id=? AND e.status='pending' AND r.project_id=?
        """, (error_id, project_id)).fetchone()
        if not row:
            raise ValueError("Không tìm thấy bản ghi lỗi đang chờ.")
        db.connection.execute("""
            UPDATE source_errors SET status='unusable',reviewer=?,resolution=?,resolved_at=?
            WHERE id=?
        """, (reviewer.strip(), reason.strip(), datetime.now(timezone.utc).isoformat(), error_id))
        remaining = db.connection.execute(
            "SELECT 1 FROM source_errors WHERE run_id=? AND status='pending' LIMIT 1", (row[0],)
        ).fetchone()
        if not remaining:
            db.connection.execute("UPDATE source_runs SET status='complete' WHERE id=?", (row[0],))


def openalex_get(path: str, params: dict | None = None) -> dict:
    token = os.environ.get("OPENALEX_API_KEY", "").strip()
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    params = params or {}
    if not token and params.get("cursor") not in (None, "*"):
        raise ValueError("OpenAlex yêu cầu API key để lấy trang cursor tiếp theo.")
    if token and path != "/rate-limit":
        limit_response = httpx.get(openalex_base() + "/rate-limit", headers=headers, timeout=30)
        if limit_response.status_code in (429, 503):
            retry = limit_response.headers.get("Retry-After", "60")
            raise RetryLater("Chưa kiểm tra được quota OpenAlex.", int(retry) if retry.isdigit() else 60)
        limit_response.raise_for_status()
        limit = limit_response.json().get("rate_limit") or {}
        operation = "search" if params.get("search") else ("list" if path == "/works" else "singleton")
        try:
            used = Decimal(str(limit["daily_used_usd"]))
            remaining = Decimal(str(limit["daily_remaining_usd"]))
            estimated = Decimal(str(limit["endpoint_costs_usd"][operation]))
            cap = Decimal(os.environ.get("OPENALEX_DAILY_BUDGET_USD", "1"))
            if not all(value.is_finite() and value >= 0 for value in (used, remaining, estimated, cap)):
                raise ValueError
        except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
            raise ValueError("Không xác định được quota hoặc chi phí OpenAlex; dừng lượt tìm.") from exc
        if used + estimated > cap or remaining < estimated:
            raise ValueError("Lượt gọi vượt giới hạn quota OpenAlex đã đặt; dừng trước khi gửi.")
    response = httpx.get(openalex_base() + path, params=params, headers=headers, timeout=30)
    if response.status_code == 429:
        retry = response.headers.get("Retry-After", "60")
        delay = int(retry) if retry.isdigit() else 60
        raise RetryLater("OpenAlex giới hạn tần suất hoặc quota; lượt tìm chưa hoàn tất.", delay)
    response.raise_for_status()
    return response.json()


def search_openalex(query: str, cursor: str = "*", per_page: int = 100, min_year: str = "") -> dict:
    if not query.strip():
        raise ValueError("Cần truy vấn tìm kiếm.")
    params = {"search": query, "cursor": cursor, "per_page": per_page}
    if min_year:
        if len(min_year) != 4 or not min_year.isascii() or not min_year.isdigit() or int(min_year) < 1000:
            raise ValueError("Năm bắt đầu không hợp lệ.")
        params["filter"] = f"from_publication_date:{min_year}-01-01"
    return openalex_get("/works", params)


def start_openalex_search(db, project_id: str, revision: str, query: str, *,
                          purpose: str = "main", reviewer: str = "", reason: str = "", scope: str = "official") -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id or not query.strip():
        raise ValueError("Cần protocol đã duyệt và truy vấn hợp lệ.")
    if purpose not in ("main", "counter"):
        raise ValueError("Mục đích tìm kiếm không hợp lệ.")
    if scope not in ("official", "exploratory") or (scope == "exploratory" and purpose == "counter"):
        raise ValueError("Phạm vi tìm kiếm không hợp lệ.")
    approved_query = ((protocol["content"].get("source_queries") or {}).get("OpenAlex")
                      or protocol["content"].get("search_string", "")).strip()
    if (purpose == "counter" or query.strip() != approved_query) and (not reviewer.strip() or not reason.strip()):
        raise ValueError("Truy vấn bổ sung cần reviewer và lý do để lưu dấu vết.")
    batch_id = str(uuid4())
    authorization_id = str(uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute("INSERT INTO search_authorizations VALUES (?,?,?,?,?,?,?,?)",
            (authorization_id, project_id, revision, query.strip(), purpose,
             reviewer.strip() or protocol["approved_by"] or "", reason.strip() or "Theo protocol đã duyệt", now))
        db.connection.execute(
            "INSERT INTO search_batches (id,project_id,protocol_id,query,cursor,status,created_at,updated_at,authorization_id,scope,executed_query) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (batch_id, project_id, revision, query.strip(), "*", "pending", now, now, authorization_id, scope, query.strip()),
        )
    enqueue(db, "openalex_page", {"batch_id": batch_id, "cursor": "*"})
    return batch_id


def authorize_imported_search(db, project_id: str, revision: str, run_id: str, *,
                              purpose: str, reviewer: str, reason: str) -> None:
    row = db.connection.execute(
        "SELECT query FROM source_runs WHERE id=? AND project_id=? AND protocol_id=?",
        (run_id, project_id, revision),
    ).fetchone()
    if not row or purpose not in ("main", "counter") or not reviewer.strip() or not reason.strip():
        raise ValueError("Cần nguồn, mục đích, reviewer và lý do hợp lệ.")
    auth_id = str(uuid4())
    with db.connection:
        db.connection.execute("INSERT INTO search_authorizations VALUES (?,?,?,?,?,?,?,?)",
            (auth_id, project_id, revision, row[0], purpose, reviewer.strip(), reason.strip(),
             datetime.now(timezone.utc).isoformat()))
        db.connection.execute("INSERT INTO source_run_authorizations VALUES (?,?)", (run_id, auth_id))


def process_openalex_page(db, payload: dict) -> dict:
    batch_id, cursor = payload["batch_id"], payload["cursor"]
    batch = db.connection.execute(
        "SELECT project_id,protocol_id,query,status,cursor,scope FROM search_batches WHERE id=?", (batch_id,)
    ).fetchone()
    if not batch:
        raise ValueError("Không tìm thấy lượt tìm kiếm.")
    saved_page = db.connection.execute(
        "SELECT run_id,received,next_cursor FROM search_pages WHERE batch_id=? AND cursor=?",
        (batch_id, cursor),
    ).fetchone()
    if saved_page:
        return {"run_id": saved_page[0], "received": saved_page[1], "next_cursor": saved_page[2]}
    project_id, revision, query, status, expected_cursor, scope = batch
    if status in ("paused", "complete"):
        return {"status": status}
    if cursor != expected_cursor:
        return {"status": "superseded"}
    try:
        page_id = str(uuid5(NAMESPACE_URL, f"slr-engine:search:{batch_id}:{cursor}"))
        run_id = str(uuid5(NAMESPACE_URL, f"slr-engine:source:{batch_id}:{cursor}"))
        protocol = require_frozen(db, revision)
        saved = saved_source_bytes(db, run_id)
        if saved is None:
            response = search_openalex(query, cursor, min_year=str(protocol["content"].get("min_year") or "").strip())
            raw = json.dumps(response, ensure_ascii=False).encode("utf-8")
        else:
            raw = saved
            try:
                response = json.loads(raw.decode("utf-8"))
            except (UnicodeError, ValueError) as exc:
                raise ValueError("Trang OpenAlex đã lưu không đọc được; cần kiểm tra nguồn gốc.") from exc
        if response.get("meta", {}).get("timed_out"):
            raise ValueError("OpenAlex báo truy vấn chưa hoàn tất do quá thời gian; cần thu hẹp truy vấn rồi chạy lại.")
        records = openalex_records(response)
        imported = import_records(db, project_id, revision, "OpenAlex", records,
                                  raw=raw, query=query, run_id=run_id, scope=scope)
        if imported["received"] != len(records):
            raise ValueError("Số bản ghi trang đã lưu không khớp nguồn gốc; cần kiểm tra trước khi tiếp tục.")
        next_cursor = response.get("meta", {}).get("next_cursor")
        # An empty page ends pagination even if the API returns a cursor.
        if not records:
            next_cursor = None
        now = datetime.now(timezone.utc).isoformat()
        with db.connection:
            inserted = db.connection.execute(
                "INSERT OR IGNORE INTO search_pages VALUES (?,?,?,?,?,?)",
                (page_id, batch_id, cursor, next_cursor, run_id, len(records)),
            ).rowcount
            db.connection.execute(
                "UPDATE search_batches SET cursor=?,total_reported=?,received=received+?,status=CASE WHEN status='paused' AND ? IS NOT NULL THEN 'paused' ELSE ? END,error=NULL,updated_at=? WHERE id=?",
                (next_cursor, response.get("meta", {}).get("count"), len(records) if inserted else 0,
                 next_cursor, "pending" if next_cursor else "complete", now, batch_id),
            )
        current_status = db.connection.execute("SELECT status FROM search_batches WHERE id=?", (batch_id,)).fetchone()[0]
        if next_cursor and current_status == "pending":
            enqueue(db, "openalex_page", {"batch_id": batch_id, "cursor": next_cursor})
        return {"run_id": imported["run_id"], "received": len(records), "next_cursor": next_cursor}
    except Exception as exc:
        with db.connection:
            db.connection.execute(
                "UPDATE search_batches SET status=CASE WHEN status='paused' THEN 'paused' ELSE 'incomplete' END,error=?,updated_at=? WHERE id=?",
                (str(exc), datetime.now(timezone.utc).isoformat(), batch_id),
            )
        raise


def pause_search(db, batch_id: str) -> None:
    with db.connection:
        db.connection.execute(
            "UPDATE search_batches SET status='paused',updated_at=? WHERE id=? AND status IN ('pending','incomplete')",
            (datetime.now(timezone.utc).isoformat(), batch_id),
        )


SOURCE_JOB_KINDS = {
    "OpenAlex": "openalex_page",
    "Semantic Scholar": "semantic_scholar_page",
    "PubMed": "pubmed_page",
    "EuropePMC": "europepmc_page",
    "ClinicalTrials.gov": "clinicaltrials_page",
}


def resume_search(db, batch_id: str) -> None:
    row = db.connection.execute("SELECT cursor,status,source FROM search_batches WHERE id=?", (batch_id,)).fetchone()
    if not row or not row[0] or row[1] == "complete":
        raise ValueError("Lượt tìm kiếm không thể tiếp tục.")
    with db.connection:
        db.connection.execute("UPDATE search_batches SET status='pending',error=NULL,updated_at=? WHERE id=?",
                              (datetime.now(timezone.utc).isoformat(), batch_id))
    kind = SOURCE_JOB_KINDS.get(row[2], "openalex_page")
    job_id = enqueue(db, kind, {"batch_id": batch_id, "cursor": row[0]})
    with db.connection:
        db.connection.execute(
            "UPDATE jobs SET status='pending',attempts=0,error=NULL,available_at=NULL,updated_at=? WHERE id=? AND status IN ('failed','paused','done')",
            (datetime.now(timezone.utc).isoformat(), job_id),
        )


def list_searches(db, project_id: str, revision: str) -> list[dict]:
    rows = db.connection.execute(
        "SELECT id,query,cursor,total_reported,received,status,error,updated_at,scope,source,executed_query FROM search_batches WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
        (project_id, revision),
    ).fetchall()
    return [dict(zip(("id", "query", "cursor", "reported", "received", "status", "error", "updated_at", "scope", "source", "executed_query"), row)) for row in rows]


def openalex_records(response: dict) -> list[dict]:
    records = []
    for item in response.get("results", []):
        inverse = item.get("abstract_inverted_index") or {}
        words = {}
        for word, positions in inverse.items():
            for position in positions:
                words[position] = word
        abstract = " ".join(words[position] for position in sorted(words))
        authors = [entry.get("author", {}).get("display_name", "") for entry in item.get("authorships", [])]
        location = item.get("primary_location") or {}
        source = location.get("source") or {}
        source_dict = source if isinstance(source, dict) else {}
        issn_list = source_dict.get("issn")
        issn_l = source_dict.get("issn_l")
        issns: list[str] = []
        if isinstance(issn_list, list):
            issns.extend(str(x).strip() for x in issn_list if str(x).strip())
        elif isinstance(issn_list, str) and issn_list.strip():
            issns.append(issn_list.strip())
        if isinstance(issn_l, str) and issn_l.strip() and issn_l.strip() not in issns:
            issns.append(issn_l.strip())
        biblio = item.get("biblio") if isinstance(item.get("biblio"), dict) else None
        entry = {"title": item.get("title") or item.get("display_name"), "abstract": abstract,
                 "doi": item.get("doi"), "year": item.get("publication_year"),
                 "authors": authors, "openalex_id": item.get("id"),
                 "cited_by_count": item.get("cited_by_count"),
                 "venue": source_dict.get("display_name"),
                 "url": location.get("landing_page_url") or item.get("id"),
                 "open_access": item.get("open_access"),
                 "best_oa_location": item.get("best_oa_location")}
        if issn_list is not None:
            entry["issn"] = issn_list
        if issn_l is not None:
            entry["issn_l"] = issn_l
        if issns:
            entry["issns"] = issns
        if location:
            entry["primary_location"] = location
        if biblio is not None:
            entry["biblio"] = biblio
            if biblio.get("volume"):
                entry["volume"] = str(biblio["volume"]).strip()
            fp = str(biblio.get("first_page") or "").strip()
            lp = str(biblio.get("last_page") or "").strip()
            if fp or lp:
                entry["pages"] = f"{fp}-{lp}" if fp and lp else (fp or lp)
        if "is_retracted" in item:
            entry["is_retracted"] = bool(item.get("is_retracted"))
        records.append(entry)
    return records


def list_papers(db, project_id: str, revision: str | None = None, *, include_exploratory: bool = False) -> list[dict]:
    sql = """SELECT p.id,p.title,p.abstract,p.doi,p.year,p.authors,p.retraction_status,p.retraction_source FROM papers p
             WHERE p.project_id=? AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)"""
    params = [project_id]
    if revision is not None:
        sql += """ AND EXISTS (SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                    WHERE s.paper_id=p.id AND r.project_id=p.project_id AND r.protocol_id=?
                      AND (? OR r.scope='official'))"""
        params.extend((revision, int(include_exploratory)))
    rows = db.connection.execute(sql + " ORDER BY p.rowid", params).fetchall()
    return [dict(zip(("id", "title", "abstract", "doi", "year", "authors", "retraction_status", "retraction_source"), row)) for row in rows]
