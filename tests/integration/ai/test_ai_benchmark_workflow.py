"""Measure fixed gold passages through the persistent benchmark workflow."""

import json
from tests.support.processes import ROOT

from slr_engine.core.worker import run_next
from slr_engine.ai.evaluation.ai_evaluation import evaluate_ai
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set
from slr_engine.workflows.protocol import amend_protocol, approve_protocol
from slr_engine.ai.retrieval import index_document
from slr_engine.ai.evaluation.retrieval_evaluation import queue_retrieval_evaluation, process_retrieval_evaluation
from slr_engine.workflows.reporting.snapshot import create_snapshot
from tests.integration.test_acceptance_core import study, included_paper


def test_frozen_reference_measured_by_queued_benchmark(study, fake_services):
    gold = json.loads((ROOT / "tests/fixtures/slr/ai/references.json").read_text(encoding="utf-8"))
    db, project, old_revision, content = study
    content = dict(content, ai_evaluation={"k": 1, "reading_budget": 1, "thresholds": {"recall_at_k": .5}})
    revision = amend_protocol(db, old_revision, content, "fixture-primary", "Freeze evaluation K before measurement")
    approve_protocol(db, revision, "fixture-primary")
    paper, document = included_paper((db, project, revision, content))
    tags = {"json": {"models": [{"name": "embedding", "digest": "embedding-digest"},
                                {"name": "model", "digest": "model-digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 20))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 20))
    fake_services.enqueue("POST", "/api/embed",
                         {"json": {"embeddings": [[1.0], [1.0]]}},
                         {"json": {"embeddings": [[1.0]]}})
    assert index_document(db, project, document, "embedding") == 2
    passages = {row[1]: row[0] for row in db.connection.execute("SELECT id,page FROM ai_passages WHERE paper_id=?", (paper,))}
    gold["holdout"][0]["paper_id"] = paper
    gold["retrieval_queries"][0]["passage_ids"] = [passages[1], passages[3]]
    reference = freeze_eval_set(db, project, revision, gold)
    frozen_hash = db.connection.execute("SELECT sha256 FROM ai_evaluation_sets WHERE id=?", (reference,)).fetchone()[0]
    fake_services.enqueue("POST", "/api/generate",
                         {"json": {"response": '{"score":3}'}},
                         {"json": {"response": '{"score":0}'}})
    snapshot = create_snapshot(db, revision)
    assert queue_retrieval_evaluation(db, snapshot, reference, "model") == 1
    assert run_next(db, {"retrieval_benchmark": process_retrieval_evaluation})
    report = evaluate_ai(db, create_snapshot(db, revision), reference)
    assert report["metrics"]["recall_at_k"] == gold["expected"]["recall_at_k"]
    assert report["denominators"]["retrieval_queries"] == 1
    assert report["denominators"]["reranked_queries"] == 1
    assert report["reference_sha256"] == frozen_hash
    assert report["verdict"] == "unmeasured"
    result = json.loads(db.connection.execute("SELECT result FROM ai_retrieval_runs").fetchone()[0])
    assert result["indexed_passage_count"] == 2
