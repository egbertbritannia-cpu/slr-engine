"""Full-text screening suggestions, processed as resumable page segments."""

import json
from datetime import datetime, timezone
from uuid import uuid4

import httpx

from slr_engine.core.endpoints import ollama_base

from slr_engine.core.jobs import enqueue, enqueue_many
from slr_engine.core.ollama import model_identity, ollama_version
from slr_engine.workflows.screening.automation import PROMPT, PROMPT_HASH, _schema, evaluate_assessment, rules_for
from slr_engine.workflows.extraction.documents import latest_document
from slr_engine.workflows.extraction.extraction import CHUNK_SIZE
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.screening.screening import latest_decision
from slr_engine.workflows.search.usage_policies import is_ai_allowed_for_paper

V2_CHUNK_OVERLAP = 250


def _chunk_offsets(length: int, size: int = CHUNK_SIZE, overlap: int = V2_CHUNK_OVERLAP) -> list[int]:
    if length <= 0:
        return []
    if length <= size:
        return [0]
    step = max(1, size - overlap)
    offsets = []
    pos = 0
    while pos < length:
        offsets.append(pos)
        if pos + size >= length:
            break
        pos += step
    return offsets


def start_v2(db, project_id: str, revision: str, paper_id: str, model: str) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    rules_for(protocol)
    allowed, _ = is_ai_allowed_for_paper(db, project_id, paper_id)
    if not allowed:
        raise ValueError("ISSN của bài bị hạn chế AI; cần thực hiện thủ công.")
    v1 = latest_decision(db, paper_id, revision, "V1")
    doc = latest_document(db, paper_id)
    if not v1 or v1["label"] not in ("INCLUDE", "Unsure") or not doc or doc["status"] != "parsed":
        raise ValueError("Cần bài đã giữ V1 và PDF đọc được.")
    digest = model_identity(model)
    runtime_version = ollama_version()
    if not digest:
        raise ValueError("Không xác định được digest model.")
    tasks = [{"page": i, "offset": offset}
             for i, text in enumerate(doc["pages"], 1)
             for offset in _chunk_offsets(len(text))
             if text[offset:offset + CHUNK_SIZE].strip()]
    if not tasks:
        raise ValueError("Không có văn bản toàn văn để đọc.")
    run_id = str(uuid4())
    with db.connection:
        db.connection.execute("INSERT INTO v2_runs (id,project_id,protocol_id,paper_id,document_id,basis_v1_id,model,model_digest,tasks,status,created_at,ollama_version,prompt_hash) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (run_id, project_id, revision, paper_id, doc["id"], v1["id"], model, digest,
             json.dumps(tasks), "pending", datetime.now(timezone.utc).isoformat(), runtime_version, PROMPT_HASH))
        enqueue_many(db, "v2_page", [{"run_id": run_id, **task} for task in tasks])
    return run_id


def process_v2_page(db, payload: dict) -> dict:
    run_id, page, offset = payload["run_id"], int(payload["page"]), int(payload["offset"])
    key = f"{page}:{offset}"
    run = db.connection.execute("""
        SELECT project_id,protocol_id,paper_id,document_id,basis_v1_id,model,model_digest,status,tasks,ollama_version,prompt_hash
        FROM v2_runs WHERE id=?
    """, (run_id,)).fetchone()
    if not run:
        raise ValueError("Không tìm thấy lượt V2.")
    if run[7] == "paused":
        return {"status": "paused"}
    if db.connection.execute("SELECT 1 FROM v2_page_results WHERE run_id=? AND task_key=?", (run_id, key)).fetchone():
        return {"status": "already_processed"}
    allowed, _ = is_ai_allowed_for_paper(db, run[0], run[2])
    if not allowed:
        raise ValueError("ISSN của bài bị hạn chế AI; cần thực hiện thủ công.")
    v1, doc = latest_decision(db, run[2], run[1], "V1"), latest_document(db, run[2])
    if not v1 or v1["id"] != run[4] or not doc or doc["id"] != run[3] or doc["status"] != "parsed":
        raise ValueError("V1 hoặc PDF đã thay đổi; cần tạo lượt V2 mới.")
    if model_identity(run[5]) != run[6]:
        raise ValueError("Model đã thay đổi; cần tạo lượt V2 mới.")
    if not run[9] or ollama_version() != run[9] or run[10] != PROMPT_HASH:
        raise ValueError("Runtime hoặc prompt thay đổi; cần tạo lượt V2 mới.")
    if page < 1 or page > len(doc["pages"]) or offset < 0:
        raise ValueError("Trang hoặc vị trí không hợp lệ.")
    text = doc["pages"][page - 1][offset:offset + CHUNK_SIZE]
    branches, exclusions = rules_for(require_frozen(db, run[1]))
    response = httpx.post(ollama_base() + "/api/generate", json={
        "model": run[5], "stream": False, "think": False, "format": _schema(branches, exclusions),
        "options": {"temperature": 0},
        "prompt": PROMPT + "\n" + json.dumps(
            {"branches": branches, "exclusions": exclusions, "page": page, "excerpt": text},
            ensure_ascii=False),
    }, timeout=300)
    response.raise_for_status()
    raw = response.json()
    try:
        assessment = json.loads(raw["response"])
    except (KeyError, ValueError, TypeError):
        assessment = {}
    result = evaluate_assessment(branches, exclusions, assessment, "", text)
    with db.connection:
        db.connection.execute("INSERT INTO v2_page_results VALUES (?,?,?,?,?,?)",
            (run_id, key, page, json.dumps(result, ensure_ascii=False),
             json.dumps(raw, ensure_ascii=False), datetime.now(timezone.utc).isoformat()))
        count = db.connection.execute("SELECT COUNT(*) FROM v2_page_results WHERE run_id=?", (run_id,)).fetchone()[0]
        if count == len(json.loads(run[8])):
            db.connection.execute("UPDATE v2_runs SET status='completed' WHERE id=? AND status='pending'", (run_id,))
    return {"page": page, "label": result["label"]}


def v2_summary(db, run_id: str) -> dict:
    run = db.connection.execute("SELECT tasks,status,protocol_id,paper_id,document_id,basis_v1_id FROM v2_runs WHERE id=?", (run_id,)).fetchone()
    if not run:
        raise ValueError("Không tìm thấy lượt V2.")
    rows = db.connection.execute(
        "SELECT page,assessment FROM v2_page_results WHERE run_id=? ORDER BY page,task_key", (run_id,)
    ).fetchall()
    findings = [{"page": page, **json.loads(result)} for page, result in rows]
    total = len(json.loads(run[0]))
    document = latest_document(db, run[3])
    v1 = latest_decision(db, run[3], run[2], "V1")
    current = bool(document and document["id"] == run[4] and document["status"] == "parsed"
                   and v1 and v1["id"] == run[5] and v1["label"] in ("INCLUDE", "Unsure"))
    missing_pages = sum(not page.strip() for page in document["pages"]) if current else 0
    uncertain_count = bool(current and document.get("transcription") and
                           not document["transcription"]["page_count_verified"])
    full_coverage = current and not missing_pages and not uncertain_count
    summary = {"status": run[1], "processed": len(findings), "total": total,
               "complete": len(findings) == total and full_coverage,
               "all_tasks_completed": len(findings) == total,
               "missing_text_pages": missing_pages, "page_count_unverified": uncertain_count,
               "document_current": current, "label": "Unsure",
               "reason": "Chưa đọc đủ toàn văn.", "quote": "", "page": None, "findings": findings}
    if not current:
        summary["reason"] = "V1 hoặc PDF đã thay đổi, hoặc PDF không còn truy xuất được; cần tạo lượt V2 mới."
        return summary
    if len(findings) != total:
        return summary
    has_invalid = any(finding.get("invalid_output", False) for finding in findings)
    branches, exclusions = rules_for(require_frozen(db, run[2]))
    combined = {"branches": {}, "exclusions": {}}
    for group, definitions in (("branches", branches), ("exclusions", exclusions)):
        for definition in definitions:
            criterion_id = str(definition["id"])
            answers = []
            for finding in findings:
                entries = finding.get("assessment", {}).get(group, [])
                item = next((entry for entry in entries if entry.get("id") == criterion_id), None) if isinstance(entries, list) else None
                # Validation failures in a segment are never treated as negative evidence.
                if not item or finding.get("invalid_output", False):
                    answers.append({"answer": "UNKNOWN", "quote": "", "page": finding["page"]})
                else:
                    answers.append({**item, "page": finding["page"]})
            positive = next((item for item in answers if item.get("answer") == "YES"), None)
            first_no = next((item for item in answers if item.get("answer") == "NO"), None)
            if positive:
                combined[group][criterion_id] = positive
            elif group == "exclusions" and not has_invalid and first_no:
                combined[group][criterion_id] = first_no
            elif all(item.get("answer") == "NO" for item in answers):
                combined[group][criterion_id] = answers[0]
            else:
                combined[group][criterion_id] = {"answer": "UNKNOWN", "quote": "", "page": None}
    summary["criteria"] = combined
    if not full_coverage:
        summary["reason"] = "Chưa có văn bản cho toàn bộ trang hoặc chưa xác định được tổng số trang; cần người dùng đọc và kiểm tra PDF gốc."
        return summary
    exclusion = next((item for item in combined["exclusions"].values() if item["answer"] == "YES"), None)
    positive = next((item for item in combined["branches"].values() if item["answer"] == "YES"), None)
    if exclusion:
        summary.update(label="EXCLUDE", reason="Một tiêu chí loại được ghi nhận; cần reviewer kiểm tra.",
                       quote=exclusion["quote"], page=exclusion["page"])
    elif positive and all(item["answer"] == "NO" for item in combined["exclusions"].values()):
        summary.update(label="INCLUDE", reason="Có nhánh phù hợp; cần reviewer kiểm tra.",
                       quote=positive["quote"], page=positive["page"])
    else:
        summary["reason"] = "Chưa đủ căn cứ để kết luận từ toàn văn; reviewer cần xem từng đoạn."
    return summary


def set_v2_paused(db, run_id: str, paused: bool) -> None:
    run = db.connection.execute("SELECT status,tasks FROM v2_runs WHERE id=?", (run_id,)).fetchone()
    if not run or run[0] == "completed":
        raise ValueError("Lượt này không thể thay đổi trạng thái.")
    tasks = json.loads(run[1])
    count = db.connection.execute("SELECT COUNT(*) FROM v2_page_results WHERE run_id=?", (run_id,)).fetchone()[0]
    status = "paused" if paused else ("completed" if count == len(tasks) else "pending")
    with db.connection:
        db.connection.execute("UPDATE v2_runs SET status=? WHERE id=?", (status, run_id))
    if not paused and status == "pending":
        for task in tasks:
            key = f"{task['page']}:{task['offset']}"
            if not db.connection.execute("SELECT 1 FROM v2_page_results WHERE run_id=? AND task_key=?", (run_id, key)).fetchone():
                job_id = enqueue(db, "v2_page", {"run_id": run_id, **task})
                with db.connection:
                    db.connection.execute("UPDATE jobs SET status='pending',attempts=0,error=NULL,available_at=NULL,updated_at=? WHERE id=? AND status IN ('failed','paused','done')",
                                          (datetime.now(timezone.utc).isoformat(), job_id))
