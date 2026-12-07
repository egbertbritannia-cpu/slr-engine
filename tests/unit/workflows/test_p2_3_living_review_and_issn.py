"""Unit tests for P2-3 living review snapshot pinning, screened-primary protection, and per-ISSN AI rights."""

from __future__ import annotations

import json
import time

import pytest

from slr_engine.core.store import create_project, open_store
from slr_engine.core.worker import run_next
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import evidence_for, save_evidence
from slr_engine.workflows.extraction.extraction import process_evidence_page, start_extraction
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.quality import compute_prisma, living_review_delta
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.screening.automation import (
    approve_pilot,
    create_screening_run,
    freeze_screening_input,
    pending_living_v1_papers,
    process_v1_paper,
    save_reference,
    start_pilot,
)
from slr_engine.workflows.screening.screening import current_v2, decide, latest_decision
from slr_engine.workflows.screening.v2 import process_v2_page, start_v2
from slr_engine.workflows.search.discovery import import_records, list_papers, parse_import
from slr_engine.workflows.search.usage_policies import (
    extract_paper_issns,
    is_ai_allowed_for_paper,
    list_issn_policies,
    normalize_issn,
    set_issn_policy,
)
from tests.integration.test_acceptance_core import FIXTURES, QUOTE


def _protocol_content() -> dict:
    return {
        "profile": "Tùy chỉnh",
        "rq": "How does AI support heritage QA?",
        "sources": ["OpenAlex", "RIS"],
        "search_string": "heritage QA",
        "inclusion": ["Heritage QA study"],
        "exclusion": ["Agriculture"],
        "branches": [{"id": "B1", "description": "Heritage QA"}],
        "snowballing": {"enabled": False},
        "synthesis": {"require_counter_search": False},
    }


def _enqueue_ollama_identity(fake_services, count: int = 8) -> None:
    tags = {"json": {"models": [{"name": "model", "digest": "digest"}]}}
    version = {"json": {"version": "runtime-1"}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * count))
    fake_services.enqueue("GET", "/api/version", *([version] * count))


def test_normalize_issn_and_policy_upsert(isolated_data_dir):
    assert normalize_issn("1234-5678") == "1234-5678"
    assert normalize_issn("1234567x") == "1234-567X"
    assert normalize_issn(" ISSN 0028\u20130836 ") == "0028-0836"
    for bad in (None, "", "   ", "123-4567", "1234-56789", "123X-4567", "12-345678", "ABCD-1234"):
        with pytest.raises(ValueError):
            normalize_issn(bad)

    with open_store(isolated_data_dir) as db:
        project = create_project(db, "ISSN Policy Project")
        p1 = set_issn_policy(
            db,
            project,
            "1234567x",
            ai_allowed=False,
            publisher="Publisher X",
            note="TDM prohibited",
            reviewer="alice",
        )
        policies = list_issn_policies(db, project)
        assert len(policies) == 1
        assert policies[0]["id"] == p1
        assert policies[0]["issn"] == "1234-567X"
        assert policies[0]["ai_allowed"] is False

        p2 = set_issn_policy(
            db,
            project,
            "1234-567X",
            ai_allowed=True,
            publisher="Publisher X",
            note="License cleared",
            reviewer="bob",
        )
        assert p2 == p1
        policies = list_issn_policies(db, project)
        assert len(policies) == 1
        assert policies[0]["ai_allowed"] is True
        assert policies[0]["reviewer"] == "bob"

        with pytest.raises(ValueError):
            set_issn_policy(db, project, "9999-8888", ai_allowed=False, reviewer=" ")


def test_extract_paper_issns_and_rights_across_formats(isolated_data_dir):
    openalex_meta = {
        "primary_location": {"source": {"issn": ["1234-5678", "9999-000X"], "issn_l": "12345678"}},
        "host_venue": {"issn": ["2222-3333"]},
    }
    assert extract_paper_issns(openalex_meta) == ["1234-5678", "9999-000X", "2222-3333"]

    ris_blob = (
        "TY  - JOUR\n"
        "TI  - RIS ISSN Paper\n"
        "AB  - Heritage QA abstract.\n"
        "SN  - 1111-222X (Print); 33334444 (Online)\n"
        "ER  - \n"
    ).encode("utf-8")
    ris_records = parse_import(ris_blob, "ris")
    assert extract_paper_issns(ris_records[0]) == ["1111-222X", "3333-4444"]

    bib_blob = (
        "@article{bib1,\n"
        "  title = {BibTeX ISSN Paper},\n"
        "  abstract = {Heritage QA abstract.},\n"
        "  issn = {5555-666X},\n"
        "  year = {2025}\n"
        "}\n"
    ).encode("utf-8")
    bib_records = parse_import(bib_blob, "bibtex")
    assert extract_paper_issns(bib_records[0]) == ["5555-666X"]

    assert extract_paper_issns({"issn": "1234-56789"}) == []

    with open_store(isolated_data_dir) as db:
        project = create_project(db, "ISSN Check")
        revision = save_draft(db, project, _protocol_content())
        approve_protocol(db, revision, "lead")

        oa_record = {
            "title": "OpenAlex Restricted Paper",
            "abstract": "Heritage QA evaluation",
            "doi": "10.5555/oa.restricted",
            "year": 2025,
            **openalex_meta,
        }
        import_records(db, project, revision, "OpenAlex", [oa_record], raw=json.dumps([oa_record]).encode())
        import_records(db, project, revision, "RIS", ris_records, raw=ris_blob)
        import_records(db, project, revision, "BibTeX", bib_records, raw=bib_blob)

        set_issn_policy(db, project, "9999-000X", ai_allowed=False, reviewer="lead")
        set_issn_policy(db, project, "1111-222X", ai_allowed=False, reviewer="lead")
        set_issn_policy(db, project, "5555-666X", ai_allowed=True, reviewer="lead")

        by_title = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
        assert is_ai_allowed_for_paper(db, project, by_title["OpenAlex Restricted Paper"]) == (False, "9999-000X")
        assert is_ai_allowed_for_paper(db, project, by_title["RIS ISSN Paper"]) == (False, "1111-222X")
        assert is_ai_allowed_for_paper(db, project, by_title["BibTeX ISSN Paper"]) == (True, None)


def test_issn_restriction_blocks_ai_v1_v2_extraction_while_preserving_manual(isolated_data_dir, fake_services):
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "ISSN AI Guard")
        revision = save_draft(db, project, _protocol_content())
        approve_protocol(db, revision, "lead")

        records = [
            {
                "title": "Allowed Heritage Paper",
                "abstract": "Heritage QA benchmark recall 0.9",
                "doi": "10.5555/allowed",
                "year": 2025,
                "issn": "4444-5555",
            },
            {
                "title": "Restricted Heritage Paper",
                "abstract": "Heritage QA restricted abstract text",
                "doi": "10.5555/restricted",
                "year": 2025,
                "primary_location": {"source": {"issn": ["7777-888X"]}},
            },
        ]
        import_records(db, project, revision, "OpenAlex", records, raw=json.dumps(records).encode())
        set_issn_policy(db, project, "7777-888X", ai_allowed=False, reviewer="lead")

        by_title = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
        allowed_id = by_title["Allowed Heritage Paper"]
        restricted_id = by_title["Restricted Heritage Paper"]

        frozen = freeze_screening_input(db, project, revision)
        _enqueue_ollama_identity(fake_services, count=12)
        pilot = create_screening_run(db, project, revision, "pilot", "model", [allowed_id], frozen, 42)
        save_reference(db, pilot, allowed_id, "INCLUDE", "lead")
        start_pilot(db, pilot)
        pilot_assessment = {
            "branches": [{"id": "B1", "answer": "YES", "quote": "Heritage QA benchmark"}],
            "exclusions": [{"id": "E1", "answer": "NO", "quote": "recall 0.9"}],
        }
        fake_services.enqueue("POST", "/api/generate", {"json": {"response": json.dumps(pilot_assessment)}})
        assert run_next(db, {"v1_paper": process_v1_paper})
        approve_pilot(db, pilot, "lead")

        full_run = create_screening_run(db, project, revision, "full", "model", [allowed_id, restricted_id], frozen)
        # Only 1 Ollama response is queued (for allowed_id); restricted_id must NOT call Ollama.
        fake_services.enqueue("POST", "/api/generate", {"json": {"response": json.dumps(pilot_assessment)}})
        res_allowed = process_v1_paper(db, {"run_id": full_run, "paper_id": allowed_id})
        res_restricted = process_v1_paper(db, {"run_id": full_run, "paper_id": restricted_id})
        assert res_allowed["proposal_id"]
        assert res_restricted["label"] == "Unsure"
        assert res_restricted["ai_restricted"] is True
        assert res_restricted["issn"] == "7777-888X"
        assert "Bị hạn chế AI theo chính sách ISSN" in res_restricted["reason"]

        prop = db.connection.execute(
            "SELECT label, reason, needs_review FROM screening_proposals WHERE id=?",
            (res_restricted["proposal_id"],),
        ).fetchone()
        assert prop == ("Unsure", "Bị hạn chế AI theo chính sách ISSN; cần sàng lọc thủ công.", 1)
        assert db.connection.execute("SELECT status FROM screening_runs WHERE id=?", (full_run,)).fetchone()[0] == "completed"
        # AI never writes official screening_decisions automatically.
        assert latest_decision(db, restricted_id, revision, "V1") is None

        # Manual V1, V2, and evidence extraction remain 100% available.
        decide(db, project, revision, restricted_id, "V1", "INCLUDE", "Manual V1", "Heritage QA restricted", "lead")
        doc_id = attach_pdf(db, project, restricted_id, (FIXTURES / "source.pdf").read_bytes())

        with pytest.raises(ValueError, match="ISSN của bài bị hạn chế AI"):
            start_v2(db, project, revision, restricted_id, "model")

        decide(db, project, revision, restricted_id, "V2", "INCLUDE", "Manual V2", QUOTE, "lead", page=1)
        assert current_v2(db, restricted_id, revision)["label"] == "INCLUDE"

        with pytest.raises(ValueError, match="ISSN của bài bị hạn chế AI"):
            start_extraction(db, project, revision, restricted_id, "model")

        ev_id = save_evidence(db, project, revision, restricted_id, "Kết quả", "0.8", doc_id, 1, QUOTE, "lead")
        assert evidence_for(db, restricted_id, revision)[0]["id"] == ev_id

        # Also verify mid-flight worker page handlers enforce ISSN policy if restricted after start.
        set_issn_policy(db, project, "7777-888X", ai_allowed=True, reviewer="lead")
        v2_run = start_v2(db, project, revision, restricted_id, "model")
        ext_run = start_extraction(db, project, revision, restricted_id, "model")
        set_issn_policy(db, project, "7777-888X", ai_allowed=False, reviewer="lead")
        with pytest.raises(ValueError, match="ISSN của bài bị hạn chế AI"):
            process_v2_page(db, {"run_id": v2_run, "page": 1, "offset": 0})
        with pytest.raises(ValueError, match="ISSN của bài bị hạn chế AI"):
            process_evidence_page(db, {"run_id": ext_run, "page": 1, "offset": 0})


def test_living_review_skip_verified_primaries_and_delta(isolated_data_dir, fake_services):
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Living Review Project")
        revision = save_draft(db, project, _protocol_content())
        approve_protocol(db, revision, "lead")

        batch1 = [
            {"title": "Primary One", "abstract": "Heritage QA benchmark one", "doi": "10.5555/p1", "year": 2024},
            {"title": "Primary Two", "abstract": "Heritage QA benchmark two", "doi": "10.5555/p2", "year": 2024},
        ]
        import_records(db, project, revision, "OpenAlex", batch1, raw=json.dumps(batch1).encode())
        by_title = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
        p1, p2 = by_title["Primary One"], by_title["Primary Two"]

        # Human verifies p1 at V1 before incremental living batch arrives.
        v1_p1 = decide(db, project, revision, p1, "V1", "INCLUDE", "Verified primary", "Heritage QA benchmark one", "lead")
        doc1 = attach_pdf(db, project, p1, (FIXTURES / "source.pdf").read_bytes())
        decide(db, project, revision, p1, "V2", "INCLUDE", "Full text", QUOTE, "lead", page=1)

        frozen1 = freeze_screening_input(db, project, revision)
        _enqueue_ollama_identity(fake_services, count=12)
        pilot = create_screening_run(db, project, revision, "pilot", "model", [p1], frozen1, 7)
        save_reference(db, pilot, p1, "INCLUDE", "lead")
        start_pilot(db, pilot)
        a1 = {
            "branches": [{"id": "B1", "answer": "YES", "quote": "Heritage QA benchmark one"}],
            "exclusions": [{"id": "E1", "answer": "NO", "quote": "benchmark one"}],
        }
        fake_services.enqueue("POST", "/api/generate", {"json": {"response": json.dumps(a1)}})
        assert run_next(db, {"v1_paper": process_v1_paper})
        approve_pilot(db, pilot, "lead")

        pinned_snapshot = create_snapshot(db, revision)
        initial_delta = living_review_delta(db, project, revision, pinned_snapshot)
        assert initial_delta["has_updates"] is False
        assert initial_delta["new_papers"] == 0
        assert initial_delta["new_v1_decisions"] == 0
        assert initial_delta["new_v2_decisions"] == 0
        assert initial_delta["new_documents"] == 0

        # Ensure strictly advancing UTC timestamp across fast SQLite writes.
        time.sleep(0.01)
        batch2 = [
            {"title": "Living Batch Three", "abstract": "Heritage QA benchmark three", "doi": "10.5555/p3", "year": 2025},
        ]
        import_records(db, project, revision, "OpenAlex", batch2, raw=json.dumps(batch2).encode())
        p3 = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Living Batch Three")

        pending = pending_living_v1_papers(db, project, revision)
        assert p1 not in pending
        assert set(pending) == {p2, p3}

        frozen2 = freeze_screening_input(db, project, revision)
        # Default skip_verified_primaries=False preserves strict full-set check.
        with pytest.raises(ValueError, match="Lượt toàn bộ phải dùng tập V1 đã chốt"):
            create_screening_run(db, project, revision, "full", "model", pending, frozen2)

        # With skip_verified_primaries=True, p1 is filtered out and untouched.
        living_run = create_screening_run(
            db, project, revision, "full", "model", [p1, p2, p3], frozen2, skip_verified_primaries=True
        )
        run_papers = json.loads(
            db.connection.execute("SELECT paper_ids FROM screening_runs WHERE id=?", (living_run,)).fetchone()[0]
        )
        assert run_papers == [p2, p3]

        a2 = {
            "branches": [{"id": "B1", "answer": "YES", "quote": "Heritage QA benchmark"}],
            "exclusions": [{"id": "E1", "answer": "NO", "quote": "Heritage QA"}],
        }
        fake_services.enqueue(
            "POST",
            "/api/generate",
            {"json": {"response": json.dumps(a2)}},
            {"json": {"response": json.dumps(a2)}},
        )
        assert run_next(db, {"v1_paper": process_v1_paper})
        assert run_next(db, {"v1_paper": process_v1_paper})
        assert db.connection.execute("SELECT status FROM screening_runs WHERE id=?", (living_run,)).fetchone()[0] == "completed"
        assert latest_decision(db, p1, revision, "V1")["id"] == v1_p1

        # Add new human decisions & PDF after pinned_snapshot; verify delta & pinned snapshot immutability.
        time.sleep(0.01)
        decide(db, project, revision, p3, "V1", "INCLUDE", "Living V1", "Heritage QA benchmark three", "lead")
        attach_pdf(db, project, p3, (FIXTURES / "source.pdf").read_bytes())
        decide(db, project, revision, p3, "V2", "INCLUDE", "Living V2", QUOTE, "lead", page=1)

        delta = living_review_delta(db, project, revision, pinned_snapshot)
        assert delta["has_updates"] is True
        assert delta["new_papers"] == 1
        assert delta["new_v1_decisions"] == 1
        assert delta["new_v2_decisions"] == 1
        assert delta["new_documents"] == 1

        # Pinned snapshot remains frozen at its original 2-paper state.
        pinned_content = get_snapshot(db, pinned_snapshot)["content"]
        assert len(pinned_content["papers"]) == 2
        assert compute_prisma(pinned_content)["included_total"] == 1
        assert doc1 in {d["id"] for d in pinned_content["documents"]}

        # If all papers in frozen input already have V1 decisions, skip_verified_primaries=True raises cleanly.
        decide(db, project, revision, p2, "V1", "EXCLUDE", "Out of scope", "Heritage QA benchmark two", "lead")
        with pytest.raises(ValueError, match="Tất cả bài trong tập đã có quyết định V1 chính thức"):
            create_screening_run(
                db, project, revision, "full", "model", [p1, p2, p3], frozen2, skip_verified_primaries=True
            )
