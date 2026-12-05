"""Import scholarly metadata with source provenance."""

import csv
import hashlib
import io
import json
import os
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

import bibtexparser
import httpx
import rispy
from rapidfuzz.fuzz import ratio

from slr_engine.workflows.protocol import require_frozen
from slr_engine.core.jobs import RetryLater, enqueue
from slr_engine.core.endpoints import openalex_base


def normalize_doi(value: str | None) -> str | None:
    if not value:
        return None
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip(), flags=re.I).lower() or None


def parse_import(blob: bytes, format: str) -> list[dict]:
    text = blob.decode("utf-8-sig")
    kind = format.lower()
    if kind == "csv":
        return list(csv.DictReader(io.StringIO(text)))
    if kind == "ris":
        return rispy.loads(text)
    if kind in ("bib", "bibtex"):
        library = bibtexparser.parse_string(text)
        if library.failed_blocks:
            raise ValueError("Không đọc được một hoặc nhiều mục BibTeX; kiểm tra tệp trước khi nhập.")
        return [{key: field.value for key, field in entry.fields_dict.items()} for entry in library.entries]
    raise ValueError("Chỉ hỗ trợ CSV, RIS và BibTeX.")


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


def _candidate(db, project_id: str, left: str, right: str, reason: str) -> None:
    if left == right:
        return
    left, right = sorted((left, right))
    db.connection.execute(
        "INSERT OR IGNORE INTO dedup_candidates (id,project_id,paper_a,paper_b,reason,status,created_at) VALUES (?,?,?,?,?,?,?)",
        (str(uuid4()), project_id, left, right, reason, "open", datetime.now(timezone.utc).isoformat()),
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
            db.connection.execute(
                "INSERT INTO source_runs (id,project_id,protocol_id,source,query,status,raw_path,created_at,error,scope,raw_sha256) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, project_id, revision, source.strip(), query, "complete", str(path),
                 datetime.now(timezone.utc).isoformat(), None, scope, hashlib.sha256(raw).hexdigest()),
            )
            for record in records:
                title = _value(record, "title", "primary_title", "TI", "Title", "display_name", "article_title", "document_title")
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
                authors = _value(record, "authors", "author", "AU")
                abstract = _value(record, "abstract", "AB", "Abstract")
                candidate = None
                if doi:
                    matches = db.connection.execute(
                        "SELECT id,title,year,authors FROM papers WHERE project_id=? AND doi=? AND id NOT IN (SELECT duplicate_id FROM paper_aliases)",
                        (project_id, doi),
                    ).fetchall()
                    candidate = next((r for r in matches if normalize_title(r[1]) == normalize_title(title)
                                      and (not year or not r[2] or year == normalize_year(r[2]))), None)
                else:
                    normalized_title = normalize_title(title)
                    title_prefix = normalized_title.split(" ", 1)[0] if normalized_title else ""
                    matches = db.connection.execute(
                        """SELECT p.id,p.title,p.year,p.authors FROM paper_search_index i
                           JOIN papers p ON p.id=i.paper_id
                           WHERE i.project_id=? AND i.year=? AND i.prefix=? AND i.title_norm=?
                             AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)""",
                        (project_id, year, title_prefix, normalized_title),
                    ).fetchall() if year and authors and title_prefix else []
                    candidate = next((r for r in matches if normalize_title(r[1]) == normalize_title(title)
                                      and normalize_title(r[3] or "") == normalize_title(authors)), None)
                if candidate and scope == "official":
                    prior_official = db.connection.execute("""
                        SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                        WHERE s.paper_id=? AND r.scope='official' LIMIT 1
                    """, (candidate[0],)).fetchone()
                    prior_decision = db.connection.execute(
                        "SELECT 1 FROM screening_decisions WHERE paper_id=? LIMIT 1", (candidate[0],)
                    ).fetchone()
                    if not prior_official and prior_decision:
                        # Preserve historical exploratory decisions; ask the researcher to reconcile.
                        candidate = None
                # Conflicting metadata stays separate for manual resolution.
                if candidate:
                    paper_id = candidate[0]
                    duplicates += 1
                else:
                    paper_id = str(uuid4())
                    db.connection.execute(
                        "INSERT INTO papers VALUES (?,?,?,?,?,?,?,?)",
                        (paper_id, project_id, title, abstract, doi, year, authors,
                         json.dumps(record, ensure_ascii=False, default=str)),
                    )
                    for other in matches:
                        if doi or normalize_title(other[1]) == normalize_title(title):
                            _candidate(db, project_id, paper_id, other[0],
                                       "DOI trùng nhưng metadata khác" if doi else "Tiêu đề giống nhưng tác giả khác")
                    normalized = normalize_title(title)
                    prefix = normalized.split(" ", 1)[0] if normalized else ""
                    if year and prefix:
                        similar = db.connection.execute("""
                            SELECT i.paper_id,i.title_norm FROM paper_search_index i
                            WHERE i.project_id=? AND i.year=? AND i.prefix=?
                              AND i.paper_id NOT IN (SELECT duplicate_id FROM paper_aliases)
                        """, (project_id, year, prefix)).fetchall()
                        for other_id, other_title in similar:
                            if ratio(normalized, other_title) >= 94:
                                _candidate(db, project_id, paper_id, other_id,
                                           "Tiêu đề gần giống; cần kiểm tra DOI và phiên bản")
                    _index_paper(db, project_id, paper_id, title, year)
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
                    has_decision = db.connection.execute(
                        "SELECT 1 FROM screening_decisions WHERE paper_id=? LIMIT 1", (paper_id,)
                    ).fetchone()
                    has_frozen_input = db.connection.execute(
                        "SELECT 1 FROM screening_inputs WHERE project_id=? AND protocol_id=? AND is_exploratory=0 LIMIT 1", (project_id, revision)
                    ).fetchone()
                    previous_official = db.connection.execute("""
                        SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                        WHERE s.paper_id=? AND s.id<>? AND r.scope='official' LIMIT 1
                    """, (paper_id, record_id)).fetchone()
                    first_official = scope == "official" and not previous_official
                    if (not has_decision and (scope == "official" or not previous_official)
                            and (first_official or not has_frozen_input)):
                        old = db.connection.execute(
                            "SELECT year,authors,abstract,metadata FROM papers WHERE id=?", (paper_id,)
                        ).fetchone()
                        old_year, old_authors, old_abstract = old[:3]
                        try:
                            metadata = json.loads(old[3] or "{}")
                        except (TypeError, ValueError):
                            metadata = {}
                        if not isinstance(metadata, dict):
                            metadata = {}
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
                        for key in ("url", "venue", "openalex_id", "cited_by_count", "open_access", "best_oa_location"):
                            if not metadata.get(key) and record.get(key) not in (None, "", [], {}):
                                metadata_fields[key] = record[key]
                                changed["metadata." + key] = {"old": metadata.get(key), "new": record[key]}
                        if changed:
                            metadata.update(metadata_fields)
                            db.connection.execute("UPDATE papers SET year=?,authors=?,abstract=?,metadata=? WHERE id=?",
                                (year if first_official else old_year or year,
                                 authors if first_official else old_authors or authors,
                                 abstract if first_official else old_abstract or abstract,
                                 json.dumps(metadata, ensure_ascii=False, default=str), paper_id))
                            if first_official or (not old_year and year):
                                db.connection.execute("UPDATE paper_search_index SET year=? WHERE paper_id=?", (year, paper_id))
                            db.connection.execute("INSERT INTO paper_metadata_updates VALUES (?,?,?,?,?)",
                                (str(uuid4()), paper_id, record_id, json.dumps(changed, ensure_ascii=False, default=str),
                                 datetime.now(timezone.utc).isoformat()))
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


def resume_search(db, batch_id: str) -> None:
    row = db.connection.execute("SELECT cursor,status,source FROM search_batches WHERE id=?", (batch_id,)).fetchone()
    if not row or not row[0] or row[1] == "complete":
        raise ValueError("Lượt tìm kiếm không thể tiếp tục.")
    with db.connection:
        db.connection.execute("UPDATE search_batches SET status='pending',error=NULL,updated_at=? WHERE id=?",
                              (datetime.now(timezone.utc).isoformat(), batch_id))
    kind = "semantic_scholar_page" if row[2] == "Semantic Scholar" else "openalex_page"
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
        records.append({"title": item.get("title") or item.get("display_name"), "abstract": abstract,
                        "doi": item.get("doi"), "year": item.get("publication_year"),
                        "authors": authors, "openalex_id": item.get("id"),
                        "cited_by_count": item.get("cited_by_count"),
                        "venue": source.get("display_name") if isinstance(source, dict) else None,
                        "url": location.get("landing_page_url") or item.get("id"),
                        "open_access": item.get("open_access"),
                        "best_oa_location": item.get("best_oa_location")})
    return records


def list_papers(db, project_id: str, revision: str | None = None, *, include_exploratory: bool = False) -> list[dict]:
    sql = """SELECT p.id,p.title,p.abstract,p.doi,p.year,p.authors FROM papers p
             WHERE p.project_id=? AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)"""
    params = [project_id]
    if revision is not None:
        sql += """ AND EXISTS (SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                    WHERE s.paper_id=p.id AND r.project_id=p.project_id AND r.protocol_id=?
                      AND (? OR r.scope='official'))"""
        params.extend((revision, int(include_exploratory)))
    rows = db.connection.execute(sql + " ORDER BY p.rowid", params).fetchall()
    return [dict(zip(("id", "title", "abstract", "doi", "year", "authors"), row)) for row in rows]
