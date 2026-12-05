"""Semantic Scholar retries preserve source provenance."""

import pytest

from slr_engine.core.jobs import RetryLater
from slr_engine.workflows.search.source_adapters import start_source_search, process_semantic_scholar_page
from tests.integration.test_acceptance_core import study
from tests.integration.test_acceptance_core import FIXTURES
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.extraction.documents import fetch_oa_with_fallback, latest_document


def test_semantic_search_retries_and_replays_one_page(study, fake_services, monkeypatch):
    db, project, revision, _ = study
    monkeypatch.setenv("SLR_SEMANTIC_SCHOLAR_BASE_URL", fake_services.url)
    path = "/graph/v1/paper/search/bulk"
    fake_services.enqueue("GET", path, {"status": 429, "headers": {"Retry-After": "1"}},
                         {"json": {"total": 1, "data": [{"paperId": "s1",
                          "title": "Synthetic question answering", "year": 2025,
                          "externalIds": {"DOI": "10.1234/synthetic"}}]}})
    batch = start_source_search(db, project, revision, "Semantic Scholar", "heritage QA")
    payload = {"batch_id": batch, "cursor": "*"}
    with pytest.raises(RetryLater):
        process_semantic_scholar_page(db, payload)
    first = process_semantic_scholar_page(db, payload)
    second = process_semantic_scholar_page(db, payload)
    assert first["run_id"] == second["run_id"]
    assert db.connection.execute("SELECT COUNT(*) FROM search_pages WHERE batch_id=?", (batch,)).fetchone()[0] == 1
    assert db.connection.execute("SELECT status FROM search_batches WHERE id=?", (batch,)).fetchone()[0] == "complete"


def test_corrupt_primary_pdf_falls_back_to_unpaywall(study, fake_services, monkeypatch):
    db, project, revision, _ = study
    monkeypatch.setenv("SLR_UNPAYWALL_BASE_URL", fake_services.url)
    import_records(db, project, revision, "Synthetic A", [{
        "title": "Synthetic fallback", "doi": "10.1234/fallback", "year": 2025,
        "open_access": {"is_oa": True}, "best_oa_location": {"pdf_url": fake_services.url + "/bad.pdf"}
    }], raw=b"synthetic fallback fixture", query="heritage QA")
    paper = list_papers(db, project, revision)[0]["id"]
    fake_services.enqueue("GET", "/v2/10.1234/fallback", {"json": {
        "best_oa_location": {"url_for_pdf": fake_services.url + "/good.pdf"}}})
    fake_services.enqueue("GET", "/bad.pdf", {"raw": b"%PDF-corrupt"})
    fake_services.enqueue("GET", "/good.pdf", {"raw": (FIXTURES / "source.pdf").read_bytes()})
    document = fetch_oa_with_fallback(db, project, paper, email="synthetic@example.test")
    assert latest_document(db, paper)["id"] == document
    assert latest_document(db, paper)["status"] == "parsed"
    assert db.connection.execute("SELECT source FROM document_origins WHERE document_id=?", (document,)).fetchone()[0] == "unpaywall"
    assert db.connection.execute("SELECT COUNT(*) FROM ai_pdf_attempts WHERE status='failed'").fetchone()[0] == 1


def test_two_sources_one_paper_with_oa_fallback(study, fake_services, monkeypatch):
    from slr_engine.workflows.search.discovery import process_openalex_page
    db, project, revision, _ = study
    monkeypatch.setenv('SLR_SEMANTIC_SCHOLAR_BASE_URL',fake_services.url)
    monkeypatch.setenv('SLR_UNPAYWALL_BASE_URL',fake_services.url)
    monkeypatch.setenv('OPENALEX_API_KEY','synthetic-local-key')
    quota={'json':{'rate_limit':{'daily_used_usd':0,'daily_remaining_usd':1,'endpoint_costs_usd':{'search':0}}}}
    fake_services.enqueue('GET','/rate-limit',quota,quota)
    fake_services.enqueue('GET','/works',{'json':{'meta':{'count':1,'next_cursor':'page-2'},'results':[
        {'id':'W1','title':'Synthetic shared benchmark','publication_year':2025,
         'doi':'https://doi.org/10.1234/shared','open_access':{'is_oa':True},
         'best_oa_location':{'pdf_url':fake_services.url+'/bad.pdf'}}]}},
        {'json':{'meta':{'count':1,'next_cursor':None},'results':[]}})
    fake_services.enqueue('GET','/graph/v1/paper/search/bulk',{'json':{'total':1,'token':'page-2','data':[
        {'paperId':'S1','title':'Synthetic shared benchmark','year':2025,'externalIds':{'DOI':'10.1234/SHARED'}}]}},
        {'json':{'total':1,'data':[]}})
    for source,handler in [('OpenAlex',process_openalex_page),('Semantic Scholar',process_semantic_scholar_page)]:
        batch=start_source_search(db,project,revision,source,'heritage QA')
        first=handler(db,{'batch_id':batch,'cursor':'*'})
        assert first['next_cursor']=='page-2'
        final=handler(db,{'batch_id':batch,'cursor':'page-2'})
        assert final['next_cursor'] is None
        assert handler(db,{'batch_id':batch,'cursor':'*'})['run_id']==first['run_id']
    papers=list_papers(db,project,revision)
    assert len(papers)==1
    paper=papers[0]['id']
    assert db.connection.execute('SELECT COUNT(*) FROM source_records WHERE paper_id=?',(paper,)).fetchone()[0]==2
    assert db.connection.execute("SELECT COUNT(*) FROM search_batches WHERE status='complete'").fetchone()[0]==2
    fake_services.enqueue('GET','/v2/10.1234/shared',{'json':{'best_oa_location':{'url_for_pdf':fake_services.url+'/good.pdf'}}})
    fake_services.enqueue('GET','/bad.pdf',{'raw':b'%PDF-corrupt'})
    fake_services.enqueue('GET','/good.pdf',{'raw':(FIXTURES/'source.pdf').read_bytes()})
    document=fetch_oa_with_fallback(db,project,paper,email='fixture@example.test')
    assert db.connection.execute('SELECT source FROM document_origins WHERE document_id=?',(document,)).fetchone()[0]=='unpaywall'
    assert db.connection.execute("SELECT COUNT(*) FROM ai_pdf_attempts WHERE status='failed'").fetchone()[0]==1


def test_missing_doi_and_exhausted_pdf_candidates_are_visible(study, fake_services):
    db,project,revision,_=study
    import_records(db,project,revision,'Synthetic A',[{'title':'No DOI or PDF','year':2025}],raw=b'no DOI fixture')
    paper=list_papers(db,project,revision)[0]['id']
    with pytest.raises(ValueError,match='PDF'):
        fetch_oa_with_fallback(db,project,paper)
    assert latest_document(db,paper) is None
    assert not any(r['path'].startswith('/v2/') for r in fake_services.requests)
