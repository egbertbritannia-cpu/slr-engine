"""Explicitly invoked live Ollama check on synthetic evidence."""

import os
import pytest

from slr_engine.ai import evidence_graph, rag, retrieval
from slr_engine.workflows.extraction.documents import render_evidence_page
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.reporting.snapshot import create_snapshot
from tests.integration.test_acceptance_core import study, included_paper, QUOTE


@pytest.mark.live
def test_real_models_index_and_ground_answer(study, monkeypatch):
    db, project, revision, _ = study
    monkeypatch.delenv("SLR_OFFLINE_TEST", raising=False)
    monkeypatch.setenv("SLR_OLLAMA_BASE_URL", os.environ.get("SLR_OLLAMA_BASE_URL", "http://127.0.0.1:11434"))
    paper, document = included_paper(study)
    evidence = save_evidence(db, project, revision, paper, "Metric", "Recall",
                             document, 1, QUOTE, "researcher")
    assert retrieval.index_document(db, project, document, "nomic-embed-text") >= 1
    snapshot = create_snapshot(db, revision)
    assert evidence_graph._eligible(db, snapshot)[2]
    result = rag.draft_answer(db, snapshot, "What recall was reported in the synthetic benchmark?",
                              "qwen3.5:4b", 5)
    assert result["status"] == "reviewing", result
    assert any(citation["evidence_id"] == evidence and citation["quote"] in QUOTE
               for claim in result["claims"] for citation in claim["citations"])
    assert render_evidence_page(db, project, document, 1, QUOTE).startswith(b"\x89PNG")
