"""Human-reviewed evidence with document provenance."""

from datetime import datetime, timezone
import math
import re
from uuid import uuid4
from urllib.parse import urlparse

from slr_engine.workflows.extraction.documents import latest_document
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.screening.screening import current_v2

FIELDS = ("Paper", "Tool/LLM", "Dataset", "Metric", "Đối chứng", "Kết quả", "Code", "Hạn chế", "Gần RQ", "Tin cậy")


def save_evidence(db, project_id: str, revision: str, paper_id: str, field: str, value: str,
                  document_id: str | None, page: int | None, quote: str, reviewer: str,
                  *, numeric_result_verified: bool = False, specific_metric_verified: bool = False,
                  proposal_id: str | None = None) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    v2 = current_v2(db, paper_id, revision)
    if not v2 or v2["label"] != "INCLUDE":
        raise ValueError("Chỉ trích xuất paper đã được nhận ở V2.")
    if field == "Gần RQ" and v2["near_rq"] is not None:
        factors = sorted(set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", value.upper())))
        if factors != sorted(v2["near_rq"]):
            raise ValueError("Gần RQ phải khớp PICO đã duyệt ở V2; sửa quyết định V2 trước.")
    if not field.strip() or not value.strip() or not reviewer.strip():
        raise ValueError("Cần trường, giá trị và người duyệt.")
    config = protocol["content"].get("quality_gates") or {}
    result_field = config.get("result_field", "Kết quả")
    metric_field = config.get("metric_field", "Metric")
    if numeric_result_verified and (field != result_field or value.strip().upper() == "N/A"):
        raise ValueError("Chỉ xác nhận kết quả số cho trường Kết quả có dữ liệu.")
    if specific_metric_verified and (field != metric_field or value.strip().upper() == "N/A"):
        raise ValueError("Chỉ xác nhận metric cụ thể cho trường Metric có dữ liệu.")
    custom = protocol["content"].get("evidence_fields") or []
    if custom and protocol["content"].get("profile") != "SWT302 W7":
        allowed = {entry["name"]: entry["type"] for entry in custom}
        if field not in allowed:
            raise ValueError("Trường không có trong schema protocol.")
        if value.strip().upper() != "N/A":
            if allowed[field] == "number":
                try:
                    number = float(value.strip())
                    if not math.isfinite(number):
                        raise ValueError
                except ValueError as exc:
                    raise ValueError("Trường này cần giá trị số.") from exc
            if allowed[field] == "url":
                parsed = urlparse(value.strip())
                if parsed.scheme not in ("https", "http") or not parsed.netloc:
                    raise ValueError("Trường này cần URL http hoặc https.")
    document = latest_document(db, paper_id)
    if value.strip().upper() != "N/A":
        if not document or document["id"] != document_id or page is None or page < 1 or page > len(document["pages"]):
            raise ValueError("Cần PDF hiện tại và trang hợp lệ.")
        if not quote.strip() or quote not in document["pages"][page - 1]:
            raise ValueError("Đoạn dẫn phải khớp nguyên văn trang đã trích xuất.")
    evidence_id = str(uuid4())
    with db.connection:
        if proposal_id:
            proposal = db.connection.execute("""
                SELECT p.field,p.value,p.page,p.quote,r.document_id,r.basis_v2_id FROM evidence_proposals p
                JOIN evidence_extraction_runs r ON r.id=p.run_id
                WHERE p.id=? AND p.status='needs_review' AND r.project_id=?
                  AND r.protocol_id=? AND r.paper_id=?
            """, (proposal_id, project_id, revision, paper_id)).fetchone()
            if not proposal or proposal != (field, value, page, quote, document_id, v2["id"]):
                raise ValueError("Đề xuất đã thay đổi, đã duyệt hoặc không khớp bằng chứng.")
            changed = db.connection.execute(
                "UPDATE evidence_proposals SET status='approved' WHERE id=? AND status='needs_review'", (proposal_id,)
            ).rowcount
            if not changed:
                raise ValueError("Đề xuất không còn chờ duyệt.")
        db.connection.execute(
            "INSERT INTO evidence_values (id,paper_id,protocol_id,field,value,document_id,page,quote,reviewer,created_at,numeric_result_verified,specific_metric_verified,proposal_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (evidence_id, paper_id, revision, field.strip(), value.strip(), document_id, page,
             quote, reviewer.strip(), datetime.now(timezone.utc).isoformat(),
             int(numeric_result_verified), int(specific_metric_verified), proposal_id),
        )
    return evidence_id


def evidence_for(db, paper_id: str, revision: str) -> list[dict]:
    rows = db.connection.execute(
        "SELECT id,field,value,document_id,page,quote,reviewer,created_at,proposal_id FROM evidence_values WHERE paper_id=? AND protocol_id=? ORDER BY rowid",
        (paper_id, revision),
    ).fetchall()
    return [dict(zip(("id", "field", "value", "document_id", "page", "quote", "reviewer", "created_at", "proposal_id"), row)) for row in rows]


def latest_evidence_candidates(db, project_id: str, revision: str) -> list[dict]:
    rows = db.connection.execute("""
        SELECT e.id,e.field,e.value,e.document_id,e.page,e.quote,e.reviewer,e.created_at,e.proposal_id,p.title
        FROM evidence_values e JOIN papers p ON p.id=e.paper_id
        WHERE p.project_id=? AND e.protocol_id=?
          AND e.rowid=(SELECT MAX(x.rowid) FROM evidence_values x
                       WHERE x.paper_id=e.paper_id AND x.protocol_id=e.protocol_id AND x.field=e.field)
          AND EXISTS (SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                      WHERE s.paper_id=p.id AND r.protocol_id=e.protocol_id AND r.scope='official')
        ORDER BY p.title,e.field
    """, (project_id, revision)).fetchall()
    keys = ("id", "field", "value", "document_id", "page", "quote", "reviewer", "created_at", "proposal_id", "title")
    return [dict(zip(keys, row)) for row in rows]
