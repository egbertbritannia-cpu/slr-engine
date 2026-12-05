"""Evaluate extraction against a reference frozen before queued model work."""

import json

from slr_engine.core.worker import run_next
from slr_engine.ai.evaluation.ai_evaluation import evaluate_ai
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set
from slr_engine.workflows.extraction.extraction import start_extraction, process_evidence_page, approve_evidence_proposal
from slr_engine.workflows.reporting.snapshot import create_snapshot
from tests.integration.test_acceptance_core import study, included_paper, QUOTE


def test_extraction_matches_prelocked_reference_and_requires_review(study, fake_services):
    db, project, revision, _ = study
    paper, _ = included_paper(study)
    reference = freeze_eval_set(db, project, revision, {
        "dataset_kind": "synthetic", "holdout": [{"paper_id": paper, "label": "INCLUDE"}],
        "extraction": [{"paper_id": paper, "field": "Metric", "value": "Recall"}]})
    tags = {"json": {"models": [{"name": "model", "digest": "digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 8))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 8))
    entry = {"field": "Metric", "value": "Recall", "quote": QUOTE,
             "metric": "Recall", "unit": "", "dataset": "synthetic",
             "comparator": "", "condition": "synthetic benchmark"}
    fake_services.enqueue("POST", "/api/generate",
                         {"json": {"response": json.dumps({"entries": [entry]})}},
                         {"json": {"response": '{"entries":[]}'}})
    run = start_extraction(db, project, revision, paper, "model")
    assert run_next(db, {"evidence_page": process_evidence_page})
    assert run_next(db, {"evidence_page": process_evidence_page})
    assert db.connection.execute("SELECT status FROM evidence_extraction_runs WHERE id=?", (run,)).fetchone()[0] == "completed"
    proposal = db.connection.execute("SELECT id,status FROM evidence_proposals WHERE run_id=?", (run,)).fetchone()
    assert proposal[1] == "needs_review"
    assert db.connection.execute("SELECT COUNT(*) FROM evidence_values").fetchone()[0] == 0
    approve_evidence_proposal(db, proposal[0], "fixture-primary", specific_metric_verified=True)
    report = evaluate_ai(db, create_snapshot(db, revision), reference)
    assert report["metrics"]["extraction_accuracy"] == 1
    assert report["metrics"]["approved_extraction_accuracy"] == 1
    assert report["denominators"]["extraction_cells"] == 1
