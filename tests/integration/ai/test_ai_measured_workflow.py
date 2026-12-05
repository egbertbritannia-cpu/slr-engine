"""All evaluation dimensions measured through production jobs, with prelocked gold."""
import json
from pathlib import Path
from slr_engine.core.worker import run_next
from slr_engine.workflows.protocol import amend_protocol, approve_protocol
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.screening.automation import (freeze_screening_input, create_screening_run, save_reference,
    start_pilot, approve_pilot, process_v1_paper)
from slr_engine.ai.retrieval import index_document
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set
from slr_engine.workflows.extraction.extraction import start_extraction, process_evidence_page, approve_evidence_proposal
from slr_engine.ai.evaluation.retrieval_evaluation import queue_retrieval_evaluation, process_retrieval_evaluation
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.ai import rag, evidence_graph
from slr_engine.ai.evaluation.ai_evaluation import evaluate_ai, assess_claim
from tests.integration.test_acceptance_core import study, FIXTURES, QUOTE


def test_all_metrics_use_jobs_after_reference_freeze(study, fake_services, monkeypatch, tmp_path):
    gold = json.loads((FIXTURES / 'ai/workflow-gold.json').read_text(encoding='utf8'))
    db, project, old, config = study
    config = dict(config, ai_evaluation={'k':1,'reading_budget':1,
        'max_invalid_screening_outputs':0, 'max_invalid_rag_outputs':0,
        'thresholds':{k:v for k,v in gold['expected'].items() if k != 'mrr_before'}})
    revision = amend_protocol(db, old, config, 'fixture-primary', 'Lock all synthetic thresholds before measurement')
    approve_protocol(db, revision, 'fixture-primary')
    symbols = [r['paper_id'] for s in ('train','replay','holdout') for r in gold[s]]
    records = [{'title': symbol + (' heritage museum question answering' if symbol.endswith('-in') else ' agriculture irrigation crops'),
        'abstract': 'Heritage question answering' if symbol.endswith('-in') else 'Agriculture irrigation crops',
        'doi':'10.5555/workflow.'+symbol, 'year':2025} for symbol in symbols]
    import_records(db, project, revision, 'Synthetic A', records, raw=json.dumps(records).encode())
    mapping = {symbol:next(r['id'] for r in list_papers(db, project, revision) if r['title'].startswith(symbol+' ')) for symbol in symbols}
    paper = mapping['holdout-in']
    decide(db, project, revision, paper, 'V1','INCLUDE','Fixture eligibility','Heritage question answering','fixture-primary')
    document = attach_pdf(db, project, paper, (FIXTURES/'source.pdf').read_bytes())
    decide(db, project, revision, paper,'V2','INCLUDE','Fixture full text',QUOTE,'fixture-primary',page=1)
    tags = {'json':{'models':[{'name':'model','digest':'model-digest'},{'name':'embedding','digest':'embedding-digest'}]}}
    fake_services.enqueue('GET','/api/tags',*([tags]*100))
    fake_services.enqueue('GET','/api/version',*([{'json':{'version':'runtime'}}]*100))
    fake_services.enqueue('POST','/api/embed',{'json':{'embeddings':[[1.0],[1.0]]}},
        *([{'json':{'embeddings':[[1.0]]}}]*4))
    assert index_document(db, project, document, 'embedding') == 2
    passages = {r[1]:r[0] for r in db.connection.execute('SELECT id,page FROM ai_passages WHERE document_id=?',(document,))}
    for split in ('train','replay','holdout'):
        for row in gold[split]: row['paper_id'] = mapping[row['paper_id']]
    gold['retrieval_queries'][0]['passage_ids'] = [passages[1],passages[3]]
    gold['extraction'][0]['paper_id'] = paper
    reference = freeze_eval_set(db, project, revision, gold)
    frozen = db.connection.execute('SELECT manifest,sha256,created_at FROM ai_evaluation_sets WHERE id=?',(reference,)).fetchone()
    input_id = freeze_screening_input(db, project, revision)
    ids = json.loads(db.connection.execute('SELECT paper_ids FROM screening_inputs WHERE id=?',(input_id,)).fetchone()[0])
    labels = {r['paper_id']:r['label'] for s in ('train','replay','holdout') for r in gold[s]}
    def response(pid):
        positive = labels[pid] == 'INCLUDE'
        quote = 'Heritage question answering' if positive else 'Agriculture irrigation crops'
        assessment = {'branches':[{'id':'B1','answer':'YES' if positive else 'NO','quote':quote},
            {'id':'B2','answer':'NO','quote':quote}],
            'exclusions':[{'id':'E1','answer':'NO' if positive else 'YES','quote':quote}]}
        return {'json':{'response':json.dumps(assessment)}}
    train_ids = [r['paper_id'] for r in gold['train']]
    pilot = create_screening_run(db, project, revision,'pilot','model',train_ids,input_id)
    for pid in train_ids: save_reference(db,pilot,pid,labels[pid],'fixture-reference')
    start_pilot(db,pilot)
    fake_services.enqueue('POST','/api/generate',*[response(pid) for pid in train_ids])
    for _ in train_ids: assert run_next(db,{'v1_paper':process_v1_paper})
    approve_pilot(db,pilot,'fixture-primary')
    full = create_screening_run(db,project,revision,'full','model',ids,input_id)
    fake_services.enqueue('POST','/api/generate',*[response(pid) for pid in ids])
    for _ in ids: assert run_next(db,{'v1_paper':process_v1_paper})
    entry={'field':'Metric','value':'Recall','quote':QUOTE,'metric':'Recall','unit':'','dataset':'synthetic','comparator':'','condition':'benchmark'}
    fake_services.enqueue('POST','/api/generate',{'json':{'response':json.dumps({'entries':[entry]})}}, {'json':{'response':'{"entries":[]}'}})
    extraction=start_extraction(db,project,revision,paper,'model')
    for _ in range(2): assert run_next(db,{'evidence_page':process_evidence_page})
    proposal=db.connection.execute('SELECT id FROM evidence_proposals WHERE run_id=?',(extraction,)).fetchone()[0]
    evidence=approve_evidence_proposal(db,proposal,'fixture-primary',specific_metric_verified=True)
    fake_services.enqueue('POST','/api/generate',*([{'json':{'response':'{"score":3}'}}]*2))
    queue_retrieval_evaluation(db,create_snapshot(db,revision),reference,'model')
    assert run_next(db,{'retrieval_benchmark':process_retrieval_evaluation})
    snapshot=create_snapshot(db,revision)
    passage=evidence_graph._eligible(db,snapshot)[2][0][1]
    monkeypatch.setattr(rag,'rerank',lambda db, project, rq, ids, model, **kw: {'passage_ids':ids,'original_order':ids})
    fake_services.enqueue('POST','/api/generate',{'json':{'response':json.dumps({'claims':[{'text':'The synthetic benchmark reports recall 0.8.','citations':[{'passage_id':passage,'evidence_id':evidence,'quote':QUOTE}]}]})}})
    answer=rag.draft_answer(db,snapshot,gold['retrieval_queries'][0]['question'],'model',5)
    assert answer['status']=='reviewing'
    assess_claim(db,answer['trace_id'],0,True,'fixture-reference','Matches prewritten synthetic PDF statement')
    report=evaluate_ai(db,create_snapshot(db,revision),reference)
    (tmp_path/'measured-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    for metric,expected in gold['expected'].items(): assert report['metrics'][metric]==expected,(metric,report)
    assert report['verdict']=='passed',report
    assert report['quality_scope']=='synthetic_only'
    assert db.connection.execute('SELECT manifest,sha256,created_at FROM ai_evaluation_sets WHERE id=?',(reference,)).fetchone()==frozen
    assert report['screening_holdout']['completed']==2
