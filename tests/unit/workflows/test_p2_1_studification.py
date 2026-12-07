"""Unit tests for P2-1 article-to-study 1:N studification and hierarchical extraction."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pytest

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf, latest_document
from slr_engine.workflows.extraction.evidence import evidence_for, save_evidence
from slr_engine.workflows.extraction.extraction import EXTRACTION_HASH, approve_evidence_proposal
from slr_engine.workflows.extraction.studies import (
    create_study,
    ensure_default_study,
    link_paper_to_study,
    list_studies,
)
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.quality import current_evidence
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers, parse_import
from tests.integration.test_acceptance_core import FIXTURES, QUOTE

COMPAT_EXPECTED = Path(__file__).resolve().parents[2] / "fixtures" / "slr" / "compatibility" / "expected.json"


def _base_protocol(evidence_fields: list[dict] | None = None) -> dict:
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does QA support heritage?",
        "sources": ["Synthetic A"],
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
    if evidence_fields is not None:
        content["evidence_fields"] = evidence_fields
    return content


def _setup_two_included_papers(tmp_path):
    db = open_store(tmp_path)
    project = create_project(db, "Studification Project")
    revision = save_draft(db, project, _base_protocol())
    approve_protocol(db, revision, "lead-researcher")
    raw = (FIXTURES / "records.csv").read_bytes()
    import_records(db, project, revision, "Synthetic A", parse_import(raw, "csv"), raw=raw, query="heritage QA")
    papers = list_papers(db, project, revision)
    p1 = papers[0]["id"]
    p2 = papers[1]["id"]
    pdf_bytes = (FIXTURES / "source.pdf").read_bytes()
    doc1 = attach_pdf(db, project, p1, pdf_bytes)
    doc2 = attach_pdf(db, project, p2, pdf_bytes)
    decide(db, project, revision, p1, "V1", "INCLUDE", "Relevant", papers[0]["title"], "lead-researcher")
    decide(db, project, revision, p2, "V1", "INCLUDE", "Companion report", papers[1]["title"], "lead-researcher")
    v2_1 = decide(db, project, revision, p1, "V2", "INCLUDE", "Full text", QUOTE, "lead-researcher", page=1)
    v2_2 = decide(db, project, revision, p2, "V2", "INCLUDE", "Full text", QUOTE, "lead-researcher", page=1)
    return db, project, revision, p1, p2, doc1, doc2, v2_1, v2_2


def test_create_link_ensure_and_list_studies(tmp_path):
    db, project, revision, p1, p2, _, _, _, _ = _setup_two_included_papers(tmp_path)
    with db:
        # Exploratory paper must be rejected from official study creation
        exp_records = [{"title": "Exploratory Paper", "abstract": "Pilot", "doi": "10.9999/exp", "year": 2025}]
        import_records(
            db,
            project,
            revision,
            "Synthetic A",
            exp_records,
            raw=json.dumps(exp_records).encode("utf-8"),
            query="pilot",
            scope="exploratory",
        )
        all_papers = list_papers(db, project, revision, include_exploratory=True)
        exp_id = next(item["id"] for item in all_papers if item["title"] == "Exploratory Paper")

        with pytest.raises(ValueError, match="phạm vi chính thức"):
            create_study(db, project, revision, "Bad Study", [p1, exp_id])
        with pytest.raises(ValueError, match="tên study"):
            create_study(db, project, revision, "   ", [p1])
        with pytest.raises(ValueError, match="ít nhất một paper"):
            create_study(db, project, revision, "Empty Study", [])
        with pytest.raises(ValueError, match="trùng"):
            create_study(db, project, revision, "Dup Study", [p1, p1])
        with pytest.raises(ValueError, match="Vai trò"):
            create_study(db, project, revision, "Bad Roles", [p1], roles={p2: "companion"})

        # Create 1:1 study then link companion paper
        study_id = create_study(db, project, revision, "Heritage Trial 2025", [p1])
        link_paper_to_study(db, study_id, p2, role="protocol_companion")
        # Updating role on same paper is idempotent
        link_paper_to_study(db, study_id, p2, role="erratum")

        with pytest.raises(ValueError, match="phạm vi chính thức"):
            link_paper_to_study(db, study_id, exp_id, role="companion")
        with pytest.raises(ValueError, match="Không tìm thấy study"):
            link_paper_to_study(db, "missing-study", p2, role="companion")

        # ensure_default_study returns existing study_id for p1 and p2
        assert ensure_default_study(db, project, revision, p1) == study_id
        assert ensure_default_study(db, project, revision, p2) == study_id

        listed = list_studies(db, project, revision)
        assert len(listed) == 1
        assert listed[0]["id"] == study_id
        assert listed[0]["label"] == "Heritage Trial 2025"
        assert [(item["paper_id"], item["role"]) for item in listed[0]["papers"]] == [
            (p1, "primary"),
            (p2, "erratum"),
        ]
        assert all(item["title"] for item in listed[0]["papers"])

        # Third paper gets lazy 1:1 default study
        p3 = list_papers(db, project, revision)[2]["id"]
        default_id = ensure_default_study(db, project, revision, p3)
        assert default_id != study_id
        assert ensure_default_study(db, project, revision, p3) == default_id
        assert len(list_studies(db, project, revision)) == 2


def test_hierarchical_arm_timepoint_outcome_and_validation(tmp_path):
    db, project, revision, p1, p2, doc1, doc2, v2_1, _ = _setup_two_included_papers(tmp_path)
    with db:
        study_id = create_study(
            db,
            project,
            revision,
            "Multi-Arm Study",
            [p1, p2],
            roles={p1: "primary", p2: "follow_up"},
        )

        # Save hierarchical Arm -> Timepoint -> Outcome rows across repeat_index=0 and 1
        arm_a = save_evidence(
            db, project, revision, p1, "Đối chứng", "Arm A: Prompted LLM",
            doc1, 1, QUOTE, "alice",
            study_id=study_id, arm_label="Arm A", repeat_index=0,
        )
        tp_a_w12 = save_evidence(
            db, project, revision, p1, "Metric", "Recall",
            doc1, 1, QUOTE, "alice",
            study_id=study_id, parent_row_id=arm_a, arm_label="Arm A", timepoint_label="Week 12", repeat_index=0,
        )
        out_a_w12 = save_evidence(
            db, project, revision, p1, "Kết quả", "0.8",
            doc1, 1, QUOTE, "alice",
            numeric_result_verified=True,
            study_id=study_id, parent_row_id=tp_a_w12, arm_label="Arm A", timepoint_label="Week 12", repeat_index=0,
        )
        # Companion paper p2 contributes Week 24 follow-up outcome under the same study_id
        out_a_w24 = save_evidence(
            db, project, revision, p2, "Kết quả", "0.85",
            doc2, 1, QUOTE, "alice",
            study_id=study_id, arm_label="Arm A", timepoint_label="Week 24", repeat_index=1,
        )

        # Also test approve_evidence_proposal propagating study/hierarchy params
        run_id = str(uuid4())
        now = datetime.now(timezone.utc).isoformat()
        doc_sha = latest_document(db, p1)["sha256"]
        prop_id = str(uuid4())
        with db.connection:
            db.connection.execute(
                "INSERT INTO evidence_extraction_runs (id,project_id,protocol_id,paper_id,document_id,document_sha256,model,model_digest,prompt_hash,task_keys,status,created_at,ollama_version,basis_v2_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, project, revision, p1, doc1, doc_sha, "qwen3.5:4b", "d1", EXTRACTION_HASH, "[]", "completed", now, "0.5", v2_1),
            )
            db.connection.execute(
                "INSERT INTO evidence_proposals (id,run_id,task_key,field,value,page,quote,status,details,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (prop_id, run_id, "1:0", "Dataset", "Heritage Bench", 1, QUOTE, "needs_review", "{}", now),
            )
        approved_ev = approve_evidence_proposal(
            db, prop_id, "alice",
            study_id=study_id, parent_row_id=arm_a, arm_label="Arm A", timepoint_label="Week 12", repeat_index=0,
        )

        # Study-wide retrieval across both linked papers
        study_rows = evidence_for(db, None, revision, study_id=study_id)
        assert [row["id"] for row in study_rows] == [arm_a, tp_a_w12, out_a_w12, out_a_w24, approved_ev]
        assert evidence_for(db, p1, revision, parent_row_id=arm_a)[0]["id"] == tp_a_w12
        assert [row["id"] for row in evidence_for(db, None, revision, study_id=study_id, timepoint_label="Week 12")] == [
            tp_a_w12, out_a_w12, approved_ev,
        ]
        assert [row["id"] for row in evidence_for(db, None, revision, study_id=study_id, repeat_index=1)] == [out_a_w24]

        # Reject invalid study_id, parent_row_id, and repeat_index
        p3_info = list_papers(db, project, revision)[2]
        p3 = p3_info["id"]
        doc3 = attach_pdf(db, project, p3, (FIXTURES / "source.pdf").read_bytes())
        decide(db, project, revision, p3, "V1", "INCLUDE", "Relevant", p3_info["title"], "lead-researcher")
        decide(db, project, revision, p3, "V2", "INCLUDE", "Full text", QUOTE, "lead-researcher", page=1)
        with pytest.raises(ValueError, match="Study"):
            save_evidence(db, project, revision, p3, "Metric", "F1", doc3, 1, QUOTE, "alice", study_id=study_id)
        with pytest.raises(ValueError, match="Study"):
            save_evidence(db, project, revision, p1, "Metric", "F1", doc1, 1, QUOTE, "alice", study_id="nonexistent-study")
        with pytest.raises(ValueError, match="parent_row_id"):
            save_evidence(db, project, revision, p2, "Metric", "F1", doc2, 1, QUOTE, "alice", study_id=study_id, parent_row_id=arm_a)
        with pytest.raises(ValueError, match="parent_row_id"):
            save_evidence(db, project, revision, p1, "Metric", "F1", doc1, 1, QUOTE, "alice", parent_row_id="nonexistent-parent")
        with pytest.raises(ValueError, match="repeat_index"):
            save_evidence(db, project, revision, p1, "Metric", "F1", doc1, 1, QUOTE, "alice", repeat_index=-1)
        with pytest.raises(ValueError, match="repeat_index"):
            save_evidence(db, project, revision, p1, "Metric", "F1", doc1, 1, QUOTE, "alice", repeat_index=True)

        # Single-row (paper_id, field) compatibility in current_evidence()
        snap = get_snapshot(db, create_snapshot(db, revision))["content"]
        cur = current_evidence(snap)
        assert cur[(p1, "Kết quả")]["id"] == out_a_w12
        assert cur[(p2, "Kết quả")]["id"] == out_a_w24


def test_snapshot_omits_empty_tables_and_defaults_but_keeps_populated_study_data(tmp_path):
    expected_compat = json.loads(COMPAT_EXPECTED.read_text(encoding="utf-8"))
    legacy_keys = set(expected_compat["snapshot_content"].keys())

    # Legacy-style project without studies, policies, or new evidence columns
    db_legacy = open_store(tmp_path / "legacy")
    with db_legacy:
        proj = create_project(db_legacy, "Legacy Snapshot")
        rev = save_draft(db_legacy, proj, _base_protocol())
        approve_protocol(db_legacy, rev, "lead-researcher")
        raw = (FIXTURES / "records.csv").read_bytes()
        import_records(db_legacy, proj, rev, "Synthetic A", parse_import(raw, "csv"), raw=raw, query="heritage QA")
        paper_info = list_papers(db_legacy, proj, rev)[0]
        paper_id = paper_info["id"]
        doc_id = attach_pdf(db_legacy, proj, paper_id, (FIXTURES / "source.pdf").read_bytes())
        decide(db_legacy, proj, rev, paper_id, "V1", "INCLUDE", "Relevant", paper_info["title"], "lead-researcher")
        decide(db_legacy, proj, rev, paper_id, "V2", "INCLUDE", "Full text", QUOTE, "lead-researcher", page=1)
        save_evidence(db_legacy, proj, rev, paper_id, "Metric", "Recall", doc_id, 1, QUOTE, "alice")

        snap_legacy = get_snapshot(db_legacy, create_snapshot(db_legacy, rev))["content"]
        assert set(snap_legacy.keys()) == legacy_keys
        assert "studies" not in snap_legacy
        assert "study_papers" not in snap_legacy
        assert "source_usage_policies" not in snap_legacy
        for paper_row in snap_legacy["papers"]:
            assert "retraction_status" not in paper_row
            assert "retraction_source" not in paper_row
        ev_row = snap_legacy["evidence"][0]
        for new_col in ("bbox_json", "study_id", "parent_row_id", "arm_label", "timepoint_label", "repeat_index"):
            assert new_col not in ev_row

    # Project WITH studies, hierarchical evidence, and source_usage_policies
    db, project, revision, p1, p2, doc1, _, _, _ = _setup_two_included_papers(tmp_path / "studied")
    with db:
        study_id = create_study(db, project, revision, "Study Alpha", [p1, p2])
        save_evidence(
            db, project, revision, p1, "Metric", "Recall",
            doc1, 1, QUOTE, "alice",
            study_id=study_id, arm_label="Intervention", timepoint_label="Baseline", repeat_index=0,
        )
        with db.connection:
            db.connection.execute(
                "INSERT INTO source_usage_policies (id,project_id,issn,publisher,ai_allowed,note,reviewer,created_at) VALUES (?,?,?,?,?,?,?,?)",
                (str(uuid4()), project, "1234-5678", "TestPress", 0, "No AI", "lead-researcher", datetime.now(timezone.utc).isoformat()),
            )
        snap = get_snapshot(db, create_snapshot(db, revision))["content"]
        assert len(snap["studies"]) == 1
        assert snap["studies"][0]["id"] == study_id
        assert len(snap["study_papers"]) == 2
        assert len(snap["source_usage_policies"]) == 1
        assert snap["source_usage_policies"][0]["issn"] == "1234-5678"
        ev = snap["evidence"][0]
        assert ev["study_id"] == study_id
        assert ev["arm_label"] == "Intervention"
        assert ev["timepoint_label"] == "Baseline"
        assert ev["repeat_index"] == 0
        assert "parent_row_id" not in ev
        assert "bbox_json" not in ev
