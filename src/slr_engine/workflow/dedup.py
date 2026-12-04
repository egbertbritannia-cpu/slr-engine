"""Auditable decisions about ambiguous duplicate candidates."""

from datetime import datetime, timezone
from uuid import uuid4


def list_candidates(db, project_id: str) -> list[dict]:
    rows = db.connection.execute("""
        SELECT c.id,c.paper_a,a.title,c.paper_b,b.title,c.reason,c.status,c.resolution
        FROM dedup_candidates c JOIN papers a ON a.id=c.paper_a JOIN papers b ON b.id=c.paper_b
        WHERE c.project_id=? ORDER BY c.rowid
    """, (project_id,)).fetchall()
    return [dict(zip(("id", "paper_a", "title_a", "paper_b", "title_b", "reason", "status", "resolution"), row))
            for row in rows]


def resolve_candidate(db, project_id: str, candidate_id: str, action: str, reviewer: str) -> None:
    row = db.connection.execute(
        "SELECT paper_a,paper_b,status FROM dedup_candidates WHERE id=? AND project_id=?",
        (candidate_id, project_id),
    ).fetchone()
    if not row or row[2] != "open" or action not in ("keep_both", "keep_a", "keep_b") or not reviewer.strip():
        raise ValueError("Quyết định khử trùng không hợp lệ.")
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        if action != "keep_both":
            canonical, duplicate = (row[0], row[1]) if action == "keep_a" else (row[1], row[0])
            # Do not hide already reviewed work or attached source documents.
            for table in ("screening_decisions", "documents", "evidence_values"):
                if db.connection.execute(f"SELECT 1 FROM {table} WHERE paper_id=? LIMIT 1", (duplicate,)).fetchone():
                    raise ValueError("Paper đã có quyết định hoặc bằng chứng; cần xử lý thủ công trước khi gộp.")
            for table in ("contribution_decisions", "contribution_evidence"):
                if db.connection.execute(
                    f"SELECT 1 FROM {table} WHERE paper_id=? AND status<>'pending' LIMIT 1", (duplicate,)
                ).fetchone():
                    raise ValueError("Paper đã có đóng góp được xử lý; cần phân xử trước khi gộp.")
            if db.connection.execute("SELECT 1 FROM paper_aliases WHERE duplicate_id IN (?,?)", (canonical, duplicate)).fetchone():
                raise ValueError("Một paper đã được gộp; tạo lại danh sách ứng viên.")
            related = db.connection.execute("""
                SELECT id,paper_a,paper_b,reason FROM dedup_candidates
                WHERE project_id=? AND status='open' AND id<>? AND (paper_a=? OR paper_b=?)
            """, (project_id, candidate_id, duplicate, duplicate)).fetchall()
            for related_id, paper_a, paper_b, reason in related:
                other = paper_b if paper_a == duplicate else paper_a
                if other == canonical or db.connection.execute(
                    "SELECT 1 FROM paper_aliases WHERE duplicate_id=?", (other,)
                ).fetchone():
                    continue
                left, right = sorted((canonical, other))
                db.connection.execute("""
                    INSERT OR IGNORE INTO dedup_candidates (id,project_id,paper_a,paper_b,reason,status,created_at)
                    VALUES (?,?,?,?,?,'open',?)
                """, (str(uuid4()), project_id, left, right,
                       f"Cần xem sau khi gộp; ứng viên trước {related_id}: {reason}", now))
            moved = db.connection.execute("SELECT id FROM source_records WHERE paper_id=?", (duplicate,)).fetchall()
            for (record_id,) in moved:
                db.connection.execute("INSERT INTO dedup_links VALUES (?,?,?,?,?,?,?)",
                    (str(uuid4()), record_id, duplicate, canonical, "EC-D: gộp sau phân xử", reviewer.strip(), now))
            db.connection.execute("UPDATE source_records SET paper_id=? WHERE paper_id=?", (canonical, duplicate))
            db.connection.execute("UPDATE contribution_items SET paper_id=? WHERE paper_id=?", (canonical, duplicate))
            db.connection.execute("UPDATE contribution_decisions SET paper_id=? WHERE paper_id=? AND status='pending'", (canonical, duplicate))
            db.connection.execute("UPDATE contribution_evidence SET paper_id=? WHERE paper_id=? AND status='pending'", (canonical, duplicate))
            db.connection.execute("INSERT INTO paper_aliases VALUES (?,?,?,?)", (duplicate, canonical, candidate_id, now))
            db.connection.execute(
                "UPDATE dedup_candidates SET status='superseded',resolved_by=?,resolution=?,resolved_at=? WHERE status='open' AND id<>? AND (paper_a=? OR paper_b=?)",
                (reviewer.strip(), "Paper đã được gộp", now, candidate_id, duplicate, duplicate),
            )
        db.connection.execute(
            "UPDATE dedup_candidates SET status='resolved',resolved_by=?,resolution=?,resolved_at=? WHERE id=?",
            (reviewer.strip(), action, now, candidate_id),
        )
