"""Protocol and critic outputs remain reviewable without implicit handoff."""
import json
import pytest
from slr_engine.core.worker import run_next
from slr_engine.core.jobs import job_status
from slr_engine.workflows.protocol import suggest_protocol_recorded
from slr_engine.ai.agents.critic import queue_critique, process_critique, resolve_finding
from slr_engine.ai.agents.agent_runs import agent_result
from slr_engine.workflows.extraction.evidence import save_evidence
from tests.integration.test_acceptance_core import study, included_paper, QUOTE


def enqueue_identity(fake_services):
    fake_services.enqueue('GET', '/api/tags', *([{'json': {'models': [{'name': 'model', 'digest': 'digest'}]}}] * 12))
    fake_services.enqueue('GET', '/api/version', *([{'json': {'version': 'runtime'}}] * 12))


def test_protocol_invalid_and_valid_outputs_preserve_review_boundary(study, fake_services):
    db, project, revision, _ = study
    enqueue_identity(fake_services)
    fake_services.enqueue('POST', '/api/generate', {'json': {'response': 'not json'}},
        {'json': {'response': json.dumps({'rq': 'Synthetic proposed question'})}})
    with pytest.raises(ValueError):
        suggest_protocol_recorded(db, project, 'heritage', 'model')
    result = suggest_protocol_recorded(db, project, 'heritage', 'model')
    rows = db.connection.execute('SELECT status,model_digest,prompt_hash,runtime FROM ai_protocol_suggestions ORDER BY rowid').fetchall()
    assert [r[0] for r in rows] == ['failed', 'reviewing']
    assert all(r[1] == 'digest' and r[2] and r[3] == 'runtime' for r in rows)
    assert result['output']['rq'] == 'Synthetic proposed question'
    assert db.connection.execute('SELECT COUNT(*) FROM jobs').fetchone()[0] == 0


def test_resume_has_one_reviewable_result(study, fake_services):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    evidence = save_evidence(db, project, revision, paper, 'Metric', 'Recall', document, 1, QUOTE, 'fixture-primary')
    enqueue_identity(fake_services)
    fake_services.enqueue('POST', '/api/generate', {'json': {'response': '{"verdict":"CONFLICT","reason":"Fixed fixture mismatch requires review"}'}})
    job = queue_critique(db, project, revision, evidence, 'model')
    assert run_next(db, {'critic_evidence': process_critique})
    original = agent_result(db, job)
    assert original['role'] == 'critic'
    assert original['model_digest'] == 'digest' and original['prompt_hash']
    assert original['source_refs']['evidence_id'] == evidence
    # Replay at the exact handler-persisted boundary; no second inference or finding.
    result = process_critique(db, original['input_ref'])
    assert result == original['output']
    assert db.connection.execute('SELECT COUNT(*) FROM critic_findings').fetchone()[0] == 1
    assert db.connection.execute('SELECT status FROM critic_findings').fetchone()[0] == 'pending'
    assert db.connection.execute("SELECT COUNT(*) FROM jobs WHERE status='pending'").fetchone()[0] == 0
    resolve_finding(db, project, revision, result['finding_id'], 'fixture-primary', 'retain', 'Explicit fixture review')
    assert db.connection.execute('SELECT status FROM critic_findings').fetchone()[0] == 'resolved'
    assert job_status(db, job)['status'] == 'done'


def test_v2_page_outputs_do_not_replace_reviewed_decision(study, fake_services):
    from slr_engine.workflows.screening.v2 import start_v2, process_v2_page, v2_summary
    from slr_engine.workflows.screening.screening import current_v2
    db,project,revision,_=study
    paper,_=included_paper(study)
    before=current_v2(db,paper,revision)
    enqueue_identity(fake_services)
    fake_services.enqueue('POST','/api/generate',{'json':{'response':'malformed'}},
        {'json':{'response':'malformed'}})
    run=start_v2(db,project,revision,paper,'model')
    for _ in range(2): assert run_next(db,{'v2_page':process_v2_page})
    summary=v2_summary(db,run)
    assert summary['status']=='completed'
    assert current_v2(db,paper,revision)['id']==before['id']
    assert db.connection.execute('SELECT COUNT(*) FROM v2_page_results WHERE run_id=?',(run,)).fetchone()[0]==2
    assert db.connection.execute("SELECT COUNT(*) FROM jobs WHERE status='pending'").fetchone()[0]==0
