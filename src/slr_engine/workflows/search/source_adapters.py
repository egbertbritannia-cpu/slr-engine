"""Additional research sources feeding the existing discovery ledger."""

import json
import os
from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid4, uuid5

import httpx

from slr_engine.core.endpoints import semantic_scholar_base
from slr_engine.core.jobs import RetryLater, enqueue
from slr_engine.workflows.search.boolean_ast import parse_boolean_query, to_s2
from slr_engine.workflows.search.discovery import import_records, saved_source_bytes, start_openalex_search
from slr_engine.workflows.protocol import require_frozen

FIELDS = "paperId,externalIds,title,abstract,year,citationCount,isOpenAccess,openAccessPdf,venue,authors"


def start_source_search(db, project_id: str, revision: str, source: str, query: str,
                        *, reviewer: str = "", reason: str = "", scope: str = "official") -> str:
    if source == "OpenAlex":
        return start_openalex_search(db, project_id, revision, query, reviewer=reviewer, reason=reason, scope=scope)
    if source != "Semantic Scholar" or scope not in ("official", "exploratory"):
        raise ValueError("Nguồn hoặc phạm vi tìm kiếm không hợp lệ.")
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id or not query.strip():
        raise ValueError("Cần protocol và truy vấn hợp lệ.")
    approved = (protocol["content"].get("source_queries") or {}).get(source) or protocol["content"].get("search_string", "")
    if query.strip() != approved.strip() and (not reviewer.strip() or not reason.strip()):
        raise ValueError("Truy vấn bổ sung cần người duyệt và lý do.")
    executed_query = to_s2(parse_boolean_query(query))
    batch_id, authorization_id = str(uuid4()), str(uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute(
            "INSERT INTO search_authorizations VALUES (?,?,?,?,?,?,?,?)",
            (authorization_id, project_id, revision, query.strip(), "main",
             reviewer.strip() or protocol["approved_by"] or "", reason.strip() or "Theo protocol đã duyệt", now),
        )
        db.connection.execute(
            """INSERT INTO search_batches
               (id,project_id,protocol_id,query,cursor,status,created_at,updated_at,authorization_id,scope,source,executed_query)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (batch_id, project_id, revision, query.strip(), "*", "pending", now, now,
             authorization_id, scope, source, executed_query),
        )
    enqueue(db, "semantic_scholar_page", {"batch_id": batch_id, "cursor": "*"})
    return batch_id


def process_semantic_scholar_page(db, payload: dict) -> dict:
    batch_id, cursor = payload["batch_id"], payload["cursor"]
    batch = db.connection.execute(
        "SELECT project_id,protocol_id,query,status,cursor,scope,executed_query FROM search_batches WHERE id=? AND source='Semantic Scholar'",
        (batch_id,),
    ).fetchone()
    if not batch:
        raise ValueError("Không tìm thấy lượt Semantic Scholar.")
    saved_page = db.connection.execute(
        "SELECT run_id,received,next_cursor FROM search_pages WHERE batch_id=? AND cursor=?",
        (batch_id, cursor),
    ).fetchone()
    if saved_page:
        return {"run_id": saved_page[0], "received": saved_page[1], "next_cursor": saved_page[2]}
    project_id, revision, query, status, expected_cursor, scope, executed_query = batch
    if status != "pending" or cursor != expected_cursor:
        return {"status": status if status != "pending" else "superseded"}
    try:
        run_id = str(uuid5(NAMESPACE_URL, f"slr-engine:semantic-source:{batch_id}:{cursor}"))
        page_id = str(uuid5(NAMESPACE_URL, f"slr-engine:semantic-page:{batch_id}:{cursor}"))
        raw = saved_source_bytes(db, run_id)
        if raw is None:
            protocol = require_frozen(db, revision)
            params = {"query": executed_query or to_s2(parse_boolean_query(query)), "fields": FIELDS}
            if cursor != "*":
                params["token"] = cursor
            if protocol["content"].get("min_year"):
                params["year"] = str(protocol["content"]["min_year"]) + "-"
            key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
            response = httpx.get(semantic_scholar_base() + "/graph/v1/paper/search/bulk", params=params,
                                 headers={"x-api-key": key} if key else {}, timeout=30)
            response.raise_for_status()
            result = response.json()
            raw = json.dumps(result, ensure_ascii=False).encode("utf-8")
        else:
            result = json.loads(raw.decode("utf-8"))
        items = result.get("data")
        if not isinstance(items, list):
            raise ValueError("Semantic Scholar thiếu danh sách dữ liệu.")
        records = []
        for item in items:
            if not isinstance(item, dict):
                records.append({})
                continue
            location = item.get("openAccessPdf") or {}
            url = location.get("url") if isinstance(location, dict) else None
            identifiers = item.get("externalIds") or {}
            records.append({
                "title": item.get("title"), "abstract": item.get("abstract"),
                "doi": identifiers.get("DOI") if isinstance(identifiers, dict) else None,
                "year": item.get("year"), "authors": [a.get("name", "") for a in item.get("authors") or [] if isinstance(a, dict)],
                "semantic_scholar_id": item.get("paperId"), "venue": item.get("venue"),
                "cited_by_count": item.get("citationCount"),
                "open_access": {"is_oa": bool(item.get("isOpenAccess") or url)},
                "best_oa_location": {"pdf_url": url},
            })
        imported = import_records(db, project_id, revision, "Semantic Scholar", records,
                                  raw=raw, query=query, run_id=run_id, scope=scope)
        next_cursor = str(result["token"]) if result.get("token") and items else None
        if next_cursor == cursor:
            raise ValueError("Semantic Scholar trả cursor lặp lại.")
        now = datetime.now(timezone.utc).isoformat()
        with db.connection:
            inserted = db.connection.execute(
                "INSERT OR IGNORE INTO search_pages VALUES (?,?,?,?,?,?)",
                (page_id, batch_id, cursor, next_cursor, run_id, len(items)),
            ).rowcount
            db.connection.execute(
                """UPDATE search_batches SET cursor=?,total_reported=?,received=received+?,
                   status=CASE WHEN status='paused' AND ? IS NOT NULL THEN 'paused' ELSE ? END,
                   error=NULL,updated_at=? WHERE id=?""",
                (next_cursor, result.get("total"), len(items) if inserted else 0, next_cursor,
                 "pending" if next_cursor else "complete", now, batch_id),
            )
        return {"run_id": imported["run_id"], "received": len(items), "next_cursor": next_cursor}
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 429 or status >= 500:
            retry_after = exc.response.headers.get("Retry-After", "")
            delay = min(300, max(1, int(retry_after))) if retry_after.isdigit() else 30
            with db.connection:
                db.connection.execute(
                    "UPDATE search_batches SET error=?,updated_at=? WHERE id=?",
                    (f"Semantic Scholar HTTP {status}; thử lại sau {delay} giây.",
                     datetime.now(timezone.utc).isoformat(), batch_id),
                )
            raise RetryLater(f"Semantic Scholar HTTP {status}", delay) from exc
        with db.connection:
            db.connection.execute(
                "UPDATE search_batches SET status='incomplete',error=?,updated_at=? WHERE id=?",
                (f"Semantic Scholar HTTP {status}", datetime.now(timezone.utc).isoformat(), batch_id),
            )
        raise
    except Exception as exc:
        with db.connection:
            db.connection.execute(
                "UPDATE search_batches SET status=CASE WHEN status='paused' THEN 'paused' ELSE 'incomplete' END,error=?,updated_at=? WHERE id=?",
                (str(exc), datetime.now(timezone.utc).isoformat(), batch_id),
            )
        raise
