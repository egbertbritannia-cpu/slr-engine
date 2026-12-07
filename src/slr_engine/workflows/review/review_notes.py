"""Researcher-reviewed scope and limitations of the review."""

from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.protocol import require_frozen

CATEGORIES = {
    "coverage": "Độ phủ và nguồn chưa tìm",
    "language": "Ngôn ngữ và giới hạn tìm kiếm",
    "publication_bias": "Thiên lệch công bố và loại tài liệu",
    "access": "Hạn chế truy xuất toàn văn",
    "retraction_override": "Xác nhận xử lý bài bị rút (retracted)",
    "other": "Hạn chế khác",
}


def save_review_note(db, project_id: str, revision: str, category: str, note: str, reviewer: str) -> str:
    if require_frozen(db, revision)["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    if category not in CATEGORIES or not note.strip() or not reviewer.strip():
        raise ValueError("Cần loại hạn chế, nội dung và người duyệt.")
    note_id = str(uuid4())
    with db.connection:
        db.connection.execute("INSERT INTO review_notes VALUES (?,?,?,?,?,?,?)",
            (note_id, project_id, revision, category, note.strip(), reviewer.strip(),
             datetime.now(timezone.utc).isoformat()))
    return note_id


def list_review_notes(db, project_id: str, revision: str) -> list[dict]:
    rows = db.connection.execute("""
        SELECT id,category,note,reviewer,created_at FROM review_notes
        WHERE project_id=? AND protocol_id=? ORDER BY rowid
    """, (project_id, revision)).fetchall()
    return [dict(zip(("id", "category", "note", "reviewer", "created_at"), row)) for row in rows]
