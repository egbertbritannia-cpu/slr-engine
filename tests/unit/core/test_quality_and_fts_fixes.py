from __future__ import annotations

import sqlite3
from slr_engine.ai import retrieval
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.reporting.quality import gap_report, readiness
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.review.stages import latest_reviews, record_review, review_freshness
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.synthesis.synthesis import save_gap
from slr_engine.workflows.extraction.documents import attach_pdf
from tests.integration.test_acceptance_core import FIXTURES, QUOTE, import_csv, included_paper, study


def test_same_timestamp_marks_both_review_freshness_and_readiness_stale(study):
    db, project, revision, _ = study
    import_csv(study)
    record_review(db, project, revision, "discovery", "approved", "researcher", "ok")
    checkpoint_time = latest_reviews(db, project, revision)["discovery"]["created_at"]
    with db.connection:
        db.connection.execute(
            "UPDATE source_runs SET created_at=? WHERE project_id=? AND protocol_id=?",
            (checkpoint_time, project, revision),
        )
    assert review_freshness(db, project, revision)["discovery"] is True
    snap = get_snapshot(db, create_snapshot(db, revision))["content"]
    state = readiness(snap)
    assert any("discovery: dữ liệu đã thay đổi" in p for p in state["problems"])


def test_gap_report_ignores_low_confidence_or_unverified_solved_and_flags_weak_foundation(study):
    db, project, revision, _ = study
    records = [
        {"title": f"Study {idx}", "abstract": f"Abstract {idx}", "year": 2023,
         "authors": [f"Group{idx} Author"], "doi": f"10.1000/gap.{idx}"}
        for idx in range(4)
    ]
    import_records(db, project, revision, "Synthetic A", records, raw=b"raw", query="heritage QA")
    papers = list_papers(db, project, revision)
    support_eids = []
    for idx, p in enumerate(papers[:3]):
        decide(db, project, revision, p["id"], "V1", "INCLUDE", "ok", p["title"], "researcher")
        doc = attach_pdf(db, project, p["id"], (FIXTURES / "source.pdf").read_bytes())
        decide(db, project, revision, p["id"], "V2", "INCLUDE", "ok", QUOTE, "researcher", page=1, near_rq=["P", "I", "O"])
        lim = save_evidence(db, project, revision, p["id"], "Hạn chế", QUOTE, doc, 1, QUOTE, "researcher")
        save_evidence(db, project, revision, p["id"], "Tin cậy", "Thấp", doc, 1, QUOTE, "researcher")
        support_eids.append(lim)

    # 4th paper claimed as solving the gap, but has Tin cậy == Thấp and unverified numeric result
    p4 = papers[3]
    decide(db, project, revision, p4["id"], "V1", "INCLUDE", "ok", p4["title"], "researcher")
    doc4 = attach_pdf(db, project, p4["id"], (FIXTURES / "source.pdf").read_bytes())
    decide(db, project, revision, p4["id"], "V2", "INCLUDE", "ok", QUOTE, "researcher", page=1, near_rq=["P", "I", "O"])
    solved_eid = save_evidence(db, project, revision, p4["id"], "Kết quả", QUOTE, doc4, 1, QUOTE, "researcher",
                               numeric_result_verified=False)
    save_evidence(db, project, revision, p4["id"], "Tin cậy", "Thấp", doc4, 1, QUOTE, "researcher")

    save_gap(db, project, revision, "RQ?", "Lack of large benchmark", "GAP-D",
             support_eids, [], [solved_eid], "Collect OA dataset", "researcher")
    snap = get_snapshot(db, create_snapshot(db, revision))["content"]
    report = gap_report(snap)[0]
    assert report["unverified_solved_evidence_ids"] == [solved_eid]
    assert report["verified_solved_evidence_ids"] == []
    assert report["strength"] == "strong_candidate"
    assert report["low_confidence_foundation"] is True
    assert "nền yếu" in " ".join(report.get("warnings", [])).lower()


def test_hybrid_search_queries_persistent_ai_passage_fts_without_in_memory_sqlite(study, monkeypatch):
    db, project, revision, _ = study
    paper, doc = included_paper(study)
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, doc, "embedding")

    orig_connect = sqlite3.connect

    def forbid_memory_connect(target, *a, **kw):
        if target == ":memory:":
            raise AssertionError("Should query persistent ai_passage_fts instead of rebuilding :memory: FTS5")
        return orig_connect(target, *a, **kw)

    monkeypatch.setattr(retrieval.sqlite3, "connect", forbid_memory_connect)
    details = retrieval.hybrid_search_details(db, project, revision, "synthetic benchmark recall", 2)
    assert details["lexical_order"]
