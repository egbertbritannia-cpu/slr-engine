"""One citation-search round from reviewed seeds."""

import json
import re
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.core.jobs import enqueue
from slr_engine.workflows.extraction.documents import latest_document, mine_pdf_references
from slr_engine.workflows.search.discovery import (
    import_records,
    normalize_doi,
    normalize_title,
    openalex_get,
    openalex_records,
    parse_import,
    saved_source_bytes,
)
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.screening.screening import current_v2


def approve_seed(db, project_id: str, revision: str, paper_id: str, reviewer: str,
                 pico_matches: list[str], citations: int | None) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id or not reviewer.strip():
        raise ValueError("Cần protocol và reviewer hợp lệ.")
    v2 = current_v2(db, paper_id, revision)
    if not v2 or v2["label"] != "INCLUDE":
        raise ValueError("Seed phải được duyệt INCLUDE ở V2.")
    matches = sorted(set(pico_matches))
    if any(x not in ("P", "I", "C", "O") for x in matches):
        raise ValueError("Yếu tố PICO không hợp lệ.")
    if v2["near_rq"] is None or matches != sorted(v2["near_rq"]):
        raise ValueError("PICO của seed phải khớp quyết định V2 hiện hành.")
    if protocol["content"].get("profile") == "SWT302 W7" and len(matches) < 3:
        raise ValueError("Seed SWT302 cần khớp ít nhất 3 yếu tố PICO.")
    if protocol["content"].get("profile") == "SWT302 W7":
        records = db.connection.execute("""
            SELECT r.source,s.raw FROM source_records s JOIN source_runs r ON r.id=s.run_id
            WHERE s.paper_id=? AND r.project_id=? AND r.protocol_id=? AND r.scope='official'
        """, (paper_id, project_id, revision)).fetchall()
        has_main = False
        for source, raw in records:
            if source.startswith("snowball-"):
                continue
            if not source.startswith("contribution:"):
                has_main = True
                break
            try:
                origins = json.loads(raw).get("source_provenance", [])
            except (TypeError, ValueError, AttributeError):
                origins = []
            if any(isinstance(item, dict) and item.get("source", "search") == "search" for item in origins):
                has_main = True
                break
        if not has_main:
            raise ValueError("Mẫu SWT302 chỉ dùng seed từ phễu chính, không chọn paper mới từ snowballing cho vòng tiếp theo.")
        paper = db.connection.execute("SELECT doi FROM papers WHERE id=? AND project_id=?", (paper_id, project_id)).fetchone()
        if not paper or not paper[0]:
            raise ValueError("Mẫu SWT302 yêu cầu DOI seed để truy vết.")
    if citations is not None and citations < 0:
        raise ValueError("Số trích dẫn không hợp lệ.")
    existing = db.connection.execute(
        "SELECT id FROM snowball_seeds WHERE project_id=? AND protocol_id=? AND lower(reviewer)=lower(?)",
        (project_id, revision, reviewer.strip()),
    ).fetchone()
    if existing and protocol["content"].get("profile") == "SWT302 W7":
        raise ValueError("Reviewer đã có seed trong protocol này.")
    seed_id = str(uuid4())
    with db.connection:
        db.connection.execute(
            "INSERT INTO snowball_seeds (id,project_id,protocol_id,paper_id,reviewer,pico_matches,citations,created_at,basis_v2_id) VALUES (?,?,?,?,?,?,?,?,?)",
            (seed_id, project_id, revision, paper_id, reviewer.strip(), json.dumps(matches),
             citations, datetime.now(timezone.utc).isoformat(), v2["id"]),
        )
    return seed_id


def suggest_seeds(db, project_id: str, revision: str) -> list[dict]:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    rows = db.connection.execute("SELECT id,title,year,metadata FROM papers WHERE project_id=?", (project_id,)).fetchall()
    candidates = []
    current_year = datetime.now(timezone.utc).year
    for paper_id, title, year, raw in rows:
        if (current_v2(db, paper_id, revision) or {}).get("label") != "INCLUDE":
            continue
        decision = current_v2(db, paper_id, revision)
        evidence = db.connection.execute("""
            SELECT value FROM evidence_values WHERE paper_id=? AND protocol_id=? AND field='Gần RQ' ORDER BY rowid DESC LIMIT 1
        """, (paper_id, revision)).fetchone()
        factors = decision["near_rq"] if decision and decision["near_rq"] is not None else sorted(
            set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", (evidence[0] if evidence else "").upper()))
        )
        if len(factors) < 3:
            continue
        try:
            metadata = json.loads(raw or "{}")
            citations = metadata.get("cited_by_count")
            citations = int(citations) if citations is not None else None
            publication_year = int(year) if year else None
        except (ValueError, TypeError):
            citations, publication_year = None, None
        yearly = citations / max(1, current_year - publication_year + 1) if citations is not None and publication_year else 0
        candidates.append({"paper_id": paper_id, "title": title, "pico": factors, "citations": citations,
                           "year": publication_year, "citations_per_year": yearly})
    return sorted(candidates, key=lambda row: (
        not (row["citations"] is not None and 10 <= row["citations"] <= 200),
        not ("I" in row["pico"] and "O" in row["pico"]),
        -row["citations_per_year"], -(row["year"] or 0),
    ))


def revalidate_seed(db, project_id: str, revision: str, seed_id: str, reviewer: str, reason: str) -> None:
    protocol = require_frozen(db, revision)
    row = db.connection.execute("""
        SELECT paper_id,pico_matches FROM snowball_seeds WHERE id=? AND project_id=? AND protocol_id=?
    """, (seed_id, project_id, revision)).fetchone()
    if protocol["project_id"] != project_id or not row or not reviewer.strip() or not reason.strip():
        raise ValueError("Cần seed, protocol, người duyệt và lý do hợp lệ.")
    decision = current_v2(db, row[0], revision)
    if not decision or decision["label"] != "INCLUDE" or decision["near_rq"] is None:
        raise ValueError("Seed phải tiếp tục được nhận ở V2 với PICO đã ghi.")
    factors = sorted(set(decision["near_rq"]))
    if protocol["content"].get("profile") == "SWT302 W7" and len(factors) < 3:
        raise ValueError("Seed SWT302 cần khớp ít nhất ba yếu tố PICO.")
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute("UPDATE snowball_seeds SET pico_matches=?,basis_v2_id=? WHERE id=?", (json.dumps(factors), decision["id"], seed_id))
        db.connection.execute("INSERT INTO snowball_seed_reviews VALUES (?,?,?,?,?,?,?,?)",
            (str(uuid4()), seed_id, row[1], json.dumps(factors), decision["id"], reviewer.strip(), reason.strip(), now))


def _require_seed_current(db, seed_id: str) -> None:
    seed = db.connection.execute("""
        SELECT paper_id,protocol_id,basis_v2_id,pico_matches FROM snowball_seeds WHERE id=?
    """, (seed_id,)).fetchone()
    if not seed:
        raise ValueError("Không tìm thấy seed.")
    decision = current_v2(db, seed[0], seed[1])
    if (not decision or decision["label"] != "INCLUDE" or not seed[2] or seed[2] != decision["id"]
            or sorted(json.loads(seed[3])) != sorted(decision["near_rq"] or [])):
        raise ValueError("V2 hoặc PICO của seed đã thay đổi; cần xác nhận lại seed trước khi tiếp tục.")


def import_snowball(db, seed_id: str, direction: str, blob: bytes, format: str,
                    scanned: int, filter_text: str) -> str:
    row = db.connection.execute(
        "SELECT project_id,protocol_id,paper_id,citations FROM snowball_seeds WHERE id=?", (seed_id,)
    ).fetchone()
    if not row or direction not in ("back", "fwd") or scanned < 0:
        raise ValueError("Seed hoặc hướng tìm không hợp lệ.")
    _require_seed_current(db, seed_id)
    if row[3] is not None and row[3] > 200 and not filter_text.strip():
        raise ValueError("Seed trên 200 trích dẫn cần ghi bộ lọc P/I.")
    if db.connection.execute("SELECT 1 FROM snowball_runs WHERE seed_id=? AND direction=?", (seed_id, direction)).fetchone():
        raise ValueError("Hướng này đã có một lượt.")
    records = parse_import(blob, format)
    if scanned < len(records):
        raise ValueError("Số đã lướt không thể nhỏ hơn số bản ghi nhập.")
    # Stable IDs permit retry if the process stops between importing and linking.
    import uuid
    run_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"slr-engine:snowball:{seed_id}:{direction}"))
    result = import_records(db, row[0], row[1], f"snowball-{direction}", records, raw=blob,
                            query=filter_text, run_id=run_id)
    snowball_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"slr-engine:snowball-run:{seed_id}:{direction}"))
    with db.connection:
        db.connection.execute("INSERT OR IGNORE INTO snowball_runs VALUES (?,?,?,?,?,?,?,?,?)",
            (snowball_id, seed_id, direction, result["run_id"], filter_text.strip(),
             scanned, result["received"], "complete", datetime.now(timezone.utc).isoformat()))
    return snowball_id


def start_openalex_snowball(db, seed_id: str, direction: str, filter_text: str) -> str:
    row = db.connection.execute("""
        SELECT s.project_id,s.protocol_id,s.paper_id,s.citations,p.metadata,p.doi
        FROM snowball_seeds s JOIN papers p ON p.id=s.paper_id WHERE s.id=?
    """, (seed_id,)).fetchone()
    if not row or direction not in ("back", "fwd"):
        raise ValueError("Seed hoặc hướng không hợp lệ.")
    _require_seed_current(db, seed_id)
    if row[3] is not None and row[3] > 200 and not filter_text.strip():
        raise ValueError("Seed trên 200 trích dẫn cần bộ lọc P/I.")
    if db.connection.execute("SELECT 1 FROM snowball_runs WHERE seed_id=? AND direction=?", (seed_id, direction)).fetchone():
        raise ValueError("Hướng này đã có một lượt.")
    metadata = json.loads(row[4])
    work_id = (metadata.get("openalex_id") or "").rsplit("/", 1)[-1]
    if not re.fullmatch(r"W\d+", work_id, re.I):
        raise ValueError("Seed chưa có OpenAlex ID; hãy nhập danh sách trích dẫn thủ công.")
    run_id, batch_id = str(uuid4()), str(uuid4())
    cursor = "0" if direction == "back" else "*"
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute("INSERT INTO snowball_runs VALUES (?,?,?,?,?,?,?,?,?)",
            (run_id, seed_id, direction, None, filter_text.strip(), 0, 0, "pending", now))
        db.connection.execute("INSERT INTO citation_batches VALUES (?,?,?,?,?,?,?,?,?)",
            (batch_id, run_id, work_id, cursor, None, "pending", None, now, now))
    enqueue(db, "snowball_page", {"batch_id": batch_id, "cursor": cursor})
    return batch_id


def process_snowball_page(db, payload: dict) -> dict:
    import uuid
    batch_id, cursor = payload["batch_id"], payload["cursor"]
    row = db.connection.execute("""
        SELECT b.snowball_run_id,b.work_id,b.cursor,b.reference_ids,b.status,
               r.direction,r.filter,s.project_id,s.protocol_id,s.id
        FROM citation_batches b JOIN snowball_runs r ON r.id=b.snowball_run_id
        JOIN snowball_seeds s ON s.id=r.seed_id WHERE b.id=?
    """, (batch_id,)).fetchone()
    if not row:
        raise ValueError("Không tìm thấy lượt snowballing.")
    run_id, work_id, expected, reference_json, status, direction, filter_text, project_id, revision, seed_id = row
    if status in ("paused", "complete") or cursor != expected:
        return {"status": status}
    try:
        _require_seed_current(db, seed_id)
        source_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"slr-engine:citation-source:{batch_id}:{cursor}"))
        page_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"slr-engine:citation-page:{batch_id}:{cursor}"))
        saved = saved_source_bytes(db, source_id)
        if saved is not None:
            try:
                saved_response = json.loads(saved.decode("utf-8"))
            except (UnicodeError, ValueError) as exc:
                raise ValueError("Trang trích dẫn đã lưu không đọc được; cần kiểm tra nguồn gốc.") from exc
        else:
            saved_response = None
        refs = json.loads(reference_json) if reference_json else None
        if direction == "back":
            if refs is None:
                seed = openalex_get(f"/works/{work_id}")
                refs = [item.rsplit("/", 1)[-1] for item in seed.get("referenced_works", [])]
                if any(not re.fullmatch(r"W\d+", item, re.I) for item in refs):
                    raise ValueError("Danh sách tham chiếu có OpenAlex ID không hợp lệ.")
                with db.connection:
                    db.connection.execute("UPDATE citation_batches SET reference_ids=? WHERE id=?",
                                          (json.dumps(refs), batch_id))
            offset = int(cursor)
            selected = refs[offset:offset + 100]
            if saved_response is not None:
                response = saved_response
            elif selected:
                params = {"filter": "ids.openalex:" + "|".join(selected), "per_page": 100}
                if filter_text:
                    params["search"] = filter_text
                response = openalex_get("/works", params)
            else:
                response = {"results": [], "meta": {"count": 0}}
            if response.get("meta", {}).get("timed_out"):
                raise ValueError("OpenAlex báo truy vấn trích dẫn chưa hoàn tất do quá thời gian.")
            records = openalex_records(response)
            if not filter_text and len(records) != len(selected):
                raise ValueError("Không truy xuất đủ metadata cho danh sách tham chiếu; kiểm tra và nhập thủ công.")
            scanned = len(selected)
            next_cursor = str(offset + len(selected)) if offset + len(selected) < len(refs) else None
        else:
            params = {"filter": f"referenced_works:{work_id}", "per_page": 100, "cursor": cursor}
            if filter_text:
                params["search"] = filter_text
            response = saved_response if saved_response is not None else openalex_get("/works", params)
            if response.get("meta", {}).get("timed_out"):
                raise ValueError("OpenAlex báo truy vấn trích dẫn chưa hoàn tất do quá thời gian.")
            records = openalex_records(response)
            scanned = len(records)
            next_cursor = response.get("meta", {}).get("next_cursor") if records else None
        raw = saved if saved is not None else json.dumps(response, ensure_ascii=False).encode("utf-8")
        imported = import_records(db, project_id, revision, f"snowball-{direction}", records,
                                  raw=raw, query=filter_text, run_id=source_id)
        if imported["received"] != len(records):
            raise ValueError("Số bản ghi trang trích dẫn đã lưu không khớp nguồn gốc.")
        now = datetime.now(timezone.utc).isoformat()
        with db.connection:
            inserted = db.connection.execute("INSERT OR IGNORE INTO citation_pages VALUES (?,?,?,?,?,?,?)",
                (page_id, batch_id, cursor, next_cursor, source_id, scanned, len(records))).rowcount
            db.connection.execute("""
                UPDATE snowball_runs SET source_run_id=COALESCE(source_run_id,?),scanned=scanned+?,
                    added=added+?,status=CASE WHEN status='paused' AND ? IS NOT NULL THEN 'paused' ELSE ? END WHERE id=?
            """, (source_id, scanned if inserted else 0, imported["created"] if inserted else 0,
                  next_cursor, "pending" if next_cursor else "complete", run_id))
            db.connection.execute("""
                UPDATE citation_batches SET cursor=?,status=CASE WHEN status='paused' AND ? IS NOT NULL THEN 'paused' ELSE ? END,
                    error=NULL,updated_at=? WHERE id=?
            """, (next_cursor or "", next_cursor, "pending" if next_cursor else "complete", now, batch_id))
        state = db.connection.execute("SELECT status FROM citation_batches WHERE id=?", (batch_id,)).fetchone()[0]
        if next_cursor and state == "pending":
            enqueue(db, "snowball_page", {"batch_id": batch_id, "cursor": next_cursor})
        return {"next_cursor": next_cursor, "received": len(records)}
    except Exception as exc:
        with db.connection:
            db.connection.execute("UPDATE citation_batches SET status=CASE WHEN status='paused' THEN 'paused' ELSE 'incomplete' END,error=?,updated_at=? WHERE id=?",
                                  (str(exc), datetime.now(timezone.utc).isoformat(), batch_id))
            db.connection.execute("UPDATE snowball_runs SET status=CASE WHEN status='paused' THEN 'paused' ELSE 'incomplete' END WHERE id=?", (run_id,))
        raise


def set_citation_paused(db, batch_id: str, paused: bool) -> None:
    row = db.connection.execute(
        "SELECT cursor,status,snowball_run_id FROM citation_batches WHERE id=?", (batch_id,)
    ).fetchone()
    if not row or row[1] == "complete" or not row[0]:
        raise ValueError("Lượt này không thể thay đổi trạng thái.")
    state = "paused" if paused else "pending"
    with db.connection:
        db.connection.execute("UPDATE citation_batches SET status=?,error=NULL,updated_at=? WHERE id=?",
                              (state, datetime.now(timezone.utc).isoformat(), batch_id))
        db.connection.execute("UPDATE snowball_runs SET status=? WHERE id=?", (state, row[2]))
    if not paused:
        job_id = enqueue(db, "snowball_page", {"batch_id": batch_id, "cursor": row[0]})
        with db.connection:
            db.connection.execute(
                "UPDATE jobs SET status='pending',attempts=0,error=NULL,available_at=NULL,updated_at=? WHERE id=? AND status IN ('failed','paused','done')",
                (datetime.now(timezone.utc).isoformat(), job_id),
            )


def mine_seed_references_to_candidates(db, seed_id: str) -> list[dict]:
    row = db.connection.execute(
        """SELECT s.project_id, s.paper_id
           FROM snowball_seeds s
           JOIN papers p ON p.id=s.paper_id
           WHERE s.id=?""",
        (seed_id,),
    ).fetchone()
    if not row:
        raise ValueError("Không tìm thấy seed.")
    project_id, seed_paper_id = row
    doc = latest_document(db, seed_paper_id)
    if not doc or not doc.get("pages"):
        return []

    existing_rows = db.connection.execute(
        """SELECT doi, title FROM papers
           WHERE project_id=? AND id NOT IN (SELECT duplicate_id FROM paper_aliases)""",
        (project_id,),
    ).fetchall()
    existing_dois = {norm for doi, _ in existing_rows if (norm := normalize_doi(doi))}
    existing_titles = {norm for _, title in existing_rows if title and (norm := normalize_title(title))}

    candidates: list[dict] = []
    for ref in mine_pdf_references(doc["pages"]):
        norm_doi = normalize_doi(ref.get("doi"))
        norm_title = normalize_title(ref.get("title") or "")
        already = bool(
            (norm_doi and norm_doi in existing_dois)
            or (norm_title and norm_title in existing_titles)
        )
        candidates.append(
            {
                "seed_id": seed_id,
                "seed_paper_id": seed_paper_id,
                "raw": ref["raw"],
                "title": ref["title"],
                "year": ref["year"],
                "doi": norm_doi or ref.get("doi"),
                "already_in_project": already,
            }
        )
    return candidates
