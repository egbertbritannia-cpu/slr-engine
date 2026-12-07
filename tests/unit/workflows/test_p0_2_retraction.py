"""Unit tests for P0-2 automated retraction status screening."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.quality import readiness
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.review.review_notes import save_review_note
from slr_engine.workflows.review.stages import record_review
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers, openalex_records
from slr_engine.workflows.search.retraction import check_retraction, load_retraction_csv
from tests.integration.test_acceptance_core import FIXTURES, QUOTE


def _init_study(tmp_path):
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does QA support heritage?",
        "sources": ["OpenAlex", "Semantic Scholar"],
        "search_string": "heritage QA",
        "inclusion": ["Heritage study"],
        "exclusion": ["Agriculture"],
        "branches": [{"id": "B1", "description": "heritage QA"}],
        "crosscheck": {"v1_ratio": 0.0, "evidence_ratio": 0.0, "evidence_min_papers": 0},
        "quality_gates": {
            "min_papers": 1,
            "tool_ratio": 0.0,
            "numeric_ratio": 0.0,
            "limitations_ratio": 0.0,
            "require_metric": False,
        },
        "snowballing": {"enabled": False},
        "synthesis": {"require_counter_search": False},
    }
    db = open_store(tmp_path)
    project = create_project(db, "Retraction test")
    revision = save_draft(db, project, content)
    approve_protocol(db, revision, "researcher")
    return db, project, revision


def test_check_retraction_openalex_flags_and_missing():
    assert check_retraction("10.1000/a", {"is_retracted": True}) == ("retracted", "openalex")
    assert check_retraction("10.1000/a", {"is_retracted": False}) == ("clear", "openalex")
    assert check_retraction("10.1000/a", {}) == ("unknown", None)
    assert check_retraction("10.1000/a", None) == ("unknown", None)
    assert check_retraction(None, {"is_retracted": None}) == ("unknown", None)


def test_openalex_records_captures_is_retracted_only_when_present():
    response = {
        "results": [
            {"id": "https://openalex.org/W1", "title": "Retracted Work", "doi": "https://doi.org/10.1000/ret1", "publication_year": 2023, "is_retracted": True},
            {"id": "https://openalex.org/W2", "title": "Clear Work", "doi": "https://doi.org/10.1000/clr1", "publication_year": 2023, "is_retracted": False},
            {"id": "https://openalex.org/W3", "title": "Legacy Work", "doi": "https://doi.org/10.1000/unk1", "publication_year": 2023},
        ]
    }
    records = openalex_records(response)
    assert records[0]["is_retracted"] is True
    assert records[1]["is_retracted"] is False
    assert "is_retracted" not in records[2]


def test_retraction_watch_csv_and_sqlite_lookup(tmp_path, monkeypatch):
    csv_path = tmp_path / "retraction_watch.csv"
    csv_path.write_text(
        "Record ID,OriginalPaperDOI,RetractionDOI,DOI\n"
        "1,https://doi.org/10.1000/ORIG-1,10.1000/RET-NOTE-1,\n"
        "2,,,doi:10.1000/GENERIC-2\n",
        encoding="utf-8",
    )
    assert check_retraction("10.1000/orig-1", lookup_path=csv_path) == ("retracted", "retraction_watch")
    assert check_retraction("10.1000/ret-note-1", lookup_path=csv_path) == ("retracted", "retraction_watch")
    assert check_retraction("https://dx.doi.org/10.1000/generic-2", lookup_path=csv_path) == ("retracted", "retraction_watch")
    assert check_retraction("10.1000/clean", lookup_path=csv_path) == ("unknown", None)
    # Retraction Watch overrides OpenAlex is_retracted=False when matched
    assert check_retraction("10.1000/orig-1", {"is_retracted": False}, lookup_path=csv_path) == ("retracted", "retraction_watch")

    sqlite_path = tmp_path / "retractions.sqlite"
    count = load_retraction_csv(csv_path, sqlite_path)
    assert count == 3
    with sqlite3.connect(str(sqlite_path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM retractions").fetchone()[0] == 3

    monkeypatch.setenv("SLR_RETRACTION_DB", str(sqlite_path))
    assert check_retraction("10.1000/ORIG-1") == ("retracted", "retraction_watch")
    assert check_retraction("10.1000/not-retracted", {"is_retracted": False}) == ("clear", "openalex")
    assert check_retraction("10.1000/not-retracted") == ("unknown", None)

    # Updating sqlite via load_retraction_csv invalidates in-process cache
    csv_path.write_text("OriginalPaperDOI\n10.1000/NEW-ONE\n", encoding="utf-8")
    assert load_retraction_csv(csv_path, sqlite_path) == 1
    assert check_retraction("10.1000/new-one") == ("retracted", "retraction_watch")
    assert check_retraction("10.1000/orig-1") == ("unknown", None)


def test_import_records_persists_upgrades_and_lists_retraction_fields(tmp_path):
    with _init_study(tmp_path / "data")[0] as db:
        project = db.connection.execute("SELECT id FROM projects").fetchone()[0]
        revision = db.connection.execute("SELECT id FROM protocol_versions").fetchone()[0]

        rec_unknown = {"title": "Study One", "abstract": "Abs 1", "doi": "10.1000/s1", "year": 2023, "authors": ["Author A"]}
        rec_clear = {"title": "Study Two", "abstract": "Abs 2", "doi": "10.1000/s2", "year": 2023, "authors": ["Author B"], "is_retracted": False}
        rec_retracted = {"title": "Study Three", "abstract": "Abs 3", "doi": "10.1000/s3", "year": 2023, "authors": ["Author C"], "is_retracted": True}

        res1 = import_records(db, project, revision, "OpenAlex", [rec_unknown, rec_clear, rec_retracted], raw=b"r1")
        assert res1["created"] == 3

        papers = {p["doi"]: p for p in list_papers(db, project, revision)}
        assert len(papers) == 3  # Retracted paper is never silently deleted
        assert papers["10.1000/s1"]["retraction_status"] == "unknown"
        assert papers["10.1000/s1"]["retraction_source"] is None
        assert papers["10.1000/s2"]["retraction_status"] == "clear"
        assert papers["10.1000/s2"]["retraction_source"] == "openalex"
        assert papers["10.1000/s3"]["retraction_status"] == "retracted"
        assert papers["10.1000/s3"]["retraction_source"] == "openalex"

        # Duplicate merge upgrades: unknown -> clear, clear -> retracted, and NEVER downgrades retracted -> clear
        dup_batch = [
            {"title": "Study One", "abstract": "Abs 1", "doi": "10.1000/s1", "year": 2023, "authors": ["Author A"], "is_retracted": False},
            {"title": "Study Two", "abstract": "Abs 2", "doi": "10.1000/s2", "year": 2023, "authors": ["Author B"], "is_retracted": True},
            {"title": "Study Three", "abstract": "Abs 3", "doi": "10.1000/s3", "year": 2023, "authors": ["Author C"], "is_retracted": False},
        ]
        res2 = import_records(db, project, revision, "OpenAlex", dup_batch, raw=b"r2")
        assert res2["duplicates"] == 3

        papers_after = {p["doi"]: p for p in list_papers(db, project, revision)}
        assert papers_after["10.1000/s1"]["retraction_status"] == "clear"
        assert papers_after["10.1000/s1"]["retraction_source"] == "openalex"
        assert papers_after["10.1000/s2"]["retraction_status"] == "retracted"
        assert papers_after["10.1000/s2"]["retraction_source"] == "openalex"
        assert papers_after["10.1000/s3"]["retraction_status"] == "retracted"
        assert papers_after["10.1000/s3"]["retraction_source"] == "openalex"


def test_readiness_warns_on_retracted_v2_include_and_clears_with_override_note(tmp_path):
    db, project, revision = _init_study(tmp_path / "data")
    with db:
        records = [
            {"title": "Retracted Included", "abstract": "Heritage QA", "doi": "10.1000/ret-inc", "year": 2024, "is_retracted": True},
            {"title": "Retracted Excluded", "abstract": "Heritage QA", "doi": "10.1000/ret-exc", "year": 2024, "is_retracted": True},
        ]
        import_records(db, project, revision, "OpenAlex", records, raw=json.dumps(records).encode("utf-8"))
        papers = {p["doi"]: p for p in list_papers(db, project, revision)}
        p_inc = papers["10.1000/ret-inc"]["id"]
        p_exc = papers["10.1000/ret-exc"]["id"]

        pdf_bytes = (FIXTURES / "source.pdf").read_bytes()
        for pid in (p_inc, p_exc):
            decide(db, project, revision, pid, "V1", "INCLUDE", "Relevant", "Heritage QA", "researcher")
            attach_pdf(db, project, pid, pdf_bytes)

        decide(db, project, revision, p_inc, "V2", "INCLUDE", "Full text", QUOTE, "researcher", page=1, near_rq=["P", "I", "O"])
        decide(db, project, revision, p_exc, "V2", "EXCLUDE", "Retracted paper excluded", QUOTE, "researcher", page=1)

        snap1 = get_snapshot(db, create_snapshot(db, revision))["content"]
        state1 = readiness(snap1)
        expected_inc = f"Paper {p_inc} đã bị rút bài (retracted); cần ghi chú xử lý hoặc loại khỏi V2 INCLUDE."
        expected_exc = f"Paper {p_exc} đã bị rút bài (retracted); cần ghi chú xử lý hoặc loại khỏi V2 INCLUDE."
        assert expected_inc in state1["problems"]
        assert expected_exc not in state1["problems"]

        # Unrelated override note does NOT clear the warning
        with db.connection:
            db.connection.execute(
                "INSERT INTO review_notes VALUES (?,?,?,?,?,?,?)",
                (str(uuid4()), project, revision, "retraction_override", "Override for 10.1000/other-paper", "lead", datetime.now(timezone.utc).isoformat()),
            )
        snap2 = get_snapshot(db, create_snapshot(db, revision))["content"]
        assert expected_inc in readiness(snap2)["problems"]

        # Override via save_review_note referencing paper_id (or DOI) clears the warning
        save_review_note(
            db,
            project,
            revision,
            "retraction_override",
            f"Retained sensitivity analysis for {p_inc}",
            "lead",
        )
        snap3 = get_snapshot(db, create_snapshot(db, revision))["content"]
        assert expected_inc not in readiness(snap3)["problems"]

        # Also test clearing via DOI reference on a separate synthetic snapshot
        snap_doi = json.loads(json.dumps(snap1))
        snap_doi["review_notes"] = [{
            "id": "note-doi",
            "category": "retraction_override",
            "note": "Checked retraction notice for 10.1000/RET-INC; kept for historical context.",
            "reviewer": "lead",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }]
        assert expected_inc not in readiness(snap_doi)["problems"]
