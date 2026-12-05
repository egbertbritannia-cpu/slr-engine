"""Synthetic checks for indexing and hybrid retrieval."""

from slr_engine.ai import retrieval
from tests.integration.test_acceptance_core import study, included_paper


def test_index_and_retrieve_with_frozen_versions(study, monkeypatch):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "digest-1")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime-1")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0, 0.0] for _ in texts])
    assert retrieval.index_document(db, project, document, "embedding") >= 1
    result = retrieval.hybrid_search_details(db, project, revision, "synthetic benchmark recall", 5)
    assert result["mode"] == "hybrid"
    assert result["passage_ids"]
    passages = [retrieval.read_passage(db, project, pid) for pid in result["passage_ids"]]
    assert all(passage["paper_id"] == paper for passage in passages)
    assert any("Recall was 0.8 on the synthetic benchmark." in passage["text"] for passage in passages)
    assert result["model_digest"] == "digest-1"
    assert retrieval.hybrid_search(db, project, revision, "recall", 5, allowed_ids=set()) == []


def test_index_degrades_to_lexical_if_embedding_fails(study, monkeypatch):
    db, project, revision, _ = study
    _, document = included_paper(study)
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    def fail(model, texts):
        raise ValueError("embedding unavailable")
    monkeypatch.setattr(retrieval, "_embeddings", fail)
    import pytest
    with pytest.raises(ValueError, match="embedding unavailable"):
        retrieval.index_document(db, project, document, "embedding")
    result = retrieval.hybrid_search_details(db, project, revision, "benchmark", 5)
    assert result["mode"] == "lexical"
    assert result["passage_ids"]


def test_embedding_change_retains_frozen_index_and_passages(study, monkeypatch):
    from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
    db, project, revision, _ = study
    _, document = included_paper(study)
    monkeypatch.setattr(retrieval, 'model_identity', lambda model: model + '-digest')
    monkeypatch.setattr(retrieval, 'ollama_version', lambda: 'runtime')
    monkeypatch.setattr(retrieval, '_embeddings', lambda model, texts: [[1.0, 0.0] for _ in texts])
    retrieval.index_document(db, project, document, 'embedding-old')
    snapshot = create_snapshot(db, revision)
    frozen = get_snapshot(db, snapshot)
    old_indexes = frozen['content']['ai_document_indexes']
    ids = {r['id'] for r in frozen['content']['ai_passages']}
    retrieval.index_document(db, project, document, 'embedding-new')
    current = retrieval.hybrid_search_details(db, project, revision, 'recall', 5)
    historical = retrieval.hybrid_search_details(db, project, revision, 'recall', 5, index_rows=old_indexes, allowed_ids=ids)
    assert current['model_digest'] == 'embedding-new-digest'
    assert historical['model_digest'] == 'embedding-old-digest'
    assert set(current['passage_ids']) == set(historical['passage_ids']) == ids
    assert get_snapshot(db, snapshot)['sha256'] == frozen['sha256']
