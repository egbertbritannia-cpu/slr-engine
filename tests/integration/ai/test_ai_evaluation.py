"""Missing evaluation measurements must remain visible."""

from slr_engine.ai.evaluation.ai_evaluation import evaluate_ai
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set
from slr_engine.workflows.reporting.snapshot import create_snapshot
from tests.integration.test_acceptance_core import study
from tests.integration.test_acceptance_core import included_paper
from slr_engine.ai import retrieval
from slr_engine.workflows.reporting.snapshot import get_snapshot
import hashlib
import json
import pytest


@pytest.mark.parametrize(("threshold", "invalid", "expected"), [
    (0.5, False, "passed"), (0.6, False, "failed"), (0.5, True, "failed"),
])
def test_report_matches_fixed_reference_metrics(study, monkeypatch, threshold, invalid, expected):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, document, "embedding")
    reference = freeze_eval_set(db, project, revision, {"dataset_kind": "synthetic"})
    snapshot_id = create_snapshot(db, revision)
    snapshot = get_snapshot(db, snapshot_id)
    content = snapshot["content"]
    passage_ids = [row["id"] for row in content["ai_passages"] if row["paper_id"] == paper]
    assert len(passage_ids) == 2
    other_ids = [row["id"] for row in content["papers"] if row["id"] != paper]
    train_in, train_out, replay = other_ids[:3]
    manifest = {"dataset_kind": "synthetic",
        "train": [{"paper_id": train_in, "label": "INCLUDE"}, {"paper_id": train_out, "label": "EXCLUDE"}],
        "replay": [{"paper_id": replay, "label": "INCLUDE"}],
        "holdout": [{"paper_id": paper, "label": "INCLUDE"}],
        "retrieval_queries": [{"question": "benchmark", "passage_ids": passage_ids}],
        "extraction": [{"paper_id": paper, "field": "Metric", "value": "Recall"}]}
    ref = next(row for row in content["ai_evaluation_sets"] if row["id"] == reference)
    ref["manifest"] = json.dumps(manifest)
    ref["sha256"] = hashlib.sha256(ref["manifest"].encode()).hexdigest()
    stamp = snapshot["created_at"]
    config = content["protocol"]["content"]
    config["ai_evaluation"] = {"k": 1, "reading_budget": 1, "max_invalid_screening_outputs": 0,
        "thresholds": {"retain_recall": 1, "retain_precision": 1, "recall_at_k": threshold,
                       "mrr_after": 1, "extraction_accuracy": 1, "claim_support": 1, "active_recall_at_budget": 1}}
    content["screening_inputs"] = [{"paper_ids": json.dumps([train_in, train_out, replay, paper]),
                                    "paper_metadata": "{}"}]
    content["screening_runs"] = [
        {"id": "pilot", "mode": "pilot"},
        {"id": "full", "mode": "full", "created_at": stamp, "paper_ids": json.dumps([paper]),
         "pilot_run_id": "pilot", "model_digest": "digest", "prompt_hash": "prompt"}]
    content["pilot_reference"] = [{"run_id": "pilot", "paper_id": train_in, "label": "INCLUDE"}]
    content["screening_proposals"] = [
        {"run_id": "pilot", "paper_id": train_in, "label": "INCLUDE"},
        {"run_id": "full", "paper_id": paper, "label": "INCLUDE", "details": json.dumps({"invalid_output": invalid})}]
    v2 = next(row for row in content["decisions"] if row["paper_id"] == paper and row["stage"] == "V2")
    content["extraction_runs"] = [{"id": "extract", "paper_id": paper, "created_at": stamp,
        "document_id": document, "basis_v2_id": v2["id"], "status": "completed", "model_digest": "digest"}]
    content["extraction_proposals"] = [{"id": "proposal", "run_id": "extract", "field": "Metric", "value": "Recall", "status": "needs_review"}]
    content["ai_rag_runs"] = [{"id": "rag", "snapshot_id": snapshot_id, "question": "benchmark",
        "model_digest": "digest", "prompt_hash": "prompt", "runtime": "runtime", "result": '{"claims":[{}]}'}]
    content["ai_claim_assessments"] = [{"rag_run_id": "rag", "claim_index": 0, "supported": 1}]
    content["ai_retrieval_batches"] = [{"id": "batch", "evaluation_set_id": reference}]
    ranking = {"passage_ids": passage_ids, "original_order": list(reversed(passage_ids)), "run_id": "rank"}
    result = {"retrieval_order": passage_ids, "reranked_order": passage_ids, "reranking": ranking,
              "retrieval": {"mode": "hybrid", "warnings": [], "lexical_order": passage_ids, "semantic_order": passage_ids}}
    content["ai_retrieval_runs"] = [{"id": "retrieval", "evaluation_set_id": reference, "batch_id": "batch",
        "question": "benchmark", "model_digest": "digest", "runtime": "runtime", "result": json.dumps(result)}]
    # Store a fixed historical measurement fixture with a valid snapshot hash.
    serialized = json.dumps(content)
    with db.connection:
        db.connection.execute("UPDATE snapshots SET content=?,sha256=? WHERE id=?",
                             (serialized, hashlib.sha256(serialized.encode()).hexdigest(), snapshot_id))
    report = evaluate_ai(db, snapshot_id, reference)
    assert report["metrics"]["recall_at_k"] == 0.5
    assert report["metrics"]["mrr_before"] == 1.0
    assert report["metrics"]["mrr_after"] == 1.0
    assert report["metrics"]["extraction_accuracy"] == 1.0
    assert report["verdict"] == expected


def test_empty_reference_is_unmeasured(study):
    db, project, revision, _ = study
    reference = freeze_eval_set(db, project, revision, {"dataset_kind": "synthetic"})
    snapshot = create_snapshot(db, revision)
    report = evaluate_ai(db, snapshot, reference)
    assert report["verdict"] == "unmeasured"
    assert report["quality_scope"] == "synthetic_only"
    assert report["metrics"]["recall_at_k"] is None
    assert report["metrics"]["extraction_accuracy"] is None
