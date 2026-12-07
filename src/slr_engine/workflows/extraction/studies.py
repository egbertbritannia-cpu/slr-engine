"""Article-to-study 1:N grouping for multi-paper studies."""

from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.protocol import require_frozen


def _validate_official_paper(db, project_id: str, revision: str, paper_id: str) -> str:
    pid = (paper_id or "").strip()
    if not pid:
        raise ValueError("Cần mã paper hợp lệ.")
    row = db.connection.execute(
        """
        SELECT p.title FROM papers p
        WHERE p.id=? AND p.project_id=?
          AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)
          AND EXISTS (
              SELECT 1 FROM source_records s
              JOIN source_runs r ON r.id=s.run_id
              WHERE s.paper_id=p.id AND r.project_id=? AND r.protocol_id=? AND r.scope='official'
          )
        """,
        (pid, project_id, project_id, revision),
    ).fetchone()
    if not row:
        raise ValueError(f"Paper {pid} không thuộc phạm vi chính thức của protocol.")
    return row[0] or ""


def create_study(
    db,
    project_id: str,
    revision: str,
    label: str,
    paper_ids: list[str],
    roles: dict[str, str] | None = None,
) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    clean_label = (label or "").strip()
    if not clean_label:
        raise ValueError("Cần tên study hợp lệ.")
    if not paper_ids:
        raise ValueError("Cần ít nhất một paper để tạo study.")
    clean_ids: list[str] = []
    seen: set[str] = set()
    for paper_id in paper_ids:
        pid = (paper_id or "").strip()
        if not pid:
            raise ValueError("Cần mã paper hợp lệ.")
        if pid in seen:
            raise ValueError(f"Danh sách paper bị trùng: {pid}.")
        seen.add(pid)
        clean_ids.append(pid)
    if roles is not None:
        unknown = {str(k).strip() for k in roles} - seen
        if unknown:
            raise ValueError("Vai trò chứa paper không nằm trong danh sách study.")
    for pid in clean_ids:
        _validate_official_paper(db, project_id, revision, pid)
    resolved_roles: list[tuple[str, str]] = []
    for idx, pid in enumerate(clean_ids):
        if roles and pid in roles:
            role = (roles[pid] or "").strip()
        else:
            role = "primary" if idx == 0 else "companion"
        if not role:
            raise ValueError("Vai trò paper trong study không được để trống.")
        resolved_roles.append((pid, role))
    study_id = str(uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute(
            "INSERT INTO studies (id,project_id,protocol_id,label,created_at) VALUES (?,?,?,?,?)",
            (study_id, project_id, revision, clean_label, now),
        )
        for pid, role in resolved_roles:
            db.connection.execute(
                "INSERT INTO study_papers (study_id,paper_id,role,created_at) VALUES (?,?,?,?)",
                (study_id, pid, role, now),
            )
    return study_id


def link_paper_to_study(db, study_id: str, paper_id: str, role: str = "companion") -> None:
    clean_role = (role or "").strip()
    if not clean_role:
        raise ValueError("Vai trò paper trong study không được để trống.")
    study = db.connection.execute(
        "SELECT project_id,protocol_id FROM studies WHERE id=?",
        (study_id,),
    ).fetchone()
    if not study:
        raise ValueError("Không tìm thấy study.")
    project_id, revision = study
    _validate_official_paper(db, project_id, revision, paper_id)
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute(
            """
            INSERT INTO study_papers (study_id,paper_id,role,created_at)
            VALUES (?,?,?,?)
            ON CONFLICT(study_id,paper_id) DO UPDATE SET role=excluded.role
            """,
            (study_id, paper_id.strip(), clean_role, now),
        )


def ensure_default_study(db, project_id: str, revision: str, paper_id: str) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    title = _validate_official_paper(db, project_id, revision, paper_id)
    pid = paper_id.strip()
    existing = db.connection.execute(
        """
        SELECT sp.study_id
        FROM study_papers sp
        JOIN studies s ON s.id=sp.study_id
        WHERE sp.paper_id=? AND s.project_id=? AND s.protocol_id=?
        ORDER BY s.rowid ASC, sp.rowid ASC
        LIMIT 1
        """,
        (pid, project_id, revision),
    ).fetchone()
    if existing:
        return existing[0]
    study_id = str(uuid4())
    now = datetime.now(timezone.utc).isoformat()
    label = title.strip() or pid
    with db.connection:
        db.connection.execute(
            "INSERT INTO studies (id,project_id,protocol_id,label,created_at) VALUES (?,?,?,?,?)",
            (study_id, project_id, revision, label, now),
        )
        db.connection.execute(
            "INSERT INTO study_papers (study_id,paper_id,role,created_at) VALUES (?,?,?,?)",
            (study_id, pid, "primary", now),
        )
    return study_id


def list_studies(db, project_id: str, revision: str) -> list[dict]:
    study_rows = db.connection.execute(
        """
        SELECT id,project_id,protocol_id,label,created_at
        FROM studies
        WHERE project_id=? AND protocol_id=?
        ORDER BY rowid
        """,
        (project_id, revision),
    ).fetchall()
    paper_rows = db.connection.execute(
        """
        SELECT sp.study_id,sp.paper_id,sp.role,sp.created_at,p.title
        FROM study_papers sp
        JOIN studies s ON s.id=sp.study_id
        JOIN papers p ON p.id=sp.paper_id
        WHERE s.project_id=? AND s.protocol_id=?
        ORDER BY s.rowid, sp.rowid
        """,
        (project_id, revision),
    ).fetchall()
    by_study: dict[str, list[dict]] = {}
    for study_id, paper_id, role, created_at, title in paper_rows:
        by_study.setdefault(study_id, []).append({
            "paper_id": paper_id,
            "role": role,
            "title": title,
            "created_at": created_at,
        })
    return [
        {
            "id": study_id,
            "project_id": proj_id,
            "protocol_id": prot_id,
            "label": label,
            "created_at": created_at,
            "papers": by_study.get(study_id, []),
        }
        for study_id, proj_id, prot_id, label, created_at in study_rows
    ]
