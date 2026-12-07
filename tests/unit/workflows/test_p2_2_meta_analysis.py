"""Unit tests for P2-2 built-in quantitative meta-analysis and Forest/Funnel SVG plots."""

from __future__ import annotations

import hashlib
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

import pytest
from scipy import stats

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.exporting import export_snapshot
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.synthesis.meta_analysis import (
    compute_effect_size,
    extract_verified_meta_inputs,
    render_forest_svg,
    render_funnel_svg,
    run_meta_analysis,
)

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "slr"
QUOTE = "Recall was 0.8 on the synthetic benchmark."


def test_compute_effect_size_measures_and_continuity_correction():
    # OR without zeros: a=10, b=20, c=5, d=25
    eff_or, se_or = compute_effect_size("OR", {"a": 10, "b": 20, "c": 5, "d": 25})
    assert math.isclose(eff_or, math.log((10 * 25) / (20 * 5)), rel_tol=1e-12)
    assert math.isclose(se_or, math.sqrt(1 / 10 + 1 / 20 + 1 / 5 + 1 / 25), rel_tol=1e-12)

    # OR with zero cell -> +0.5 continuity correction on all 4 cells
    eff_or0, se_or0 = compute_effect_size("OR", {"a": 0, "b": 10, "c": 4, "d": 12})
    assert math.isclose(eff_or0, math.log((0.5 * 12.5) / (10.5 * 4.5)), rel_tol=1e-12)
    assert math.isclose(se_or0, math.sqrt(1 / 0.5 + 1 / 10.5 + 1 / 4.5 + 1 / 12.5), rel_tol=1e-12)

    # RR without zeros and with zero cell
    eff_rr, se_rr = compute_effect_size("RR", {"a": 12, "b": 18, "c": 6, "d": 24})
    assert math.isclose(eff_rr, math.log((12 / 30) / (6 / 30)), rel_tol=1e-12)
    assert math.isclose(se_rr, math.sqrt(1 / 12 - 1 / 30 + 1 / 6 - 1 / 30), rel_tol=1e-12)

    eff_rr0, se_rr0 = compute_effect_size("RR", {"a": 5, "b": 15, "c": 0, "d": 20})
    assert math.isclose(eff_rr0, math.log((5.5 / 21.0) / (0.5 / 21.0)), rel_tol=1e-12)
    assert math.isclose(se_rr0, math.sqrt(1 / 5.5 - 1 / 21.0 + 1 / 0.5 - 1 / 21.0), rel_tol=1e-12)

    # MD
    eff_md, se_md = compute_effect_size("MD", {"mean1": 12.0, "sd1": 3.0, "n1": 25, "mean2": 10.0, "sd2": 4.0, "n2": 25})
    assert math.isclose(eff_md, 2.0, rel_tol=1e-12)
    assert math.isclose(se_md, math.sqrt(9.0 / 25.0 + 16.0 / 25.0), rel_tol=1e-12)

    # SMD (Hedges' g with small-sample correction J)
    eff_smd, se_smd = compute_effect_size("SMD", {"mean1": 12.0, "sd1": 3.0, "n1": 25, "mean2": 10.0, "sd2": 4.0, "n2": 25})
    df = 48.0
    sd_pooled = math.sqrt((24.0 * 9.0 + 24.0 * 16.0) / df)
    j = 1.0 - 3.0 / (4.0 * df - 1.0)
    expected_g = (2.0 / sd_pooled) * j
    expected_se_g = math.sqrt((25 + 25) / (25 * 25) + (expected_g ** 2) / (2.0 * 50.0))
    assert math.isclose(eff_smd, expected_g, rel_tol=1e-12)
    assert math.isclose(se_smd, expected_se_g, rel_tol=1e-12)

    # Direct effect + ci_low/ci_high
    eff_ci, se_ci = compute_effect_size("MD", {"effect": 0.5, "ci_low": 0.1, "ci_high": 0.9})
    assert math.isclose(eff_ci, 0.5, rel_tol=1e-12)
    assert math.isclose(se_ci, 0.8 / (2.0 * 1.959963984540054), rel_tol=1e-12)

    with pytest.raises(ValueError):
        compute_effect_size("MD", {"effect": 0.5, "se": 0.0})
    with pytest.raises(ValueError):
        compute_effect_size("MD", {"effect": float("nan"), "se": 0.1})
    with pytest.raises(ValueError):
        compute_effect_size("HR", {"effect": 0.5, "se": 0.1})


def test_run_meta_analysis_fixed_vs_dersimonian_laird_and_egger():
    studies = [
        {"label": "Trial A", "effect": 0.22, "se": 0.10},
        {"label": "Trial B", "effect": 0.78, "se": 0.20},
        {"label": "Trial C", "effect": 0.45, "se": 0.15},
        {"label": "Trial D", "effect": 1.05, "se": 0.25},
    ]
    fixed = run_meta_analysis(studies, measure="MD", model="fixed")
    random = run_meta_analysis(studies, measure="MD", model="random")

    # Closed-form reference checks
    effs = [s["effect"] for s in studies]
    vis = [s["se"] ** 2 for s in studies]
    ws = [1.0 / v for v in vis]
    sum_w = sum(ws)
    theta_fe = sum(w * e for w, e in zip(ws, effs)) / sum_w
    se_fe = math.sqrt(1.0 / sum_w)
    q = sum(w * (e - theta_fe) ** 2 for w, e in zip(ws, effs))
    df = 3
    c_val = sum_w - sum(w ** 2 for w in ws) / sum_w
    tau2 = max(0.0, (q - df) / c_val)
    i2 = max(0.0, (q - df) / q) * 100.0
    p_q = float(stats.chi2.sf(q, df))

    ws_re = [1.0 / (v + tau2) for v in vis]
    theta_re = sum(w * e for w, e in zip(ws_re, effs)) / sum(ws_re)
    se_re = math.sqrt(1.0 / sum(ws_re))
    z_crit = float(stats.norm.ppf(0.975))

    assert fixed["k"] == 4
    assert math.isclose(fixed["pooled_effect"], theta_fe, rel_tol=1e-12)
    assert math.isclose(fixed["pooled_se"], se_fe, rel_tol=1e-12)
    assert math.isclose(fixed["ci_low"], theta_fe - z_crit * se_fe, rel_tol=1e-12)
    assert math.isclose(fixed["ci_high"], theta_fe + z_crit * se_fe, rel_tol=1e-12)
    assert math.isclose(fixed["z_value"], theta_fe / se_fe, rel_tol=1e-12)
    assert math.isclose(fixed["p_value"], 2.0 * float(stats.norm.sf(abs(theta_fe / se_fe))), rel_tol=1e-12)
    assert math.isclose(sum(s["weight_pct"] for s in fixed["studies"]), 100.0, rel_tol=1e-9)

    assert math.isclose(random["q"], q, rel_tol=1e-12)
    assert random["df"] == 3
    assert math.isclose(random["p_q"], p_q, rel_tol=1e-12)
    assert math.isclose(random["i2"], i2, rel_tol=1e-12)
    assert math.isclose(random["tau2"], tau2, rel_tol=1e-12)
    assert math.isclose(random["pooled_effect"], theta_re, rel_tol=1e-12)
    assert math.isclose(random["pooled_se"], se_re, rel_tol=1e-12)
    assert math.isclose(sum(s["weight_pct"] for s in random["studies"]), 100.0, rel_tol=1e-9)
    assert random["tau2"] > 0.0
    assert random["pooled_effect"] != fixed["pooled_effect"]

    # Egger's regression intercept p-value computed for k >= 3
    precision = [1.0 / s["se"] for s in studies]
    std_eff = [s["effect"] / s["se"] for s in studies]
    reg = stats.linregress(precision, std_eff)
    expected_egger_p = float(2.0 * stats.t.sf(abs(reg.intercept / reg.intercept_stderr), df=2))
    assert random["egger_p_value"] is not None
    assert math.isclose(random["egger_p_value"], expected_egger_p, rel_tol=1e-10)

    # k == 2 -> Egger test unavailable (None), k < 2 -> ValueError
    two = run_meta_analysis(studies[:2], measure="MD", model="random")
    assert two["egger_p_value"] is None
    with pytest.raises(ValueError, match="ít nhất 2"):
        run_meta_analysis(studies[:1], measure="MD", model="random")


def test_extract_verified_meta_inputs_skips_scalars_and_unverified():
    content = {
        "protocol": {"content": {"quality_gates": {"result_field": "Kết quả"}}},
        "papers": [
            {"id": "p1", "title": "Scalar Study"},
            {"id": "p2", "title": "JSON Study"},
            {"id": "p3", "title": "KV 2x2 Study"},
            {"id": "p4", "title": "Unverified Study"},
            {"id": "p5", "title": "Continuous Study"},
        ],
        "documents": [
            {"id": f"d{i}", "paper_id": f"p{i}", "status": "parsed", "integrity": "verified"}
            for i in range(1, 6)
        ],
        "decisions": [
            row
            for i in range(1, 6)
            for row in (
                {"id": f"v1-{i}", "paper_id": f"p{i}", "stage": "V1", "label": "INCLUDE"},
                {
                    "id": f"v2-{i}",
                    "paper_id": f"p{i}",
                    "stage": "V2",
                    "label": "INCLUDE",
                    "basis_v1_id": f"v1-{i}",
                    "document_id": f"d{i}",
                },
            )
        ],
        "evidence": [
            {
                "id": "e1",
                "paper_id": "p1",
                "field": "Kết quả",
                "value": "0.8",
                "document_id": "d1",
                "numeric_result_verified": 1,
            },
            {
                "id": "e2",
                "paper_id": "p2",
                "field": "Kết quả",
                "value": '{"effect": 0.42, "ci_low": 0.12, "ci_high": 0.72}',
                "document_id": "d2",
                "numeric_result_verified": 1,
            },
            {
                "id": "e3",
                "paper_id": "p3",
                "field": "Kết quả",
                "value": "a=12; b=18; c=6; d=24; measure=OR",
                "document_id": "d3",
                "numeric_result_verified": 1,
            },
            {
                "id": "e4",
                "paper_id": "p4",
                "field": "Kết quả",
                "value": '{"effect": 0.55, "se": 0.11}',
                "document_id": "d4",
                "numeric_result_verified": 0,
            },
            {
                "id": "e5",
                "paper_id": "p5",
                "field": "Kết quả",
                "value": "mean1=10, sd1=2, n1=20, mean2=8, sd2=2, n2=20, measure=MD",
                "document_id": "d5",
                "numeric_result_verified": 1,
            },
        ],
    }

    extracted = extract_verified_meta_inputs(content)
    assert [item["paper_id"] for item in extracted] == ["p2", "p3", "p5"]
    assert extracted[0]["label"] == "JSON Study"
    assert math.isclose(extracted[0]["effect"], 0.42, rel_tol=1e-12)
    assert extracted[1]["measure"] == "OR"
    assert extracted[2]["measure"] == "MD"
    assert math.isclose(extracted[2]["effect"], 2.0, rel_tol=1e-12)


def test_render_forest_and_funnel_svg_xml_and_xss_escaping():
    studies = [
        {"label": '<script>alert("xss")</script> & A', "effect": 0.35, "se": 0.12},
        {"label": 'Study "B" & Co', "effect": 0.65, "se": 0.18},
        {"label": "Study C", "effect": 0.15, "se": 0.25},
    ]
    analysis = run_meta_analysis(studies, measure="MD", model="random")
    xss_title = '<img src=x onerror=alert(1)> & "Meta"'

    forest_a = render_forest_svg(analysis, title=xss_title)
    forest_b = render_forest_svg(analysis, title=xss_title)
    assert forest_a == forest_b
    assert "<script>" not in forest_a
    assert "<img" not in forest_a
    assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt; &amp; A" in forest_a
    assert "&lt;img src=x onerror=alert(1)&gt; &amp; &quot;Meta&quot;" in forest_a
    forest_no_ns = forest_a.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert "http://" not in forest_no_ns and "https://" not in forest_no_ns
    root_f = ET.fromstring(forest_a)
    assert root_f.tag == "{http://www.w3.org/2000/svg}svg"

    funnel_a = render_funnel_svg(analysis, title=xss_title)
    funnel_b = render_funnel_svg(analysis, title=xss_title)
    assert funnel_a == funnel_b
    assert "<script>" not in funnel_a
    assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt; &amp; A" in funnel_a
    funnel_no_ns = funnel_a.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert "http://" not in funnel_no_ns and "https://" not in funnel_no_ns
    root_fn = ET.fromstring(funnel_a)
    assert root_fn.tag == "{http://www.w3.org/2000/svg}svg"


def test_export_snapshot_meta_analysis_inclusion_and_omission(isolated_data_dir):
    protocol = {
        "profile": "Tùy chỉnh",
        "rq": "Does intervention X improve benchmark score?",
        "sources": ["Synthetic A"],
        "search_string": "intervention X",
        "inclusion": ["Controlled experiment"],
        "exclusion": ["Unrelated"],
        "branches": [{"id": "B1", "description": "intervention X"}],
        "evidence_fields": [{"name": "Kết quả", "type": "text"}],
    }
    pdf_bytes = (FIXTURES / "source.pdf").read_bytes()

    # Case 1: Plain verified scalars ("0.8") on 2 papers -> meta-analysis files MUST be omitted
    with open_store(isolated_data_dir / "scalar") as db:
        project = create_project(db, "Scalar Export")
        revision = save_draft(db, project, protocol)
        approve_protocol(db, revision, "researcher")
        scalar_records = [
            {"title": "Scalar Paper 1", "abstract": QUOTE, "doi": "10.5555/scalar.1", "year": 2024},
            {"title": "Scalar Paper 2", "abstract": QUOTE, "doi": "10.5555/scalar.2", "year": 2025},
        ]
        import_records(
            db,
            project,
            revision,
            "Synthetic A",
            scalar_records,
            raw=json.dumps(scalar_records).encode("utf-8"),
            query="intervention X",
        )
        for paper in list_papers(db, project, revision):
            decide(db, project, revision, paper["id"], "V1", "INCLUDE", "Match", QUOTE, "researcher")
            doc = attach_pdf(db, project, paper["id"], pdf_bytes)
            decide(db, project, revision, paper["id"], "V2", "INCLUDE", "Full text", QUOTE, "researcher", page=1)
            save_evidence(
                db, project, revision, paper["id"], "Kết quả", "0.8", doc, 1, QUOTE, "researcher",
                numeric_result_verified=True,
            )
        snap = create_snapshot(db, revision)
        zip_bytes = export_snapshot(db, snap, "draft")
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
            names = set(archive.namelist())
            assert "meta-analysis.json" not in names
            assert "forest-plot.svg" not in names
            assert "funnel-plot.svg" not in names

    # Case 2: >= 2 complete verified studies -> deterministic inclusion & manifest hashing
    with open_store(isolated_data_dir / "structured") as db:
        project = create_project(db, "Structured Meta Export")
        revision = save_draft(db, project, {**protocol, "meta_analysis": {"measure": "MD", "model": "random"}})
        approve_protocol(db, revision, "researcher")
        structured_records = [
            {"title": "Meta Paper 1", "abstract": QUOTE, "doi": "10.5555/meta.1", "year": 2024},
            {"title": "Meta Paper 2", "abstract": QUOTE, "doi": "10.5555/meta.2", "year": 2024},
            {"title": "Meta Paper 3", "abstract": QUOTE, "doi": "10.5555/meta.3", "year": 2025},
        ]
        import_records(
            db,
            project,
            revision,
            "Synthetic A",
            structured_records,
            raw=json.dumps(structured_records).encode("utf-8"),
            query="intervention X",
        )
        papers = sorted(list_papers(db, project, revision), key=lambda p: p["title"])
        payloads = [
            '{"effect": 0.40, "se": 0.10}',
            "effect=0.70; se=0.15",
            "mean1=12, sd1=3, n1=25, mean2=10, sd2=4, n2=25",
        ]
        for paper, val in zip(papers, payloads):
            decide(db, project, revision, paper["id"], "V1", "INCLUDE", "Match", QUOTE, "researcher")
            doc = attach_pdf(db, project, paper["id"], pdf_bytes)
            decide(db, project, revision, paper["id"], "V2", "INCLUDE", "Full text", QUOTE, "researcher", page=1)
            save_evidence(
                db, project, revision, paper["id"], "Kết quả", val, doc, 1, QUOTE, "researcher",
                numeric_result_verified=True,
            )
        snap = create_snapshot(db, revision)
        first = export_snapshot(db, snap, "draft")
        second = export_snapshot(db, snap, "draft")

        with zipfile.ZipFile(io.BytesIO(first)) as z1, zipfile.ZipFile(io.BytesIO(second)) as z2:
            for member in ("meta-analysis.json", "forest-plot.svg", "funnel-plot.svg"):
                assert member in z1.namelist()
                assert z1.read(member) == z2.read(member)
            manifest = json.loads(z1.read("manifest.json"))
            for member in ("meta-analysis.json", "forest-plot.svg", "funnel-plot.svg"):
                assert hashlib.sha256(z1.read(member)).hexdigest() == manifest["files"][member]
            meta_json = json.loads(z1.read("meta-analysis.json"))
            assert meta_json["k"] == 3
            assert meta_json["measure"] == "MD"
            assert meta_json["model"] == "random"
            assert meta_json["egger_p_value"] is not None
            ET.fromstring(z1.read("forest-plot.svg").decode("utf-8"))
            ET.fromstring(z1.read("funnel-plot.svg").decode("utf-8"))
