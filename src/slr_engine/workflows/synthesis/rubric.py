"""Four-question SWT302 research quality rubric."""

import json
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.synthesis.synthesis import validate_evidence

QUESTIONS = {
    "design": "Nêu rõ thiết kế, các phép so sánh và số lần chạy?",
    "dataset": "Nêu rõ dataset và cỡ mẫu?",
    "baseline": "Có baseline hoặc đối chứng?",
    "metric": "Metric có định nghĩa và cách đo?",
}


def save_rubric(db, project_id: str, revision: str, paper_id: str, evidence_id: str,
                answers: dict, reviewer: str) -> str:
    if require_frozen(db, revision)["project_id"] != project_id or not reviewer.strip():
        raise ValueError("Cần protocol và reviewer hợp lệ.")
    if set(answers) != set(QUESTIONS):
        raise ValueError("Cần trả lời cả bốn câu rubric.")
    source_ids = []
    score = 0
    for key in QUESTIONS:
        answer = answers[key]
        if not isinstance(answer, dict) or answer.get("answer") not in ("YES", "NO"):
            raise ValueError("Mỗi câu phải có trả lời YES hoặc NO.")
        sources = answer.get("evidence_ids", [])
        if not isinstance(sources, list) or not all(isinstance(value, str) for value in sources):
            raise ValueError("Danh sách nguồn rubric không hợp lệ.")
        if answer["answer"] == "YES":
            if not sources:
                raise ValueError("Câu trả lời YES cần bằng chứng hỗ trợ.")
            score += 1
        source_ids.extend(sources)
    if evidence_id in source_ids:
        raise ValueError("Ô Tin cậy không thể tự làm bằng chứng cho rubric.")
    validate_evidence(db, project_id, revision, source_ids + [evidence_id])
    source_rows = db.connection.execute(
        "SELECT id,paper_id,field,value FROM evidence_values WHERE id=?", (evidence_id,)
    ).fetchone()
    rating = "Cao" if score >= 3 else "Vừa" if score == 2 else "Thấp"
    if not source_rows or source_rows[1] != paper_id or source_rows[2] != "Tin cậy" or source_rows[3].strip().casefold() != rating.casefold():
        raise ValueError(f"Cần ô Tin cậy hiện tại với giá trị {rating}.")
    for source_id in source_ids:
        source = db.connection.execute("SELECT paper_id FROM evidence_values WHERE id=?", (source_id,)).fetchone()
        if not source or source[0] != paper_id:
            raise ValueError("Bằng chứng rubric phải thuộc cùng paper.")
    rubric_id = str(uuid4())
    with db.connection:
        db.connection.execute("INSERT INTO rubric_assessments VALUES (?,?,?,?,?,?,?,?)",
            (rubric_id, project_id, revision, paper_id, evidence_id, json.dumps(answers, ensure_ascii=False),
             reviewer.strip(), datetime.now(timezone.utc).isoformat()))
    return rubric_id
