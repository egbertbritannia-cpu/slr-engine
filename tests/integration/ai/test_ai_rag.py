"""Evidence must remain traceable through a frozen snapshot."""

import json

from slr_engine.ai import evidence_graph, rag, retrieval
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from tests.integration.test_acceptance_core import study, included_paper, QUOTE


def test_snapshot_links_approved_evidence_to_indexed_passage(study, monkeypatch):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    evidence = save_evidence(db, project, revision, paper, "Metric", "Recall",
                             document, 1, QUOTE, "researcher")
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, document, "embedding")
    snapshot = create_snapshot(db, revision)
    _, _, matches = evidence_graph._eligible(db, snapshot, include_overlaps=True)
    assert any(item[0] == evidence and item[2] == QUOTE for item in matches)
    content = get_snapshot(db, snapshot)["content"]
    value = next(item for item in content["evidence"] if item["id"] == evidence)
    for item in content["documents"]:
        item.pop("pages", None)
    assert evidence_graph._passage_for_evidence(content, value)[2] == QUOTE


def test_rag_rejects_invented_evidence_and_saves_valid_citation(study, monkeypatch):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    evidence = save_evidence(db, project, revision, paper, "Metric", "Recall",
                             document, 1, QUOTE, "researcher")
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, document, "embedding")
    snapshot = create_snapshot(db, revision)
    passage = evidence_graph._eligible(db, snapshot)[2][0][1]
    monkeypatch.setattr(rag, "model_identity", lambda model: "generation-digest")
    monkeypatch.setattr(rag, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(rag, "ollama_base", lambda: "http://127.0.0.1:12345")
    monkeypatch.setattr(rag, "rerank", lambda db, project, rq, ids, model, **kwargs:
                        {"passage_ids": ids, "original_order": ids})

    class Response:
        def __init__(self, evidence_id):
            self.evidence_id = evidence_id

        def raise_for_status(self):
            pass

        def json(self):
            claim = {"text": "Recall was 0.8.", "citations": [
                {"passage_id": passage, "evidence_id": self.evidence_id, "quote": QUOTE}]}
            return {"response": json.dumps({"claims": [claim]})}

    monkeypatch.setattr(rag.httpx, "post", lambda *args, **kwargs: Response("invented"))
    rejected = rag.draft_answer(db, snapshot, "Recall benchmark", "model", 5)
    assert rejected["status"] == "invalid_output"
    assert rejected["invalid_claims"] == 1
    monkeypatch.setattr(rag.httpx, "post", lambda *args, **kwargs: Response(evidence))
    accepted = rag.draft_answer(db, snapshot, "Recall benchmark", "model", 5)
    assert accepted["status"] == "reviewing"
    assert accepted["claims"][0]["citations"][0]["evidence_id"] == evidence


def test_quote_crossing_chunk_boundary_keeps_exact_page_offsets(study, monkeypatch):
    import pymupdf
    from slr_engine.workflows.extraction.documents import attach_pdf, latest_document
    from slr_engine.workflows.screening.screening import decide
    db, project, revision, _ = study
    paper, old_document = included_paper(study)
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        text = '\n'.join('Row %03d: heritage benchmark measurements.' % n for n in range(80))
        assert page.insert_textbox(pymupdf.Rect(30,30,560,800), text, fontsize=6) >= 0
        document = attach_pdf(db, project, paper, pdf.tobytes())
    page_text = latest_document(db,paper)['pages'][0]
    quote = page_text[1100:1320]
    assert len(quote) == 220
    decide(db,project,revision,paper,'V2','INCLUDE','Updated long PDF',quote,'researcher',page=1)
    evidence = save_evidence(db,project,revision,paper,'Metric','Synthetic measurements',document,1,quote,'researcher')
    monkeypatch.setattr(retrieval,'model_identity',lambda model:'digest')
    monkeypatch.setattr(retrieval,'ollama_version',lambda:'runtime')
    monkeypatch.setattr(retrieval,'_embeddings',lambda model,texts:[[1.0] for _ in texts])
    retrieval.index_document(db,project,document,'embedding')
    snapshot=create_snapshot(db,revision)
    content=get_snapshot(db,snapshot)['content']
    value=next(r for r in content['evidence'] if r['id']==evidence)
    for legacy in (False,True):
        if legacy:
            for doc in content['documents']: doc.pop('pages',None)
        matches=evidence_graph._passages_for_evidence(content,value)
        assert len(matches)>=2
        for eid,pid,excerpt in matches:
            passage=next(r for r in content['ai_passages'] if r['id']==pid)
            assert eid==evidence and excerpt in quote and excerpt in passage['text']
            assert passage['page']==1 and passage['document_id']==document


def test_question_without_support_stays_insufficient_and_creates_no_claim(study, fake_services, monkeypatch):
    from tests.integration.test_acceptance_core import FIXTURES
    db,project,revision,_=study
    paper,document=included_paper(study)
    save_evidence(db,project,revision,paper,'Metric','Recall',document,1,QUOTE,'researcher')
    monkeypatch.setattr(retrieval,'model_identity',lambda model:'digest')
    monkeypatch.setattr(retrieval,'ollama_version',lambda:'runtime')
    monkeypatch.setattr(retrieval,'_embeddings',lambda model,texts:[[1.0] for _ in texts])
    retrieval.index_document(db,project,document,'embedding')
    monkeypatch.setattr(rag,'model_identity',lambda model:'digest')
    monkeypatch.setattr(rag,'ollama_version',lambda:'runtime')
    monkeypatch.setattr(rag,'rerank',lambda db,project,rq,ids,model,**kw:{'passage_ids':ids,'original_order':ids})
    fake_services.enqueue('POST','/api/generate',{'json':{'response':'{"claims":[]}'}})
    question=json.loads((FIXTURES/'ai/workflow-gold.json').read_text(encoding='utf8'))['unsupported_question']
    result=rag.draft_answer(db,create_snapshot(db,revision),question,'model',5)
    assert result['status']=='insufficient_evidence' and result['claims']==[]
    assert db.connection.execute('SELECT COUNT(*) FROM claims').fetchone()[0]==0
