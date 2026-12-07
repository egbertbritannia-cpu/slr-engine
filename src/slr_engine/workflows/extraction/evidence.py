"""Human-reviewed evidence with document provenance."""

from datetime import date, datetime, timezone
import json
import math
import re
from uuid import uuid4
from urllib.parse import urlparse

from slr_engine.workflows.extraction.documents import latest_document
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.screening.screening import current_v2

FIELDS = ("Paper", "Tool/LLM", "Dataset", "Metric", "Đối chứng", "Kết quả", "Code", "Hạn chế", "Gần RQ", "Tin cậy")


def validate_field_value(protocol_content: dict, field: str, value: str) -> None:
    custom = protocol_content.get("evidence_fields") or []
    if not custom or protocol_content.get("profile") == "SWT302 W7":
        return
    fields_by_name = {entry["name"].strip(): entry for entry in custom}
    entry = fields_by_name.get(field.strip())
    if entry is None:
        raise ValueError("Trường không có trong schema protocol.")
    val = value.strip()
    if val.upper() == "N/A":
        return
    kind = entry["type"]
    if kind == "number":
        try:
            number = float(val)
            if not math.isfinite(number):
                raise ValueError
        except ValueError as exc:
            raise ValueError("Trường này cần giá trị số.") from exc
    elif kind == "integer":
        if not re.fullmatch(r"[+-]?[0-9]+", val):
            raise ValueError("Trường này cần số nguyên hợp lệ.")
    elif kind == "boolean":
        if val.casefold() not in ("true", "false", "yes", "no", "1", "0"):
            raise ValueError("Trường này cần giá trị boolean (true/false/yes/no/1/0).")
    elif kind == "date":
        try:
            date.fromisoformat(val)
        except ValueError as exc:
            raise ValueError("Trường này cần ngày hợp lệ (YYYY-MM-DD).") from exc
    elif kind == "url":
        parsed = urlparse(val)
        if parsed.scheme not in ("https", "http") or not parsed.netloc:
            raise ValueError("Trường này cần URL http hoặc https.")
    elif kind == "select_one":
        options = [str(opt).strip() for opt in (entry.get("options") or [])]
        if val not in options:
            raise ValueError(f"Giá trị phải thuộc danh sách lựa chọn: {', '.join(options)}.")
    elif kind == "select_many":
        options = [str(opt).strip() for opt in (entry.get("options") or [])]
        if val.startswith("["):
            try:
                parsed_list = json.loads(val)
            except ValueError as exc:
                raise ValueError("Giá trị select_many phải là danh sách JSON hoặc phân tách bằng ';'.") from exc
            if (not isinstance(parsed_list, list) or not parsed_list
                    or any(not isinstance(item, str) or not item.strip() or item.strip() not in options
                           for item in parsed_list)):
                raise ValueError(f"Các lựa chọn phải thuộc danh sách: {', '.join(options)}.")
        else:
            parts = [part.strip() for part in val.split(";")]
            if not parts or any(not part or part not in options for part in parts):
                raise ValueError(f"Các lựa chọn phải thuộc danh sách: {', '.join(options)}.")


def save_evidence(db, project_id: str, revision: str, paper_id: str, field: str, value: str,
                  document_id: str | None, page: int | None, quote: str, reviewer: str,
                  *, numeric_result_verified: bool = False, specific_metric_verified: bool = False,
                  proposal_id: str | None = None, bbox_json: str | None = None,
                  study_id: str | None = None, parent_row_id: str | None = None,
                  arm_label: str | None = None, timepoint_label: str | None = None,
                  repeat_index: int | None = None) -> str:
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
    if bbox_json is not None and not isinstance(bbox_json, str):
        raise ValueError("bbox_json phải là chuỗi JSON.")
    if arm_label is not None and not isinstance(arm_label, str):
        raise ValueError("arm_label phải là chuỗi.")
    if timepoint_label is not None and not isinstance(timepoint_label, str):
        raise ValueError("timepoint_label phải là chuỗi.")
    clean_arm = arm_label.strip() or None if arm_label is not None else None
    clean_timepoint = timepoint_label.strip() or None if timepoint_label is not None else None
    if repeat_index is not None and (isinstance(repeat_index, bool) or not isinstance(repeat_index, int) or repeat_index < 0):
        raise ValueError("repeat_index phải là số nguyên không âm.")
    if study_id is not None:
        linked = db.connection.execute(
            """
            SELECT 1 FROM study_papers sp
            JOIN studies s ON s.id=sp.study_id
            WHERE sp.study_id=? AND sp.paper_id=? AND s.project_id=? AND s.protocol_id=?
            """,
            (study_id, paper_id, project_id, revision),
        ).fetchone()
        if not linked:
            raise ValueError("Study không tồn tại hoặc chưa liên kết với paper này.")
    if parent_row_id is not None:
        parent = db.connection.execute(
            "SELECT paper_id,protocol_id,study_id FROM evidence_values WHERE id=?",
            (parent_row_id,),
        ).fetchone()
        if not parent or parent[0] != paper_id or parent[1] != revision:
            raise ValueError("parent_row_id không thuộc cùng paper và protocol.")
        if study_id is not None and parent[2] is not None and parent[2] != study_id:
            raise ValueError("parent_row_id thuộc study khác.")
    config = protocol["content"].get("quality_gates") or {}
    result_field = config.get("result_field", "Kết quả")
    metric_field = config.get("metric_field", "Metric")
    if numeric_result_verified and (field != result_field or value.strip().upper() == "N/A"):
        raise ValueError("Chỉ xác nhận kết quả số cho trường Kết quả có dữ liệu.")
    if specific_metric_verified and (field != metric_field or value.strip().upper() == "N/A"):
        raise ValueError("Chỉ xác nhận metric cụ thể cho trường Metric có dữ liệu.")
    validate_field_value(protocol["content"], field, value)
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
            if bbox_json is not None:
                changed = db.connection.execute(
                    "UPDATE evidence_proposals SET status='approved',bbox_json=? WHERE id=? AND status='needs_review'",
                    (bbox_json, proposal_id),
                ).rowcount
            else:
                changed = db.connection.execute(
                    "UPDATE evidence_proposals SET status='approved' WHERE id=? AND status='needs_review'",
                    (proposal_id,),
                ).rowcount
            if not changed:
                raise ValueError("Đề xuất không còn chờ duyệt.")
        db.connection.execute(
            """
            INSERT INTO evidence_values (
                id,paper_id,protocol_id,field,value,document_id,page,quote,reviewer,created_at,
                numeric_result_verified,specific_metric_verified,proposal_id,bbox_json,
                study_id,parent_row_id,arm_label,timepoint_label,repeat_index
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (evidence_id, paper_id, revision, field.strip(), value.strip(), document_id, page,
             quote, reviewer.strip(), datetime.now(timezone.utc).isoformat(),
             int(numeric_result_verified), int(specific_metric_verified), proposal_id, bbox_json,
             study_id, parent_row_id, clean_arm, clean_timepoint, repeat_index),
        )
    return evidence_id


def evidence_for(db, paper_id: str | None, revision: str, *,
                 study_id: str | None = None, parent_row_id: str | None = None,
                 arm_label: str | None = None, timepoint_label: str | None = None,
                 repeat_index: int | None = None) -> list[dict]:
    if paper_id is None and study_id is None:
        raise ValueError("Cần paper_id hoặc study_id.")
    clauses = ["protocol_id=?"]
    params: list[object] = [revision]
    if paper_id is not None:
        clauses.append("paper_id=?")
        params.append(paper_id)
    if study_id is not None:
        clauses.append("study_id=?")
        params.append(study_id)
    if parent_row_id is not None:
        clauses.append("parent_row_id=?")
        params.append(parent_row_id)
    if arm_label is not None:
        clauses.append("arm_label=?")
        params.append(arm_label.strip())
    if timepoint_label is not None:
        clauses.append("timepoint_label=?")
        params.append(timepoint_label.strip())
    if repeat_index is not None:
        clauses.append("repeat_index=?")
        params.append(repeat_index)
    rows = db.connection.execute(
        f"""
        SELECT id,paper_id,field,value,document_id,page,quote,reviewer,created_at,proposal_id,bbox_json,
               study_id,parent_row_id,arm_label,timepoint_label,repeat_index
        FROM evidence_values
        WHERE {' AND '.join(clauses)}
        ORDER BY rowid
        """,
        tuple(params),
    ).fetchall()
    keys = ("id", "paper_id", "field", "value", "document_id", "page", "quote", "reviewer", "created_at",
            "proposal_id", "bbox_json", "study_id", "parent_row_id", "arm_label", "timepoint_label", "repeat_index")
    return [dict(zip(keys, row)) for row in rows]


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
