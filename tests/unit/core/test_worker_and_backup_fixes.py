from __future__ import annotations

import zipfile
import httpx
import pytest

from slr_engine.core.backup import restore
from slr_engine.core.jobs import list_project_jobs
from slr_engine.core.store import create_project, open_store
from slr_engine.core.worker import run_next
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.search.source_adapters import process_semantic_scholar_page, start_source_search


def test_semantic_scholar_retries_after_timeout_paginates_and_survives_three_429s(tmp_path, monkeypatch):
    monkeypatch.setenv("SLR_OFFLINE_TEST", "1")
    monkeypatch.setenv("SLR_SEMANTIC_SCHOLAR_BASE_URL", "http://127.0.0.1:19999")
    with open_store(tmp_path / "data") as db:
        pid = create_project(db, "S2 Retry")
        rev = save_draft(db, pid, {
            "profile": "Tùy chỉnh", "rq": "RQ?", "sources": ["Semantic Scholar"],
            "search_string": "vqa", "inclusion": ["in"], "exclusion": ["ex"],
            "branches": [{"id": "B1", "description": "in"}],
        })
        approve_protocol(db, rev, "reviewer")
        batch_id = start_source_search(db, pid, rev, "Semantic Scholar", "vqa")
        calls = {"n": 0}

        def fake_get(url, **kwargs):
            calls["n"] += 1
            req = httpx.Request("GET", url)
            if calls["n"] == 1:
                raise httpx.ReadTimeout("timeout", request=req)
            if calls["n"] in (2, 3, 4):
                return httpx.Response(429, headers={"Retry-After": "1"}, request=req)
            if calls["n"] == 5:
                return httpx.Response(200, json={
                    "total": 2, "token": "page-2",
                    "data": [{"paperId": "P1", "title": "Paper 1", "year": 2023}],
                }, request=req)
            return httpx.Response(200, json={
                "total": 2,
                "data": [{"paperId": "P2", "title": "Paper 2", "year": 2023}],
            }, request=req)

        monkeypatch.setattr("slr_engine.workflows.search.source_adapters.httpx.get", fake_get)
        for _ in range(6):
            db.connection.execute("UPDATE jobs SET available_at=NULL")
            assert run_next(db, {"semantic_scholar_page": process_semantic_scholar_page})
        status, received = db.connection.execute(
            "SELECT status, received FROM search_batches WHERE id=?", (batch_id,)
        ).fetchone()
        assert (status, received) == ("complete", 2)


def test_retry_workflow_job_resumes_paused_snowball_batch(tmp_path):
    from slr_engine.workflows.extraction.documents import attach_pdf
    from slr_engine.workflows.review.stages import retry_workflow_job
    from slr_engine.workflows.screening.screening import decide
    from slr_engine.workflows.search.discovery import import_records, list_papers
    from slr_engine.workflows.search.snowball import approve_seed, set_citation_paused, start_openalex_snowball
    from tests.integration.test_acceptance_core import FIXTURES, QUOTE

    with open_store(tmp_path / "snow") as db:
        pid = create_project(db, "Snowball Retry")
        rev = save_draft(db, pid, {
            "profile": "Tùy chỉnh", "rq": "RQ?", "sources": ["OpenAlex"],
            "search_string": "vqa", "inclusion": ["in"], "exclusion": ["ex"],
            "branches": [{"id": "B1", "description": "in"}],
            "snowballing": {"enabled": True},
        })
        approve_protocol(db, rev, "reviewer")
        import_records(db, pid, rev, "OpenAlex", [{
            "title": "Seed Paper", "abstract": "Seed abstract", "year": 2023,
            "openalex_id": "https://openalex.org/W12345",
        }], raw=b"raw", query="vqa")
        paper_id = list_papers(db, pid, rev)[0]["id"]
        decide(db, pid, rev, paper_id, "V1", "INCLUDE", "ok", "Seed Paper", "reviewer")
        attach_pdf(db, pid, paper_id, (FIXTURES / "source.pdf").read_bytes())
        decide(db, pid, rev, paper_id, "V2", "INCLUDE", "ok", QUOTE, "reviewer", page=1, near_rq=["P", "I", "O"])
        seed_id = approve_seed(db, pid, rev, paper_id, "reviewer", ["P", "I", "O"], 20)
        batch_id = start_openalex_snowball(db, seed_id, "fwd", "")
        set_citation_paused(db, batch_id, True)
        db.connection.execute("UPDATE jobs SET status='paused' WHERE kind='snowball_page'")
        job = next(j for j in list_project_jobs(db, pid) if j["kind"] == "snowball_page")
        retry_workflow_job(db, job)
        c_status = db.connection.execute("SELECT status FROM citation_batches WHERE id=?", (batch_id,)).fetchone()[0]
        j_status = db.connection.execute("SELECT status FROM jobs WHERE id=?", (job["id"],)).fetchone()[0]
        assert (c_status, j_status) == ("pending", "pending")


def test_failed_restore_cleans_destination_and_closes_sqlite_handle(tmp_path):
    src = tmp_path / "src_store"
    with open_store(src) as db:
        pid = create_project(db, "Backup Test")
        with db.connection:
            db.connection.execute(
                "INSERT INTO papers (id,project_id,title,metadata) VALUES ('00000000-0000-0000-0000-000000000001',?,?,'{}')",
                (pid, "T"),
            )
            db.connection.execute(
                "INSERT INTO documents VALUES ('00000000-0000-0000-0000-000000000002','00000000-0000-0000-0000-000000000001','abc','missing.pdf','parsed','[]','2026-01-01T00:00:00Z')"
            )
    bad_zip = tmp_path / "broken.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.write(src / "slr.sqlite3", "slr.sqlite3")
    dest = tmp_path / "restored"
    with pytest.raises(ValueError, match="thiếu PDF"):
        restore(bad_zip, dest)
    assert not dest.exists() or not any(dest.iterdir())
