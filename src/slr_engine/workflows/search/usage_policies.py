"""Per-ISSN AI usage policies and paper ISSN extraction."""

import json
import re
from datetime import datetime, timezone
from uuid import uuid4

_ISSN_RE = re.compile(r"^(?:issn[:\s]+)?(\d{4})[-\s]?(\d{3}[\dxX])$", re.I)
_EMBEDDED_ISSN_RE = re.compile(r"(?<![0-9A-Za-z])\d{4}[-\s]?\d{3}[\dxX](?![0-9A-Za-z])")


def normalize_issn(value: str | None) -> str:
    if not isinstance(value, str):
        raise ValueError("ISSN không hợp lệ.")
    cleaned = value.strip().replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    match = _ISSN_RE.fullmatch(cleaned)
    if not match:
        raise ValueError("ISSN không hợp lệ.")
    return f"{match.group(1)}-{match.group(2).upper()}"


def set_issn_policy(db, project_id: str, issn: str, *, ai_allowed: bool,
                    publisher: str = "", note: str = "", reviewer: str) -> str:
    if not db.connection.execute("SELECT 1 FROM projects WHERE id=?", (project_id,)).fetchone():
        raise ValueError("Không tìm thấy dự án.")
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Cần người duyệt chính sách ISSN.")
    norm_issn = normalize_issn(issn)
    now = datetime.now(timezone.utc).isoformat()
    pub_text = (publisher or "").strip()
    note_text = (note or "").strip()
    allowed_int = 1 if ai_allowed else 0
    existing = db.connection.execute(
        "SELECT id FROM source_usage_policies WHERE project_id=? AND issn=?",
        (project_id, norm_issn),
    ).fetchone()
    with db.connection:
        if existing:
            policy_id = existing[0]
            db.connection.execute(
                """UPDATE source_usage_policies
                   SET publisher=?, ai_allowed=?, note=?, reviewer=?, created_at=?
                   WHERE id=?""",
                (pub_text, allowed_int, note_text, reviewer.strip(), now, policy_id),
            )
        else:
            policy_id = str(uuid4())
            db.connection.execute(
                """INSERT INTO source_usage_policies
                   (id, project_id, issn, publisher, ai_allowed, note, reviewer, created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (policy_id, project_id, norm_issn, pub_text, allowed_int, note_text, reviewer.strip(), now),
            )
    return policy_id


def list_issn_policies(db, project_id: str) -> list[dict]:
    rows = db.connection.execute(
        """SELECT id, project_id, issn, publisher, ai_allowed, note, reviewer, created_at
           FROM source_usage_policies WHERE project_id=? ORDER BY issn, id""",
        (project_id,),
    ).fetchall()
    return [
        {
            "id": row[0],
            "project_id": row[1],
            "issn": row[2],
            "publisher": row[3] or "",
            "ai_allowed": bool(row[4]),
            "note": row[5] or "",
            "reviewer": row[6],
            "created_at": row[7],
        }
        for row in rows
    ]


def _collect_issn_tokens(raw_value: object, out: list[str], seen: set[str]) -> None:
    if raw_value is None:
        return
    if isinstance(raw_value, (list, tuple, set)):
        for item in raw_value:
            _collect_issn_tokens(item, out, seen)
        return
    if not isinstance(raw_value, str):
        return
    for part in re.split(r"[,;]+", raw_value):
        token = part.strip()
        if not token:
            continue
        try:
            norm = normalize_issn(token)
        except ValueError:
            for found in _EMBEDDED_ISSN_RE.findall(token):
                try:
                    norm = normalize_issn(found)
                except ValueError:
                    continue
                if norm not in seen:
                    seen.add(norm)
                    out.append(norm)
            continue
        if norm not in seen:
            seen.add(norm)
            out.append(norm)


def extract_paper_issns(metadata: dict) -> list[str]:
    if not isinstance(metadata, dict):
        return []
    found: list[str] = []
    seen: set[str] = set()
    for key in ("issn", "issns", "eissn", "issn_l", "ISSN", "EISSN", "SN", "sn"):
        if key in metadata:
            _collect_issn_tokens(metadata.get(key), found, seen)
    for container_key in ("primary_location", "best_oa_location", "host_venue"):
        container = metadata.get(container_key)
        if not isinstance(container, dict):
            continue
        _collect_issn_tokens(container.get("issn"), found, seen)
        _collect_issn_tokens(container.get("issn_l"), found, seen)
        source = container.get("source")
        if isinstance(source, dict):
            _collect_issn_tokens(source.get("issn"), found, seen)
            _collect_issn_tokens(source.get("issn_l"), found, seen)
    locations = metadata.get("locations")
    if isinstance(locations, list):
        for loc in locations:
            if not isinstance(loc, dict):
                continue
            source = loc.get("source")
            if isinstance(source, dict):
                _collect_issn_tokens(source.get("issn"), found, seen)
                _collect_issn_tokens(source.get("issn_l"), found, seen)
    return found


def is_ai_allowed_for_paper(db, project_id: str, paper_id: str) -> tuple[bool, str | None]:
    restricted = {
        row[0]
        for row in db.connection.execute(
            "SELECT issn FROM source_usage_policies WHERE project_id=? AND ai_allowed=0",
            (project_id,),
        ).fetchall()
    }
    if not restricted:
        return True, None
    row = db.connection.execute(
        "SELECT metadata FROM papers WHERE id=? AND project_id=?",
        (paper_id, project_id),
    ).fetchone()
    if row and row[0]:
        try:
            meta = json.loads(row[0])
        except (TypeError, ValueError):
            meta = {}
        for issn in extract_paper_issns(meta):
            if issn in restricted:
                return False, issn
    raw_rows = db.connection.execute(
        """SELECT s.raw FROM source_records s
           JOIN source_runs r ON r.id=s.run_id
           WHERE s.paper_id=? AND r.project_id=?""",
        (paper_id, project_id),
    ).fetchall()
    for (raw_text,) in raw_rows:
        if not raw_text:
            continue
        try:
            raw_meta = json.loads(raw_text)
        except (TypeError, ValueError):
            continue
        for issn in extract_paper_issns(raw_meta):
            if issn in restricted:
                return False, issn
    return True, None
