"""Reranking must preserve the candidate set when the model fails."""

import httpx
import json

from slr_engine.core.store import create_project, open_store
from slr_engine.workflow import reranking


def test_timeout_preserves_original_order(isolated_data_dir, monkeypatch):
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Synthetic review")
        monkeypatch.setattr(reranking, "read_passage", lambda db, project, pid: {"id": pid, "text": pid})
        monkeypatch.setattr(reranking, "model_identity", lambda model: "model-digest")
        monkeypatch.setattr(reranking, "ollama_base", lambda: "http://127.0.0.1:12345")

        def timeout(*args, **kwargs):
            raise httpx.ReadTimeout("synthetic timeout")

        monkeypatch.setattr(reranking.httpx, "post", timeout)
        result = reranking.rerank(db, project, "research question", ["p1", "p2"], "model", include_details=True)
        assert result["passage_ids"] == ["p1", "p2"]
        assert "timeout" in result["fallback_reason"]
        assert db.connection.execute("SELECT COUNT(*) FROM ai_rerank_runs WHERE id=?", (result["run_id"],)).fetchone()[0] == 1


def test_rerank_preserves_candidates_and_orders_fixed_scores(isolated_data_dir, monkeypatch):
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Synthetic relevance")
        monkeypatch.setattr(reranking, "read_passage", lambda db, project, pid: {"id": pid, "text": pid})
        monkeypatch.setattr(reranking, "model_identity", lambda model: "digest")
        monkeypatch.setattr(reranking, "ollama_base", lambda: "http://127.0.0.1:12345")
        scores = iter([0, 3])
        def response(*args, **kwargs):
            return httpx.Response(200, request=httpx.Request("POST", args[0]),
                                  json={"response": json.dumps({"score": next(scores)})})
        monkeypatch.setattr(reranking.httpx, "post", response)
        assert reranking.rerank(db, project, "question", ["unrelated", "relevant"], "model") == ["relevant", "unrelated"]
