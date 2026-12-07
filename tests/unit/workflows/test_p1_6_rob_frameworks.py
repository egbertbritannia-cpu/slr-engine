"""Unit tests for P1-6 standard Risk-of-Bias frameworks and stoplight SVG export."""

from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

import pytest

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.exporting import export_snapshot
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.synthesis.rubric import (
    QUESTIONS,
    RUBRIC_FRAMEWORKS,
    list_rubrics,
    render_stoplight_svg,
    rob_stoplight_summary,
    save_rubric,
)

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "slr"
QUOTE = "Recall was 0.8 on the synthetic benchmark."
ALT_QUOTE = "Counter-evidence: recall fell to 0.4 on a second synthetic dataset."


def _setup_project(
    isolated_data_dir: Path,
    *,
    profile: str = "Tùy chỉnh",
    extra_protocol: dict | None = None,
    title: str = "Synthetic Heritage RoB Study",
):
    content = {
        "profile": profile,
        "rq": "How reliable are synthetic heritage QA benchmarks?",
        "sources": ["Synthetic A"],
        "search_string": "heritage QA",
        "inclusion": ["Heritage QA benchmark"],
        "exclusion": ["Agriculture"],
        "branches": [{"id": "B1", "description": "Heritage QA"}],
        "snowballing": {"enabled": False},
    }
    if extra_protocol:
        content.update(extra_protocol)
    db = open_store(isolated_data_dir)
    project = create_project(db, f"RoB Test ({profile})")
    revision = save_draft(db, project, content)
    approve_protocol(db, revision, "lead-reviewer")

    records = [
        {"title": title, "abstract": QUOTE, "doi": "10.5555/rob.1", "year": 2025},
        {"title": "Second Included Study", "abstract": QUOTE, "doi": "10.5555/rob.2", "year": 2025},
    ]
    import_records(db, project, revision, "Synthetic A", records, raw=json.dumps(records).encode(), query="heritage QA")
    papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
    p1 = papers[title]
    p2 = papers["Second Included Study"]
    pdf_bytes = (FIXTURES / "source.pdf").read_bytes()

    decide(db, project, revision, p1, "V1", "INCLUDE", "Relevant", QUOTE, "lead-reviewer")
    doc1 = attach_pdf(db, project, p1, pdf_bytes)
    decide(db, project, revision, p1, "V2", "INCLUDE", "Full text", QUOTE, "lead-reviewer", page=1)

    decide(db, project, revision, p2, "V1", "INCLUDE", "Relevant", QUOTE, "lead-reviewer")
    doc2 = attach_pdf(db, project, p2, pdf_bytes)
    decide(db, project, revision, p2, "V2", "INCLUDE", "Full text", QUOTE, "lead-reviewer", page=1)

    e1 = save_evidence(db, project, revision, p1, "Metric", "Recall", doc1, 1, QUOTE, "lead-reviewer")
    e2 = save_evidence(db, project, revision, p1, "Kết quả", "0.8", doc1, 1, QUOTE, "lead-reviewer")
    e_na = save_evidence(db, project, revision, p1, "Code", "N/A", None, None, "", "lead-reviewer")
    e_other = save_evidence(db, project, revision, p2, "Metric", "Recall", doc2, 1, QUOTE, "lead-reviewer")
    return db, project, revision, p1, p2, doc1, e1, e2, e_na, e_other


def test_swt302_4item_backward_compatibility(isolated_data_dir: Path) -> None:
    assert set(QUESTIONS) == {"design", "dataset", "baseline", "metric"}
    assert set(RUBRIC_FRAMEWORKS) >= {"SWT302_4ITEM", "ROB2", "ROBINS_I", "NOS", "JBI", "CUSTOM_CUTOFF"}

    db, project, revision, p1, _, doc1, e1, e2, _, _ = _setup_project(
        isolated_data_dir, profile="SWT302 W7"
    )
    with db:
        rating_id = save_evidence(db, project, revision, p1, "Tin cậy", "Cao", doc1, 1, QUOTE, "lead-reviewer")
        answers = {
            "design": {"answer": "YES", "evidence_ids": [e1]},
            "dataset": {"answer": "YES", "evidence_ids": [e2]},
            "baseline": {"answer": "YES", "evidence_ids": [e1]},
            "metric": {"answer": "NO", "evidence_ids": []},
        }
        with pytest.raises(ValueError, match="Tin cậy"):
            save_rubric(
                db,
                project,
                revision,
                p1,
                rating_id,
                {**answers, "design": {"answer": "YES", "evidence_ids": [rating_id]}},
                "lead-reviewer",
            )
        with pytest.raises(ValueError, match="SWT302_4ITEM"):
            save_rubric(
                db,
                project,
                revision,
                p1,
                None,
                {},
                "lead-reviewer",
                framework="ROB2",
                domain_judgments={
                    dom: {"judgment": "LOW", "evidence_ids": [e1]}
                    for dom in RUBRIC_FRAMEWORKS["ROB2"]["domains"]
                },
            )

        rid = save_rubric(db, project, revision, p1, rating_id, answers, "lead-reviewer")
        rows = list_rubrics(db, project, revision)
        assert len(rows) == 1
        assert rows[0]["id"] == rid
        assert rows[0]["framework"] == "SWT302_4ITEM"
        assert rows[0]["domain_judgments"] is None
        assert rows[0]["overall"] == "Cao"
        assert rows[0]["evidence_id"] == rating_id


def test_rob2_auto_evidence_id_explicit_reuse_and_validation(isolated_data_dir: Path) -> None:
    db, project, revision, p1, _, _, e1, e2, e_na, e_other = _setup_project(isolated_data_dir)
    with db:
        rob2_domains = list(RUBRIC_FRAMEWORKS["ROB2"]["domains"])
        judgments = {
            "D1_randomization": {"judgment": "LOW", "evidence_ids": [e1], "quote": "Recall was 0.8"},
            "D2_deviations": {"judgment": "SOME_CONCERNS", "evidence_ids": [e2]},
            "D3_missing_data": {"judgment": "LOW", "evidence_ids": [e1]},
            "D4_measurement": {"judgment": "HIGH", "evidence_ids": [e2]},
            "D5_selection": {"judgment": "LOW", "evidence_ids": [e1]},
        }

        # Auto-selects evidence_id = source_ids[0] when evidence_id=None
        rid1 = save_rubric(
            db, project, revision, p1, None, None, "reviewer-1",
            framework="ROB2", domain_judgments=judgments,
        )
        # Explicit evidence_id equal to a supporting source_id is ALLOWED outside SWT302_4ITEM
        rid2 = save_rubric(
            db, project, revision, p1, e1, {}, "reviewer-2",
            framework="ROB2",
            domain_judgments={dom: {"judgment": "SOME_CONCERNS", "evidence_ids": [e1]} for dom in rob2_domains},
        )
        assert rid1 != rid2

        rows = list_rubrics(db, project, revision)
        assert rows[0]["evidence_id"] == e1
        assert rows[0]["framework"] == "ROB2"
        assert rows[0]["overall"] == "HIGH"
        assert rows[0]["domain_judgments"]["D2_deviations"]["judgment"] == "SOME_CONCERNS"
        assert rows[1]["evidence_id"] == e1
        assert rows[1]["overall"] == "SOME_CONCERNS"

        # Validation failures: empty evidence_ids, N/A evidence, wrong paper evidence, fabricated quote
        bad_empty = dict(judgments, D1_randomization={"judgment": "LOW", "evidence_ids": []})
        with pytest.raises(ValueError, match="bằng chứng"):
            save_rubric(db, project, revision, p1, None, None, "reviewer-1", framework="ROB2", domain_judgments=bad_empty)

        bad_na = dict(judgments, D1_randomization={"judgment": "LOW", "evidence_ids": [e_na]})
        with pytest.raises(ValueError, match="N/A"):
            save_rubric(db, project, revision, p1, None, None, "reviewer-1", framework="ROB2", domain_judgments=bad_na)

        bad_paper = dict(judgments, D1_randomization={"judgment": "LOW", "evidence_ids": [e_other]})
        with pytest.raises(ValueError, match="cùng paper"):
            save_rubric(db, project, revision, p1, None, None, "reviewer-1", framework="ROB2", domain_judgments=bad_paper)

        bad_quote = dict(judgments, D1_randomization={"judgment": "LOW", "evidence_ids": [e1], "quote": "invented quote"})
        with pytest.raises(ValueError, match="không khớp"):
            save_rubric(db, project, revision, p1, None, None, "reviewer-1", framework="ROB2", domain_judgments=bad_quote)


def test_robins_i_nos_jbi_and_custom_cutoff_frameworks(isolated_data_dir: Path) -> None:
    db, project, revision, p1, p2, _, e1, e2, _, e_other = _setup_project(
        isolated_data_dir,
        extra_protocol={
            "rubric_weights": {
                "weights": {"reproducibility": 2.0, "ablation": 1.0, "code_release": 1.0},
                "cutoff": 3.0,
            }
        },
    )
    with db:
        # ROBINS-I (7 domains)
        robins_judgments = {
            "D1_confounding": {"judgment": "MODERATE", "evidence_ids": [e1]},
            "D2_selection": {"judgment": "LOW", "evidence_ids": [e1]},
            "D3_classification": {"judgment": "LOW", "evidence_ids": [e1]},
            "D4_deviations": {"judgment": "SERIOUS", "evidence_ids": [e2]},
            "D5_missing_data": {"judgment": "LOW", "evidence_ids": [e1]},
            "D6_measurement": {"judgment": "MODERATE", "evidence_ids": [e2]},
            "D7_selection_reported": {"judgment": "LOW", "evidence_ids": [e1]},
        }
        save_rubric(db, project, revision, p1, None, None, "r1", framework="ROBINS_I", domain_judgments=robins_judgments)

        # NOS (0-4, 0-2, 0-3 -> 0-9 stars)
        with pytest.raises(ValueError, match="0..4"):
            save_rubric(
                db, project, revision, p1, None, None, "r1", framework="NOS",
                domain_judgments={
                    "selection": {"stars": 5, "evidence_ids": [e1]},
                    "comparability": {"stars": 2, "evidence_ids": [e1]},
                    "outcome_exposure": {"stars": 2, "evidence_ids": [e2]},
                },
            )
        save_rubric(
            db, project, revision, p1, None, None, "r1", framework="NOS",
            domain_judgments={
                "selection": {"stars": 4, "evidence_ids": [e1]},
                "comparability": {"stars": 2, "evidence_ids": [e1]},
                "outcome_exposure": {"stars": 2, "evidence_ids": [e2]},
            },
        )

        # JBI (8-item checklist)
        jbi_judgments = {
            dom: {"judgment": "YES" if idx < 6 else "N/A", "evidence_ids": [e1]}
            for idx, dom in enumerate(RUBRIC_FRAMEWORKS["JBI"]["domains"])
        }
        save_rubric(db, project, revision, p1, None, None, "r1", framework="JBI", domain_judgments=jbi_judgments)

        # CUSTOM_CUTOFF (weighted QA checklist)
        save_rubric(
            db, project, revision, p1, None, None, "r1", framework="CUSTOM_CUTOFF",
            domain_judgments={
                "reproducibility": {"judgment": "YES", "evidence_ids": [e1]},
                "ablation": {"judgment": "YES", "evidence_ids": [e2]},
                "code_release": {"judgment": "NO", "evidence_ids": [e1]},
            },
        )
        save_rubric(
            db, project, revision, p2, None, None, "r1", framework="CUSTOM_CUTOFF",
            domain_judgments={
                "reproducibility": {"judgment": "NO", "evidence_ids": [e_other]},
                "ablation": {"judgment": "YES", "evidence_ids": [e_other]},
                "code_release": {"judgment": "PARTIAL", "evidence_ids": [e_other]},
            },
        )

        rubrics = list_rubrics(db, project, revision)
        by_fw = [(r["paper_id"], r["framework"], r["overall"]) for r in rubrics]
        assert (p1, "ROBINS_I", "SERIOUS") in by_fw
        assert (p1, "NOS", "HIGH_QUALITY") in by_fw
        assert (p1, "JBI", "LOW") in by_fw
        assert (p1, "CUSTOM_CUTOFF", "PASS") in by_fw
        assert (p2, "CUSTOM_CUTOFF", "FAIL") in by_fw

        summary = rob_stoplight_summary(db, project, revision)
        p1_summary = next(row for row in summary if row["paper_id"] == p1)
        assert p1_summary["weighted_score"] == 3.0
        assert p1_summary["passed"] is True


def test_stoplight_svg_xss_escaping_determinism_and_export_snapshot(isolated_data_dir: Path) -> None:
    xss_title = '<script>alert("xss")</script> & "RoB Study"'
    db, project, revision, p1, p2, _, e1, e2, _, e_other = _setup_project(
        isolated_data_dir, title=xss_title
    )
    with db:
        snap_before = create_snapshot(db, revision)
        zip_before = export_snapshot(db, snap_before, "draft")
        with zipfile.ZipFile(io.BytesIO(zip_before)) as zf:
            assert "rob-stoplight.svg" not in zf.namelist()

        save_rubric(
            db, project, revision, p1, None, None, "reviewer-a",
            framework="ROB2",
            domain_judgments={
                "D1_randomization": {"judgment": "LOW", "evidence_ids": [e1]},
                "D2_deviations": {"judgment": "LOW", "evidence_ids": [e1]},
                "D3_missing_data": {"judgment": "SOME_CONCERNS", "evidence_ids": [e2]},
                "D4_measurement": {"judgment": "LOW", "evidence_ids": [e1]},
                "D5_selection": {"judgment": "LOW", "evidence_ids": [e1]},
            },
        )
        save_rubric(
            db, project, revision, p2, None, None, "reviewer-a",
            framework="ROB2",
            domain_judgments={
                "D1_randomization": {"judgment": "LOW", "evidence_ids": [e_other]},
                "D2_deviations": {"judgment": "HIGH", "evidence_ids": [e_other]},
                "D3_missing_data": {"judgment": "LOW", "evidence_ids": [e_other]},
                "D4_measurement": {"judgment": "LOW", "evidence_ids": [e_other]},
                "D5_selection": {"judgment": "LOW", "evidence_ids": [e_other]},
            },
        )

        rows = rob_stoplight_summary(db, project, revision)
        assert len(rows) == 2
        svg_a = render_stoplight_svg(rows, "ROB2")
        svg_b = render_stoplight_svg(rows, "ROB2")
        assert svg_a == svg_b
        assert "<script>" not in svg_a
        assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;" in svg_a
        svg_no_ns = svg_a.replace('xmlns="http://www.w3.org/2000/svg"', "")
        assert "http://" not in svg_no_ns and "https://" not in svg_no_ns

        root = ET.fromstring(svg_a)
        assert root.tag == "{http://www.w3.org/2000/svg}svg"
        text_nodes = [node.text for node in root.iter() if node.text]
        assert "+" in text_nodes and "!" in text_nodes and "-" in text_nodes

        snap_after = create_snapshot(db, revision)
        exp1 = export_snapshot(db, snap_after, "draft")
        exp2 = export_snapshot(db, snap_after, "draft")
        with zipfile.ZipFile(io.BytesIO(exp1)) as z1, zipfile.ZipFile(io.BytesIO(exp2)) as z2:
            assert "rob-stoplight.svg" in z1.namelist()
            assert z1.read("rob-stoplight.svg") == z2.read("rob-stoplight.svg")
            manifest = json.loads(z1.read("manifest.json").decode("utf-8"))
            assert manifest["files"]["rob-stoplight.svg"] == hashlib.sha256(z1.read("rob-stoplight.svg")).hexdigest()
            ET.fromstring(z1.read("rob-stoplight.svg").decode("utf-8"))
