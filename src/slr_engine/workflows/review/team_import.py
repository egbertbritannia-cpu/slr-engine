"""Exchange team contributions through versioned, reviewable JSON bundles."""

import hashlib
import json
import re
from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid4, uuid5

from slr_engine.workflows.search.discovery import import_records
from slr_engine.workflows.extraction.documents import latest_document
from slr_engine.workflows.extraction.evidence import FIELDS, save_evidence, validate_field_value
from slr_engine.workflows.extraction.xlsx_io import parse_extraction_workbook
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.screening.screening import current_v2, decide, latest_decision


def export_contribution(db, project_id: str, revision: str, member: str) -> bytes:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id or not member.strip():
        raise ValueError("Cần protocol và tên thành viên.")
    papers = db.connection.execute("""
        SELECT DISTINCT p.id,p.title,p.abstract,p.doi,p.year,p.authors,p.metadata
        FROM papers p JOIN source_records s ON s.paper_id=p.id JOIN source_runs r ON r.id=s.run_id
        WHERE p.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY p.id
    """, (project_id, revision)).fetchall()
    records = []
    for row in papers:
        paper = dict(zip(("id", "title", "abstract", "doi", "year", "authors"), row[:6]))
        try:
            metadata = json.loads(row[6] or "{}")
        except (TypeError, ValueError):
            metadata = {}
        if isinstance(metadata, dict):
            for key in ("url", "venue", "openalex_id", "cited_by_count", "open_access", "best_oa_location"):
                if key in metadata:
                    paper[key] = metadata[key]
        records.append(paper)
    decisions = []
    evidence = []
    for paper in records:
        source_rows = db.connection.execute("""
            SELECT r.id,r.source,r.query,r.created_at,s.raw FROM source_records s
            JOIN source_runs r ON r.id=s.run_id WHERE s.paper_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY s.rowid
        """, (paper["id"], revision)).fetchall()
        provenance = []
        for run_id, source, query, created_at, raw in source_rows:
            if source.startswith("contribution:"):
                try:
                    inherited = json.loads(raw).get("source_provenance", [])
                except (TypeError, ValueError, AttributeError):
                    inherited = []
                provenance.extend(item for item in inherited if isinstance(item, dict))
                continue
            seed = db.connection.execute("""
                SELECT r.direction,p.doi FROM snowball_runs r
                JOIN snowball_seeds s ON s.id=r.seed_id JOIN papers p ON p.id=s.paper_id
                WHERE r.source_run_id=? OR r.id IN (
                    SELECT b.snowball_run_id FROM citation_pages cp
                    JOIN citation_batches b ON b.id=cp.batch_id WHERE cp.source_run_id=?
                ) LIMIT 1
            """, (run_id, run_id)).fetchone()
            provenance.append({"database": source, "query": query, "retrieved_date": created_at,
                               "source": f"snowball-{seed[0]}" if seed else "search",
                               "seed": (seed[1] or "") if seed else ""})
        paper["source_provenance"] = provenance
        for stage in ("V1", "V2"):
            decision = latest_decision(db, paper["id"], revision, stage)
            if decision:
                if stage == "V2" and not current_v2(db, paper["id"], revision):
                    raise ValueError(f"Quyết định V2 của {paper['title']} đã cũ; cần duyệt lại trước khi xuất đóng góp.")
                decisions.append({"record_id": paper["id"], "stage": stage, **decision})
        rows = db.connection.execute("""
            SELECT e.field,e.value,e.page,e.quote,e.reviewer,d.sha256,e.document_id,
                   e.numeric_result_verified,e.specific_metric_verified
            FROM evidence_values e LEFT JOIN documents d ON d.id=e.document_id
            WHERE e.paper_id=? AND e.protocol_id=?
              AND e.rowid=(SELECT MAX(x.rowid) FROM evidence_values x
                           WHERE x.paper_id=e.paper_id AND x.protocol_id=e.protocol_id AND x.field=e.field)
            ORDER BY e.rowid
        """, (paper["id"], revision)).fetchall()
        document = latest_document(db, paper["id"]) if rows else None
        v2 = current_v2(db, paper["id"], revision) if rows else None
        if not v2 or v2["label"] != "INCLUDE":
            continue
        for field, value, page, quote, reviewer, digest, document_id, numeric, metric in rows:
            if (not document or document["status"] != "parsed"
                    or (value.strip().upper() != "N/A" and document_id != document["id"])):
                raise ValueError(f"Bằng chứng của {paper['title']} đã cũ; cần duyệt lại trước khi xuất đóng góp.")
            if field == "Gần RQ" and v2["near_rq"] is not None:
                factors = set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", value.upper()))
                if factors != set(v2["near_rq"]):
                    raise ValueError(f"Trường Gần RQ của {paper['title']} cần duyệt lại theo quyết định V2.")
            evidence.append({"record_id": paper["id"], "field": field, "value": value,
                             "page": page, "quote": quote, "reviewer": reviewer, "document_sha256": digest,
                             "numeric_result_verified": bool(numeric), "specific_metric_verified": bool(metric)})
    return json.dumps({"version": 1, "member": member.strip(), "protocol_hash": protocol["hash"],
                       "records": records, "decisions": decisions, "evidence": evidence},
                      ensure_ascii=False, indent=2).encode("utf-8")


def import_contribution(db, project_id: str, revision: str, blob: bytes) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    try:
        bundle = json.loads(blob.decode("utf-8-sig"))
        member = bundle["member"].strip()
        records, decisions, evidence = bundle["records"], bundle["decisions"], bundle["evidence"]
    except (UnicodeError, ValueError, TypeError, KeyError, AttributeError) as exc:
        raise ValueError("Gói đóng góp không hợp lệ.") from exc
    if bundle.get("version") != 1 or bundle.get("protocol_hash") != protocol["hash"] or not member:
        raise ValueError("Gói có protocol hoặc phiên bản không tương thích.")
    if not isinstance(records, list) or not isinstance(decisions, list) or not isinstance(evidence, list):
        raise ValueError("Gói thiếu danh sách dữ liệu.")
    if not records:
        raise ValueError("Gói đóng góp cần ít nhất một bản ghi nguồn.")
    ids = [r.get("id") for r in records if isinstance(r, dict)]
    if len(ids) != len(records) or len(set(ids)) != len(ids) or any(not x for x in ids):
        raise ValueError("Mã bản ghi thiếu hoặc trùng.")
    for record in records:
        provenance = record.get("source_provenance", [])
        if not isinstance(provenance, list) or any(
            not isinstance(item, dict) or any(not isinstance(item.get(key, ""), str)
                                              for key in ("database", "query", "retrieved_date", "source", "seed"))
            for item in provenance
        ):
            raise ValueError("Thông tin nguồn trong gói đóng góp không hợp lệ.")
    for item in decisions:
        if not isinstance(item, dict) or item.get("record_id") not in ids or item.get("stage") not in ("V1", "V2") or item.get("label") not in ("INCLUDE", "EXCLUDE", "Unsure", "UNAVAILABLE") or not item.get("reason") or not item.get("reviewer"):
            raise ValueError("Quyết định trong gói không hợp lệ.")
        if item.get("near_rq") is not None and (
            not isinstance(item["near_rq"], list) or any(value not in ("P", "I", "C", "O") for value in item["near_rq"])
        ):
            raise ValueError("Gần RQ trong gói không hợp lệ.")
        page = item.get("document_page")
        if page is not None and (isinstance(page, bool) or not isinstance(page, int) or page < 1):
            raise ValueError("Số trang quyết định trong gói không hợp lệ.")
    for item in evidence:
        if not isinstance(item, dict) or item.get("record_id") not in ids or not item.get("field") or not item.get("value") or not item.get("reviewer"):
            raise ValueError("Bằng chứng trong gói không hợp lệ.")
        if any(not isinstance(item.get(key, False), bool) for key in ("numeric_result_verified", "specific_metric_verified")):
            raise ValueError("Cờ xác nhận bằng chứng trong gói không hợp lệ.")
    digest = hashlib.sha256(blob).hexdigest()
    existing = db.connection.execute(
        "SELECT id FROM contributions WHERE project_id=? AND protocol_id=? AND sha256=?",
        (project_id, revision, digest),
    ).fetchone()
    if existing:
        return existing[0]
    run_id = str(uuid5(NAMESPACE_URL, f"slr-engine:contribution:{project_id}:{revision}:{digest}"))
    contribution_id = str(uuid4())

    def save_contribution(imported_run_id: str) -> None:
        local = db.connection.execute(
            "SELECT paper_id FROM source_records WHERE run_id=? ORDER BY rowid", (imported_run_id,)
        ).fetchall()
        if len(local) != len(records):
            raise ValueError("Không đối chiếu được bản ghi từ gói; kiểm tra tiêu đề của từng bản ghi.")
        mapping = dict(zip(ids, (row[0] for row in local)))
        db.connection.execute("INSERT INTO contributions VALUES (?,?,?,?,?,?,?)",
            (contribution_id, project_id, revision, member, digest, run_id, datetime.now(timezone.utc).isoformat()))
        for external_id, paper_id in mapping.items():
            db.connection.execute("INSERT INTO contribution_items VALUES (?,?,?)", (contribution_id, external_id, paper_id))
        for item in decisions:
            db.connection.execute("INSERT INTO contribution_decisions (id,contribution_id,paper_id,stage,label,reason,quote,reviewer,status,near_rq,document_page) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (str(uuid4()), contribution_id, mapping[item["record_id"]], item["stage"], item["label"],
                 item["reason"], item.get("quote", ""), item["reviewer"], "pending", json.dumps(item.get("near_rq") or []), item.get("document_page")))
        for item in evidence:
            db.connection.execute("INSERT INTO contribution_evidence (id,contribution_id,paper_id,field,value,document_sha256,page,quote,reviewer,status,numeric_result_verified,specific_metric_verified) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (str(uuid4()), contribution_id, mapping[item["record_id"]], item["field"], item["value"],
                 item.get("document_sha256"), item.get("page"), item.get("quote", ""), item["reviewer"], "pending",
                 int(item.get("numeric_result_verified", False)), int(item.get("specific_metric_verified", False))))

    import_records(db, project_id, revision, f"contribution:{member}", records,
                   raw=blob, query="team import", run_id=run_id, on_import=save_contribution)
    return contribution_id


def accept_contribution_decision(db, contribution_id: str, decision_id: str) -> str:
    row = db.connection.execute("""
        SELECT c.project_id,c.protocol_id,d.paper_id,d.stage,d.label,d.reason,d.quote,d.reviewer,d.status,d.near_rq,d.document_page
        FROM contribution_decisions d JOIN contributions c ON c.id=d.contribution_id
        WHERE c.id=? AND d.id=?
    """, (contribution_id, decision_id)).fetchone()
    if not row or row[8] != "pending":
        raise ValueError("Không tìm thấy quyết định đang chờ.")
    old = latest_decision(db, row[2], row[1], row[3])
    if old and old["label"] != row[4]:
        raise ValueError("Quyết định xung đột với nhãn đã có. Cần phân xử thủ công.")
    if old and row[3] == "V2" and sorted(old.get("near_rq") or []) != sorted(json.loads(row[9] or "[]")):
        raise ValueError("Các yếu tố PICO xung đột với quyết định hiện tại. Cần phân xử.")
    accepted = old["id"] if old else decide(db, *row[:2], row[2], row[3], row[4], row[5], row[6], row[7],
                                             near_rq=json.loads(row[9] or "[]"), page=row[10])
    with db.connection:
        db.connection.execute("UPDATE contribution_decisions SET status='accepted' WHERE id=?", (decision_id,))
    return accepted


def accept_contribution_evidence(db, contribution_id: str, evidence_id: str) -> str:
    row = db.connection.execute("""
        SELECT c.project_id,c.protocol_id,e.paper_id,e.field,e.value,e.document_sha256,e.page,e.quote,e.reviewer,e.status,
               e.numeric_result_verified,e.specific_metric_verified
        FROM contribution_evidence e JOIN contributions c ON c.id=e.contribution_id WHERE c.id=? AND e.id=?
    """, (contribution_id, evidence_id)).fetchone()
    if not row or row[9] != "pending":
        raise ValueError("Không tìm thấy bằng chứng đang chờ.")
    existing = db.connection.execute(
        "SELECT value FROM evidence_values WHERE paper_id=? AND protocol_id=? AND field=? ORDER BY rowid DESC LIMIT 1",
        (row[2], row[1], row[3]),
    ).fetchone()
    if existing and existing[0] != row[4]:
        raise ValueError("Giá trị xung đột với bằng chứng đã có; cần phân xử thủ công.")
    document = latest_document(db, row[2])
    if row[4].upper() != "N/A" and (not document or document["sha256"] != row[5]):
        raise ValueError("Cần nhập đúng PDF gốc trước khi duyệt bằng chứng.")
    accepted = save_evidence(db, row[0], row[1], row[2], row[3], row[4],
                             document["id"] if document else None, row[6], row[7], row[8],
                             numeric_result_verified=bool(row[10]), specific_metric_verified=bool(row[11]))
    with db.connection:
        db.connection.execute("UPDATE contribution_evidence SET status='accepted' WHERE id=?", (evidence_id,))
    return accepted


def resolve_contribution_item(db, contribution_id: str, item_id: str, kind: str,
                              action: str, reviewer: str, reason: str) -> None:
    if kind not in ("decision", "evidence") or action not in ("keep_existing", "use_imported"):
        raise ValueError("Loại hoặc hành động phân xử không hợp lệ.")
    if not reviewer.strip() or not reason.strip():
        raise ValueError("Cần người phân xử và lý do.")
    contribution = db.connection.execute(
        "SELECT project_id,protocol_id FROM contributions WHERE id=?", (contribution_id,)
    ).fetchone()
    if not contribution:
        raise ValueError("Không tìm thấy gói đóng góp.")
    table = "contribution_decisions" if kind == "decision" else "contribution_evidence"
    row = db.connection.execute(
        f"SELECT * FROM {table} WHERE id=? AND contribution_id=? AND status='pending'",
        (item_id, contribution_id),
    ).fetchone()
    if not row:
        raise ValueError("Không tìm thấy đóng góp đang chờ.")
    if action == "use_imported":
        if kind == "decision":
            # A new human decision preserves the older one in the audit trail.
            decide(db, contribution[0], contribution[1], row[2], row[3], row[4],
                   f"Phân xử: {reason.strip()} | Nguồn: {row[5]}", row[6], reviewer,
                   near_rq=json.loads(row[9] or "[]"), page=row[10])
        else:
            document = latest_document(db, row[2])
            if row[4].upper() != "N/A" and (not document or document["sha256"] != row[5]):
                raise ValueError("Cần đúng PDF gốc trước khi chọn bằng chứng nhập.")
            save_evidence(db, contribution[0], contribution[1], row[2], row[3], row[4],
                          document["id"] if document else None, row[6], row[7], reviewer,
                          numeric_result_verified=bool(row[10]), specific_metric_verified=bool(row[11]))
    with db.connection:
        db.connection.execute(f"UPDATE {table} SET status=? WHERE id=? AND status='pending'",
                              ("accepted" if action == "use_imported" else "resolved_existing", item_id))
        db.connection.execute("INSERT INTO conflict_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
            (str(uuid4()), contribution[0], contribution[1], f"contribution_{kind}", item_id,
             action, reason.strip(), reviewer.strip(), datetime.now(timezone.utc).isoformat()))


def _parse_xlsx_page(raw_page, paper_id: str, field: str, page_count: int) -> int:
    if isinstance(raw_page, bool) or raw_page is None or str(raw_page).strip() == "":
        raise ValueError(f"Thiếu số trang cho trường {field} của bài {paper_id}.")
    try:
        if isinstance(raw_page, float):
            if not raw_page.is_integer():
                raise ValueError
            page = int(raw_page)
        elif isinstance(raw_page, int):
            page = raw_page
        else:
            page_str = str(raw_page).strip()
            if not re.fullmatch(r"[0-9]+", page_str):
                raise ValueError
            page = int(page_str)
    except ValueError as exc:
        raise ValueError(f"Số trang không hợp lệ cho trường {field} của bài {paper_id}.") from exc
    if page < 1 or page > page_count:
        raise ValueError(f"Số trang ngoài phạm vi PDF cho trường {field} của bài {paper_id}.")
    return page


def import_extraction_workbook(db, project_id: str, revision: str, blob: bytes, member: str) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    member_name = member.strip()
    if not member_name:
        raise ValueError("Cần tên thành viên.")

    parsed = parse_extraction_workbook(blob)
    schema = parsed.get("schema") or {}
    if schema.get("protocol_hash") != protocol["hash"]:
        raise ValueError("Workbook không khớp hash protocol đã duyệt.")
    rows = parsed.get("rows") or []
    if not rows:
        raise ValueError("Workbook không có dữ liệu trích xuất.")
    if "paper_id" not in rows[0] or "document_id" not in rows[0]:
        raise ValueError("Workbook thiếu cột paper_id hoặc document_id.")

    custom = protocol["content"].get("evidence_fields") or []
    if custom and protocol["content"].get("profile") != "SWT302 W7":
        allowed_fields = [item["name"].strip() for item in custom]
    else:
        allowed_fields = list(FIELDS)
    valid_columns = {"paper_id", "title", "document_id"}
    for name in allowed_fields:
        valid_columns.update((name, f"{name}_page", f"{name}_quote", f"{name}_reviewer"))
    unknown_columns = [col for col in rows[0] if col not in valid_columns]
    if unknown_columns:
        raise ValueError(f"Workbook có cột không thuộc schema protocol: {', '.join(unknown_columns)}.")

    staged: list[tuple[str, str, str, str, int | None, str, str]] = []
    paper_ids: list[str] = []
    for row in rows:
        paper_id = str(row.get("paper_id") or "").strip()
        if not paper_id:
            raise ValueError("Dòng trong workbook thiếu paper_id.")
        official = db.connection.execute("""
            SELECT 1 FROM papers p
            JOIN source_records s ON s.paper_id=p.id
            JOIN source_runs r ON r.id=s.run_id
            WHERE p.id=? AND p.project_id=? AND r.protocol_id=? AND r.scope='official'
              AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)
            LIMIT 1
        """, (paper_id, project_id, revision)).fetchone()
        if not official:
            raise ValueError(f"Paper {paper_id} không thuộc phạm vi chính thức của protocol.")
        v2 = current_v2(db, paper_id, revision)
        if not v2 or v2["label"] != "INCLUDE":
            raise ValueError(f"Paper {paper_id} chưa được nhận ở V2 INCLUDE.")
        document = latest_document(db, paper_id)
        doc_id_cell = str(row.get("document_id") or "").strip()
        if (not document or document["status"] != "parsed" or document["integrity"] != "verified"
                or doc_id_cell != document["id"]):
            raise ValueError(f"document_id của bài {paper_id} không khớp PDF hiện tại.")

        paper_ids.append(paper_id)
        for field in allowed_fields:
            raw_val = row.get(field)
            val = str(raw_val).strip() if raw_val is not None else ""
            if not val:
                continue
            reviewer_val = str(row.get(f"{field}_reviewer") or "").strip() or member_name
            if field == "Gần RQ" and v2["near_rq"] is not None:
                factors = sorted(set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", val.upper())))
                if factors != sorted(v2["near_rq"]):
                    raise ValueError(f"Gần RQ của bài {paper_id} phải khớp PICO đã duyệt ở V2.")
            validate_field_value(protocol["content"], field, val)
            if val.upper() == "N/A":
                staged.append((paper_id, field, val, document["sha256"], None,
                               str(row.get(f"{field}_quote") or ""), reviewer_val))
            else:
                page = _parse_xlsx_page(row.get(f"{field}_page"), paper_id, field, len(document["pages"]))
                quote = str(row.get(f"{field}_quote") or "")
                if not quote.strip() or quote not in document["pages"][page - 1]:
                    raise ValueError(f"Đoạn dẫn của trường {field} (bài {paper_id}) không khớp nguyên văn trang {page}.")
                staged.append((paper_id, field, val, document["sha256"], page, quote, reviewer_val))

    if not staged:
        raise ValueError("Workbook không có dữ liệu bằng chứng nào để nhập.")

    digest = hashlib.sha256(blob).hexdigest()
    existing = db.connection.execute(
        "SELECT id FROM contributions WHERE project_id=? AND protocol_id=? AND sha256=?",
        (project_id, revision, digest),
    ).fetchone()
    if existing:
        return existing[0]

    run_id = str(uuid5(NAMESPACE_URL, f"slr-engine:contribution:{project_id}:{revision}:{digest}"))
    contribution_id = str(uuid4())
    directory = db.artifact_dir(project_id) / "sources"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{run_id}.raw"
    path.write_bytes(blob)
    now = datetime.now(timezone.utc).isoformat()
    unique_papers = list(dict.fromkeys(paper_ids))
    try:
        with db.connection:
            db.connection.execute(
                "INSERT INTO source_runs (id,project_id,protocol_id,source,query,status,raw_path,created_at,error,scope,raw_sha256) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, project_id, revision, f"contribution:{member_name}", "xlsx import",
                 "complete", str(path), now, None, "official", digest),
            )
            db.connection.execute(
                "INSERT INTO contributions (id,project_id,protocol_id,member,sha256,source_run_id,created_at) VALUES (?,?,?,?,?,?,?)",
                (contribution_id, project_id, revision, member_name, digest, run_id, now),
            )
            for paper_id in unique_papers:
                record_id = str(uuid4())
                raw_record = json.dumps({"paper_id": paper_id, "source_provenance": []}, ensure_ascii=False)
                db.connection.execute(
                    "INSERT INTO source_records (id,run_id,paper_id,raw) VALUES (?,?,?,?)",
                    (record_id, run_id, paper_id, raw_record),
                )
                db.connection.execute(
                    "INSERT INTO dedup_links (id,source_record_id,original_paper_id,canonical_paper_id,reason,reviewer,created_at) VALUES (?,?,?,?,?,?,?)",
                    (str(uuid4()), record_id, None, paper_id, "EC-D: khớp metadata", None, now),
                )
                db.connection.execute(
                    "INSERT INTO contribution_items (contribution_id,external_id,paper_id) VALUES (?,?,?)",
                    (contribution_id, paper_id, paper_id),
                )
            for paper_id, field, val, doc_sha, page, quote, reviewer_val in staged:
                db.connection.execute(
                    "INSERT INTO contribution_evidence (id,contribution_id,paper_id,field,value,document_sha256,page,quote,reviewer,status,numeric_result_verified,specific_metric_verified) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (str(uuid4()), contribution_id, paper_id, field, val, doc_sha,
                     page, quote, reviewer_val, "pending", 0, 0),
                )
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return contribution_id
