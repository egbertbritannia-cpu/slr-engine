"""Reviewed graph links follow frozen snapshots and review history."""

from slr_engine.ai import evidence_graph, retrieval
from slr_engine.workflows.search.discovery import list_papers
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.reporting.snapshot import create_snapshot
from tests.integration.test_acceptance_core import study, included_paper, QUOTE, FIXTURES


def test_only_approved_current_edges_expand_context(study, monkeypatch):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    second = next(row["id"] for row in list_papers(db, project, revision) if row["id"] != paper)
    title = next(row["title"] for row in list_papers(db, project, revision) if row["id"] == second)
    decide(db, project, revision, second, "V1", "INCLUDE", "Synthetic", title, "researcher")
    second_document = attach_pdf(db, project, second, (FIXTURES / "source.pdf").read_bytes())
    decide(db, project, revision, second, "V2", "INCLUDE", "Synthetic", QUOTE, "researcher",
           page=1, near_rq=["P", "I", "O"])
    for pid, doc in ((paper, document), (second, second_document)):
        save_evidence(db, project, revision, pid, "Metric", "Recall", doc, 1, QUOTE, "researcher")
    for module in (retrieval, evidence_graph):
        monkeypatch.setattr(module, "model_identity", lambda model: "digest")
        monkeypatch.setattr(module, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    for doc in (document, second_document):
        retrieval.index_document(db, project, doc, "embedding")
    before = create_snapshot(db, revision)
    class Response:
        def raise_for_status(self):
            pass
        def json(self):
            return {"response": '{"relation":"supports","explanation":"Synthetic agreement"}'}
    monkeypatch.setattr(evidence_graph, "ollama_base", lambda: "http://127.0.0.1:12345")
    monkeypatch.setattr(evidence_graph.httpx, "post", lambda *args, **kwargs: Response())
    edge = evidence_graph.propose_edges(db, before, "model")[0]
    source, target = db.connection.execute(
        "SELECT source_passage_id,target_passage_id FROM ai_graph_edges WHERE id=?", (edge,)).fetchone()
    pending = create_snapshot(db, revision)
    assert evidence_graph.graph_expansion(db, pending, [source]) == ([], [])
    evidence_graph.review_edge(db, edge, "approved", "researcher")
    approved = create_snapshot(db, revision)
    assert evidence_graph.graph_expansion(db, approved, [source]) == ([target], [edge])
    # A real RAG trace records the approved edge; revocation must invalidate that claim.
    import json
    from slr_engine.ai import rag
    from slr_engine.workflows.reporting.quality import readiness
    from slr_engine.workflows.reporting.snapshot import get_snapshot
    source_evidence=db.connection.execute('SELECT source_evidence_id FROM ai_graph_edges WHERE id=?',(edge,)).fetchone()[0]
    class GroundedResponse:
        def raise_for_status(self): pass
        def json(self):
            return {'response':json.dumps({'claims':[{'text':'The synthetic study reports recall 0.8.',
                'citations':[{'passage_id':source,'evidence_id':source_evidence,'quote':QUOTE}]}]})}
    monkeypatch.setattr(rag,'model_identity',lambda model:'digest')
    monkeypatch.setattr(rag,'ollama_version',lambda:'runtime')
    monkeypatch.setattr(rag,'ollama_base',lambda:'http://127.0.0.1:12345')
    monkeypatch.setattr(rag,'rerank',lambda db,project,rq,ids,model,**kw:{'passage_ids':ids,'original_order':ids})
    monkeypatch.setattr(rag.httpx,'post',lambda *args,**kw:GroundedResponse())
    answer=rag.draft_answer(db,approved,'Recall benchmark','model',5)
    assert answer['edge_ids']==[edge]
    rag.approve_rag_claim(db,answer['trace_id'],0,'researcher')
    traced=create_snapshot(db,revision)
    assert not any('quan hệ đã thay đổi' in problem for problem in readiness(get_snapshot(db,traced)['content'])['problems'])
    evidence_graph.review_edge(db, edge, "revoked", "researcher")
    revoked = create_snapshot(db, revision)
    assert evidence_graph.graph_expansion(db, revoked, [source]) == ([], [])
    assert evidence_graph.graph_expansion(db, approved, [source]) == ([target], [edge])
    assert any('quan hệ đã thay đổi' in problem for problem in readiness(get_snapshot(db,revoked)['content'])['problems'])
    import io, json, zipfile
    from slr_engine.workflows.reporting.exporting import export_snapshot
    for snapshot, expected in ((approved, 1), (revoked, 0)):
        with zipfile.ZipFile(io.BytesIO(export_snapshot(db, snapshot, 'draft'))) as archive:
            assert len(json.loads(archive.read('ai/relations.json'))['edges']) == expected
            history = json.loads(archive.read('audit/ai-relation-history.json'))
            assert history


def test_graph_skips_same_paper_pairs_and_caps_neighbors(study, monkeypatch):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    second = next(row["id"] for row in list_papers(db, project, revision) if row["id"] != paper)
    title = next(row["title"] for row in list_papers(db, project, revision) if row["id"] == second)
    decide(db, project, revision, second, "V1", "INCLUDE", "Synthetic", title, "researcher")
    second_document = attach_pdf(db, project, second, (FIXTURES / "source.pdf").read_bytes())
    decide(db, project, revision, second, "V2", "INCLUDE", "Synthetic", QUOTE, "researcher",
           page=1, near_rq=["P", "I", "O"])
    # Two quoted evidence cells on `paper`, one on `second` -> only 2 cross-paper pairs (not 3!)
    save_evidence(db, project, revision, paper, "Metric", "Recall", document, 1, QUOTE, "researcher")
    save_evidence(db, project, revision, paper, "Kết quả", "0.8", document, 1, QUOTE, "researcher")
    save_evidence(db, project, revision, second, "Metric", "Recall", second_document, 1, QUOTE, "researcher")
    for module in (retrieval, evidence_graph):
        monkeypatch.setattr(module, "model_identity", lambda model: "digest")
        monkeypatch.setattr(module, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    for doc in (document, second_document):
        retrieval.index_document(db, project, doc, "embedding")
    snap = create_snapshot(db, revision)
    queued = evidence_graph.queue_edge_proposals(db, snap, "model")
    assert queued == 2

