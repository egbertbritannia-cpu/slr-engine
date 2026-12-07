"""Persistent queue, scoped to a single local worker."""

import hashlib
import json
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from uuid import uuid4


class RetryLater(Exception):
    def __init__(self, message: str, delay_seconds: int):
        super().__init__(message)
        self.delay_seconds = max(1, delay_seconds)


def _now():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def interactive_model_lease(db):
    """Share the Ollama concurrency limit with persistent worker jobs."""
    owner = "interactive:" + str(uuid4())
    expiry = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
    with db.connection:
        db.connection.execute(
            """DELETE FROM resource_leases WHERE lease_until < ?
               AND owner NOT IN (SELECT id FROM jobs WHERE status='running')""", (_now(),)
        )
        acquired = db.connection.execute(
            "INSERT OR IGNORE INTO resource_leases (name,owner,lease_until) VALUES ('ollama',?,?)",
            (owner, expiry),
        ).rowcount
    if not acquired:
        raise ValueError("Model đang xử lý tác vụ khác; vui lòng thử lại khi tác vụ hoàn tất.")
    try:
        yield
    finally:
        with db.connection:
            db.connection.execute("DELETE FROM resource_leases WHERE name='ollama' AND owner=?", (owner,))


def enqueue_many(db, kind: str, payloads: list[dict]) -> None:
    """Insert jobs in the caller's transaction using stable idempotency keys."""
    now = _now()
    rows = []
    for payload in payloads:
        serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        key = hashlib.sha256((kind + serialized).encode()).hexdigest()
        rows.append((str(uuid4()), kind, serialized, key, "pending", now, now))
    db.connection.executemany(
        "INSERT OR IGNORE INTO jobs (id,kind,payload,key,status,created_at,updated_at) VALUES (?,?,?,?,?,?,?)", rows
    )


def enqueue(db, kind: str, payload: dict, key: str | None = None) -> str:
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    key = key or hashlib.sha256((kind + serialized).encode()).hexdigest()
    job_id = str(uuid4())
    now = _now()
    with db.connection:
        db.connection.execute(
            "INSERT OR IGNORE INTO jobs (id,kind,payload,key,status,created_at,updated_at) VALUES (?,?,?,?,?,?,?)",
            (job_id, kind, serialized, key, "pending", now, now),
        )
        row = db.connection.execute("SELECT id FROM jobs WHERE key=?", (key,)).fetchone()
    return row[0]


def job_status(db, job_id: str) -> dict:
    row = db.connection.execute(
        "SELECT id,kind,status,result,error,attempts,created_at,updated_at FROM jobs WHERE id=?", (job_id,)
    ).fetchone()
    if not row:
        raise ValueError("Không tìm thấy công việc.")
    result = dict(zip(("id", "kind", "status", "result", "error", "attempts", "created_at", "updated_at"), row))
    if result["result"]:
        result["result"] = json.loads(result["result"])
    return result


def pause_job(db, job_id: str) -> None:
    with db.connection:
        db.connection.execute("UPDATE jobs SET status='paused',updated_at=? WHERE id=? AND status='pending'", (_now(), job_id))


def resume_job(db, job_id: str) -> None:
    with db.connection:
        db.connection.execute("UPDATE jobs SET status='pending',attempts=0,available_at=NULL,updated_at=? WHERE id=? AND status IN ('paused','failed')", (_now(), job_id))


def list_project_jobs(db, project_id: str, *, limit: int | None = None) -> list[dict]:
    if limit is not None and limit <= 0:
        return []
    owners = {
        "batch_id": {r[0] for r in db.connection.execute("SELECT id FROM search_batches WHERE project_id=?", (project_id,))},
        "run_id": {r[0] for r in db.connection.execute("SELECT id FROM screening_runs WHERE project_id=?", (project_id,))}
                  | {r[0] for r in db.connection.execute("SELECT id FROM evidence_extraction_runs WHERE project_id=?", (project_id,))}
                  | {r[0] for r in db.connection.execute("SELECT id FROM v2_runs WHERE project_id=?", (project_id,))}
                  | {r[0] for r in db.connection.execute("SELECT id FROM synthesis_runs WHERE project_id=?", (project_id,))},
    }
    owners["batch_id"] |= {r[0] for r in db.connection.execute("""
        SELECT b.id FROM citation_batches b JOIN snowball_runs r ON r.id=b.snowball_run_id
        JOIN snowball_seeds s ON s.id=r.seed_id WHERE s.project_id=?
    """, (project_id,))}
    result = []
    rows = db.connection.execute(
        "SELECT id,kind,payload,status,error,attempts,updated_at FROM jobs ORDER BY rowid DESC"
    ).fetchall()
    for job_id, kind, raw, status, error, attempts, updated in rows:
        payload = json.loads(raw)
        if payload.get("project_id") != project_id and not any(payload.get(key) in ids for key, ids in owners.items()):
            continue
        result.append({"id": job_id, "kind": kind, "status": status, "error": error,
                       "attempts": attempts, "updated_at": updated, "payload": payload})
        if limit is not None and len(result) >= limit:
            break
    return result
