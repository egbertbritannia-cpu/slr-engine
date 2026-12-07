"""Execute queued tasks. Job handlers must be idempotent."""

import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from slr_engine.core.jobs import RetryLater, _now
from slr_engine.core.store import open_store


def run_next(db, handlers: dict) -> bool:
    with db.connection:
        now = _now()
        expired = db.connection.execute(
            "SELECT id,worker_pid FROM jobs WHERE status='running' AND lease_until < ?", (now,)
        ).fetchall()
        for expired_id, worker_pid in expired:
            if worker_pid is None or not _process_alive(worker_pid):
                db.connection.execute(
                    "UPDATE jobs SET status='pending',lease_until=NULL,worker_pid=NULL WHERE id=? AND status='running'",
                    (expired_id,),
                )
                db.connection.execute("DELETE FROM resource_leases WHERE owner=?", (expired_id,))
        db.connection.execute(
            """DELETE FROM resource_leases WHERE lease_until < ?
               AND owner NOT IN (SELECT id FROM jobs WHERE status='running')""", (now,)
        )
        row = db.connection.execute(
            "SELECT id,kind,payload,attempts FROM jobs WHERE status='pending' AND (available_at IS NULL OR available_at<=?) ORDER BY rowid LIMIT 1",
            (_now(),),
        ).fetchone()
        if not row:
            return False
        job_id, kind, payload, attempts = row
        lease_end = (datetime.now(timezone.utc) + timedelta(minutes=120 if kind in ("rag_answer", "retrieval_benchmark") else 15)).isoformat()
        needs_model = kind in ("v1_paper", "v2_page", "evidence_page", "critic_evidence", "synthesis_batch", "synthesis_merge", "rag_answer", "graph_pair", "index_document", "retrieval_benchmark")
        if needs_model:
            acquired = db.connection.execute(
                "INSERT OR IGNORE INTO resource_leases (name,owner,lease_until) VALUES ('ollama',?,?)",
                (job_id, lease_end),
            ).rowcount
            if not acquired:
                return False
        changed = db.connection.execute(
            "UPDATE jobs SET status='running',attempts=attempts+1,updated_at=?,lease_until=?,worker_pid=? WHERE id=? AND status='pending'",
            (_now(), lease_end, os.getpid(), job_id),
        ).rowcount
        if not changed:
            if needs_model:
                db.connection.execute("DELETE FROM resource_leases WHERE name='ollama' AND owner=?", (job_id,))
            return False
    try:
        if kind not in handlers:
            raise ValueError(f"Không có handler cho {kind}")
        result = handlers[kind](db, json.loads(payload))
        # An explicitly enabled offline fixture can stop the worker at this
        # boundary to exercise recovery after a handler persisted its result.
        if os.environ.get("SLR_OFFLINE_TEST") == "1" and os.environ.get("SLR_TEST_PAUSE_AFTER_RESULT") == "1":
            marker = Path(os.environ["SLR_ENGINE_DATA"]) / "worker-result-paused"
            marker.write_text(job_id, encoding="utf-8")
            while marker.exists():
                time.sleep(0.1)
        with db.connection:
            db.connection.execute("UPDATE jobs SET status='done',result=?,error=NULL,updated_at=?,lease_until=NULL,worker_pid=NULL WHERE id=?",
                                  (json.dumps(result, ensure_ascii=False), _now(), job_id))
            if needs_model:
                db.connection.execute("DELETE FROM resource_leases WHERE name='ollama' AND owner=?", (job_id,))
    except Exception as exc:
        is_rate_limit = isinstance(exc, RetryLater)
        delay = exc.delay_seconds if is_rate_limit else min(60, 2 ** (attempts + 1))
        max_retries = 8 if is_rate_limit else 2
        next_attempt = (datetime.now(timezone.utc) + timedelta(seconds=delay)).isoformat()
        with db.connection:
            db.connection.execute("UPDATE jobs SET status=?,error=?,updated_at=?,lease_until=NULL,available_at=?,worker_pid=NULL WHERE id=?",
                                  ("pending" if attempts < max_retries else "failed", str(exc), _now(), next_attempt, job_id))
            if kind in ("semantic_scholar_page", "pubmed_page", "europepmc_page", "clinicaltrials_page") and attempts >= max_retries:
                batch_id = json.loads(payload).get("batch_id")
                db.connection.execute(
                    """UPDATE search_batches SET status=CASE WHEN status='paused' THEN 'paused' ELSE 'incomplete' END,
                       error=?,updated_at=? WHERE id=? AND status IN ('pending','paused')""",
                    (str(exc), _now(), batch_id),
                )
            if needs_model:
                db.connection.execute("DELETE FROM resource_leases WHERE name='ollama' AND owner=?", (job_id,))
    return True


def _process_alive(pid: int) -> bool:
    if os.name == "nt":
        import ctypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = (ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32)
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.GetExitCodeProcess.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32))
        kernel.GetExitCodeProcess.restype = ctypes.c_int
        kernel.CloseHandle.argtypes = (ctypes.c_void_p,)
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return ctypes.get_last_error() != 87  # Unknown or inaccessible: retain lease.
        try:
            code = ctypes.c_uint32()
            return not kernel.GetExitCodeProcess(handle, ctypes.byref(code)) or code.value == 259
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def reclaim_dead_workers(db) -> None:
    rows = db.connection.execute(
        "SELECT id,worker_pid FROM jobs WHERE status='running' AND worker_pid IS NOT NULL"
    ).fetchall()
    with db.connection:
        for job_id, pid in rows:
            if not _process_alive(pid):
                reclaimed = db.connection.execute(
                    "UPDATE jobs SET status='pending',lease_until=NULL,worker_pid=NULL,updated_at=? WHERE id=? AND status='running' AND worker_pid=?",
                    (_now(), job_id, pid),
                ).rowcount
                if reclaimed:
                    db.connection.execute("DELETE FROM resource_leases WHERE owner=?", (job_id,))


def main():
    from slr_engine.workflows.search.discovery import SOURCE_JOB_KINDS, process_openalex_page
    from slr_engine.workflows.search.source_adapters import (
        process_clinicaltrials_page,
        process_europepmc_page,
        process_pubmed_page,
        process_semantic_scholar_page,
    )
    from slr_engine.ai.rag import process_rag
    from slr_engine.ai.evidence_graph import process_graph_pair
    from slr_engine.ai.retrieval import process_document_index
    from slr_engine.ai.evaluation.retrieval_evaluation import process_retrieval_evaluation
    from slr_engine.workflows.screening.automation import process_v1_paper
    from slr_engine.workflows.extraction.extraction import process_evidence_page
    from slr_engine.ai.agents.critic import process_critique
    from slr_engine.workflows.search.snowball import process_snowball_page
    from slr_engine.workflows.screening.v2 import process_v2_page
    from slr_engine.workflows.synthesis.synthesis import process_synthesis_batch, process_synthesis_merge
    from slr_engine.core.jobs import enqueue

    root = Path(os.environ.get("SLR_ENGINE_DATA", Path.home() / "SLR-Engine"))
    handlers = {
        "openalex_page": process_openalex_page,
        "semantic_scholar_page": process_semantic_scholar_page,
        "pubmed_page": process_pubmed_page,
        "europepmc_page": process_europepmc_page,
        "clinicaltrials_page": process_clinicaltrials_page,
        "rag_answer": process_rag,
        "graph_pair": process_graph_pair,
        "index_document": process_document_index,
        "retrieval_benchmark": process_retrieval_evaluation,
        "v1_paper": process_v1_paper,
        "evidence_page": process_evidence_page,
        "critic_evidence": process_critique,
        "snowball_page": process_snowball_page,
        "v2_page": process_v2_page,
        "synthesis_batch": process_synthesis_batch,
        "synthesis_merge": process_synthesis_merge,
    }
    with open_store(root) as db:
        reclaim_dead_workers(db)
        # Repair unfinished scheduling from versions that queued work incrementally.
        from slr_engine.core.jobs import enqueue_many
        with db.connection:
            for run_id, paper_ids in db.connection.execute(
                "SELECT id,paper_ids FROM screening_runs WHERE status='pending'"
            ).fetchall():
                enqueue_many(db, "v1_paper", [{"run_id": run_id, "paper_id": paper_id} for paper_id in json.loads(paper_ids)])
            for run_id, task_keys in db.connection.execute(
                "SELECT id,task_keys FROM evidence_extraction_runs WHERE status='pending'"
            ).fetchall():
                enqueue_many(db, "evidence_page", [{"run_id": run_id, **task} for task in json.loads(task_keys)])
            for run_id, tasks in db.connection.execute(
                "SELECT id,tasks FROM v2_runs WHERE status='pending'"
            ).fetchall():
                enqueue_many(db, "v2_page", [{"run_id": run_id, **task} for task in json.loads(tasks)])
            for run_id, batches in db.connection.execute(
                "SELECT id,batches FROM synthesis_runs WHERE status='pending'"
            ).fetchall():
                enqueue_many(db, "synthesis_batch", [{"run_id": run_id, "batch_index": index}
                                                       for index in range(len(json.loads(batches)))])
        while True:
            for batch_id, cursor, source in db.connection.execute(
                "SELECT id,cursor,source FROM search_batches WHERE status='pending' AND cursor IS NOT NULL"
            ).fetchall():
                kind = SOURCE_JOB_KINDS.get(source, "openalex_page")
                enqueue(db, kind, {"batch_id": batch_id, "cursor": cursor})
            for batch_id, cursor in db.connection.execute(
                "SELECT id,cursor FROM citation_batches WHERE status='pending' AND cursor<>''"
            ).fetchall():
                enqueue(db, "snowball_page", {"batch_id": batch_id, "cursor": cursor})
            if not run_next(db, handlers):
                time.sleep(2)


if __name__ == "__main__":
    main()
