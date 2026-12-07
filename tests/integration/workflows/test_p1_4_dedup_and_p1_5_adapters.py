from __future__ import annotations

import httpx
import pytest

from slr_engine.core.jobs import RetryLater, list_project_jobs
from slr_engine.core.store import create_project, open_store
from slr_engine.core.worker import run_next
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.review.stages import retry_workflow_job
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.boolean_ast import (
    BooleanSyntaxError,
    FieldTermNode,
    NearNode,
    lint_boolean_query,
    parse_boolean_query,
    to_clinicaltrials,
    to_europepmc,
    to_openalex,
    to_pubmed,
    to_s2,
    to_scopus,
    to_wos,
)
from slr_engine.workflows.search.dedup import (
    confirm_very_high_candidates,
    list_candidates,
    word_diff_tokens,
)
from slr_engine.workflows.search.discovery import (
    import_records,
    list_papers,
    openalex_records,
    parse_import,
    repair_unicode,
    resume_search,
)
from slr_engine.workflows.search.source_adapters import (
    _europepmc_fetch,
    _pubmed_parse_xml,
    process_clinicaltrials_page,
    process_europepmc_page,
    process_pubmed_page,
    start_source_search,
)
from slr_engine.workflows.search.usage_policies import is_ai_allowed_for_paper, set_issn_policy


def _setup_project(db, sources: list[str] | None = None):
    pid = create_project(db, "P1-4 P1-5 Test")
    rev = save_draft(db, pid, {
        "profile": "Tùy chỉnh",
        "rq": "How do multimodal LLMs perform?",
        "sources": sources or ["OpenAlex", "PubMed", "EuropePMC", "ClinicalTrials.gov"],
        "search_string": "multimodal AND llm",
        "inclusion": ["Empirical study"],
        "exclusion": ["Editorial"],
        "branches": [{"id": "B1", "description": "Empirical study"}],
    })
    approve_protocol(db, rev, "lead-reviewer")
    return pid, rev


def test_repair_unicode_handles_mojibake_html_latex_and_preserves_vietnamese():
    assert repair_unicode("MÃ¼ller &amp; Garc{\\'\\i}a â€™s\x00  study\u200b") == "Müller & García ’s study"
    assert repair_unicode("M{\\\"u}ller and {\\ss}") == "Müller and ß"
    assert repair_unicode("Nguyễn Văn A &uuml;ber") == "Nguyễn Văn A über"


def test_multikey_blocking_guardrails_confidence_tiers_and_word_diff(isolated_data_dir):
    with open_store(isolated_data_dir) as db:
        pid, rev = _setup_project(db)
        # Seed canonical paper A (with volume & pages)
        import_records(db, pid, rev, "OpenAlex", [{
            "title": "Multimodal heritage question answering systems",
            "abstract": "Evaluating multimodal retrieval on museum archives.",
            "authors": ["Alice Smith", "Bob Jones"],
            "year": "2024",
            "venue": "Journal of Digital Heritage",
            "volume": "12",
            "pages": "100-115",
        }], raw=b"seed-a")

        # 1) Author+year match with slightly different author formatting -> high/very_high candidate
        # 2) Same title+author+year BUT conflicting volume -> guardrail prevents auto-merge & keeps conservative score (<0.70)
        # 3) Same title+pages BUT year gap > 1 without DOI -> guardrail prevents auto-merge & keeps conservative score (<0.70)
        import_records(db, pid, rev, "PubMed", [
            {
                "title": "Multimodal heritage question answering systems",
                "abstract": "Evaluating multimodal retrieval on museum archives.",
                "authors": ["Smith, Alice", "Jones, Bob"],
                "year": "2024",
                "venue": "Journal of Digital Heritage",
                "volume": "12",
                "pages": "100-115",
            },
            {
                "title": "Multimodal heritage question answering systems",
                "abstract": "Different issue volume.",
                "authors": ["Alice Smith", "Bob Jones"],
                "year": "2024",
                "venue": "Journal of Digital Heritage",
                "volume": "19",
                "pages": "200-210",
            },
            {
                "title": "Multimodal heritage question answering systems",
                "abstract": "Reprinted much later.",
                "authors": ["Alice Smith"],
                "year": "2021",
                "pages": "100-115",
            },
        ], raw=b"batch-b")

        papers = list_papers(db, pid, rev)
        assert len(papers) == 4  # Guardrails + author format diff kept separate candidates for review
        cands = list_candidates(db, pid)
        assert len(cands) >= 3
        for c in cands:
            assert "confidence_score" in c and "confidence_tier" in c
            assert "year_a" in c and "doi_a" in c and "authors_a" in c and "abstract_a" in c
        tiers = [c["confidence_tier"] for c in cands]
        assert "very_high" in tiers
        assert "low" in tiers

    tokens = word_diff_tokens("Multimodal heritage QA", "Multimodal museum QA")
    assert all(tag in {"equal", "insert", "delete", "replace"} for tag, _ in tokens)
    assert any(tag == "delete" and "heritage" in txt for tag, txt in tokens)
    assert any(tag == "insert" and "museum" in txt for tag, txt in tokens)


def test_confirm_very_high_candidates_handles_supersession_and_decision_skips(isolated_data_dir):
    with open_store(isolated_data_dir) as db:
        pid, rev = _setup_project(db)
        # Triangle A, B, C that all share author_year + title (high confidence) without auto-merge
        import_records(db, pid, rev, "S1", [{
            "title": "Visual grounding in heritage archives",
            "abstract": "A clean abstract for visual grounding.",
            "authors": ["Jane Doe"],
            "year": "2024",
        }], raw=b"p-a")
        import_records(db, pid, rev, "S2", [{
            "title": "Visual grounding in heritage archives",
            "abstract": "A clean abstract for visual grounding.",
            "authors": ["Doe, Jane"],
            "year": "2024",
        }], raw=b"p-b")
        import_records(db, pid, rev, "S3", [{
            "title": "Visual grounding in heritage archives",
            "abstract": "A clean abstract for visual grounding.",
            "authors": ["Doe J"],
            "year": "2024",
        }], raw=b"p-c")

        # Create a 4th pair D, E where paper_b (E) already has a screening decision -> must be skipped cleanly
        import_records(db, pid, rev, "S4", [{
            "title": "Decided duplicate study title",
            "abstract": "Shared abstract text.",
            "authors": ["Mark Lee"],
            "year": "2023",
        }], raw=b"p-d")
        import_records(db, pid, rev, "S5", [{
            "title": "Decided duplicate study title",
            "abstract": "Shared abstract text.",
            "authors": ["Lee, Mark"],
            "year": "2023",
        }], raw=b"p-e")
        de_cand = next(
            c for c in list_candidates(db, pid)
            if "Decided duplicate study title" in c["title_a"]
        )
        decide(db, pid, rev, de_cand["paper_b"], "V1", "INCLUDE", "Relevant", "Decided duplicate", "reviewer-1")

        cands_before = list_candidates(db, pid)
        assert any(c["confidence_tier"] == "very_high" for c in cands_before)

        outcome = confirm_very_high_candidates(db, pid, "lead-reviewer")
        assert len(outcome["confirmed"]) == 2  # Triangle collapsed across 2 merges without intra-batch ValueError
        assert len(outcome["skipped"]) == 1    # Decided paper_b skipped cleanly
        assert "quyết định" in outcome["skipped"][0]["reason"]


def test_boolean_ast_field_near_linter_and_seven_translators():
    ast = parse_boolean_query('(TI:"large language model" OR AB:llm) AND (vision NEAR/3 heritage) AND NOT editorial')
    assert isinstance(ast.left.left.left, FieldTermNode)
    assert ast.left.left.left.field == "TI"
    assert ast.left.left.left.value == "large language model"
    assert ast.left.left.left.quoted is True
    assert isinstance(ast.left.right, NearNode)
    assert ast.left.right.distance == 3

    with pytest.raises(BooleanSyntaxError, match="Thiếu toán hạng sau toán tử"):
        parse_boolean_query("(vision NEAR/3 )")

    assert to_s2(ast) == '("large language model" | llm) + vision + heritage + -editorial'
    assert to_openalex(ast) == '("large language model" OR llm) AND vision AND heritage AND NOT editorial'
    assert to_pubmed(ast) == '("large language model"[Title] OR llm[Abstract]) AND vision AND heritage AND NOT editorial'
    assert to_scopus(ast) == '(TITLE("large language model") OR ABS(llm)) AND vision W/3 heritage AND NOT editorial'
    assert to_wos(ast) == '(TI=("large language model") OR AB=(llm)) AND vision NEAR/3 heritage AND NOT editorial'
    assert to_europepmc(ast) == '(TITLE:"large language model" OR ABSTRACT:llm) AND vision AND heritage AND NOT editorial'
    assert to_clinicaltrials(ast) == '(AREA[BriefTitle]"large language model" OR AREA[BriefSummary]llm) AND vision AND heritage AND NOT editorial'

    assert lint_boolean_query("")[0]["code"] == "empty_query"
    unbal = lint_boolean_query("(vqa AND llm")
    assert unbal[0]["level"] == "error"
    mixed = lint_boolean_query("deep learning AND vqa OR museum")
    codes = {issue["code"] for issue in mixed}
    assert "unquoted_phrase" in codes
    assert "mixed_operators_without_parens" in codes
    deep = lint_boolean_query("(((((a AND b)))))")
    assert any(i["code"] == "deep_nesting" for i in deep)
    assert any(i["code"] == "unsupported_near" for i in lint_boolean_query("a NEAR/2 b", target="pubmed"))
    assert not any(i["code"] == "unsupported_near" for i in lint_boolean_query("a NEAR/2 b", target="wos"))


def test_parse_enw_and_nbib_with_multiline_continuations():
    enw_blob = (
        "%0 Journal Article\n"
        "%T Multilingual Retrieval in\n"
        "  Cultural Archives\n"
        "%A Smith, Alice\n"
        "%A Jones, Bob\n"
        "%D 2024\n"
        "%X First line of abstract\n"
        "  continued on second line.\n"
        "%R 10.1000/enw.1\n"
        "%J Digital Humanities Quarterly\n"
        "%V 18\n"
        "%P 10-25\n"
    ).encode("utf-8")
    enw = parse_import(enw_blob, "enw")
    assert len(enw) == 1
    assert enw[0]["title"] == "Multilingual Retrieval in Cultural Archives"
    assert enw[0]["authors"] == ["Smith, Alice", "Jones, Bob"]
    assert enw[0]["doi"] == "10.1000/enw.1"
    assert "continued on second line." in enw[0]["abstract"]

    nbib_blob = (
        "PMID- 98765432\n"
        "TI  - Clinical Evaluation of\n"
        "      Diagnostic Transformers.\n"
        "AB  - Background sentence.\n"
        "      Methods sentence.\n"
        "AU  - Nguyen A\n"
        "AU  - Tran B\n"
        "DP  - 2024 Mar\n"
        "JT  - Journal of Medical AI\n"
        "VI  - 5\n"
        "PG  - 44-52\n"
        "AID - 10.1000/nbib.1 [doi]\n"
    ).encode("utf-8")
    nbib = parse_import(nbib_blob, "nbib")
    assert len(nbib) == 1
    assert nbib[0]["pmid"] == "98765432"
    assert nbib[0]["title"] == "Clinical Evaluation of Diagnostic Transformers."
    assert nbib[0]["abstract"] == "Background sentence. Methods sentence."
    assert nbib[0]["authors"] == ["Nguyen A", "Tran B"]
    assert nbib[0]["doi"] == "10.1000/nbib.1"
    assert nbib[0]["year"] == "2024 Mar"


def test_pubmed_europepmc_and_clinicaltrials_adapters_paginate_and_retry(isolated_data_dir, monkeypatch):
    monkeypatch.setenv("SLR_OFFLINE_TEST", "1")
    monkeypatch.setenv("SLR_PUBMED_BASE_URL", "http://127.0.0.1:19101")
    monkeypatch.setenv("SLR_EUROPEPMC_BASE_URL", "http://127.0.0.1:19102")
    monkeypatch.setenv("SLR_CLINICALTRIALS_BASE_URL", "http://127.0.0.1:19103")

    with open_store(isolated_data_dir) as db:
        pid, rev = _setup_project(db)
        pm_batch = start_source_search(db, pid, rev, "PubMed", "multimodal AND llm")
        ep_batch = start_source_search(db, pid, rev, "EuropePMC", "multimodal AND llm")
        ct_batch = start_source_search(db, pid, rev, "ClinicalTrials.gov", "multimodal AND llm")

        pm_calls = {"esearch": 0}

        def fake_get(url, **kwargs):
            req = httpx.Request("GET", url)
            params = kwargs.get("params") or {}
            if "19101" in url:
                if url.endswith("esearch.fcgi"):
                    pm_calls["esearch"] += 1
                    if pm_calls["esearch"] == 1:
                        return httpx.Response(429, headers={"Retry-After": "1"}, request=req)
                    if str(params.get("retstart")) == "0":
                        return httpx.Response(200, json={"esearchresult": {"count": "2", "idlist": ["111"]}}, request=req)
                    return httpx.Response(200, json={"esearchresult": {"count": "2", "idlist": ["222"]}}, request=req)
                if url.endswith("efetch.fcgi"):
                    pmid = params["id"]
                    xml = f"""<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>{pmid}</PMID>
                        <Article><Journal><JournalIssue><Volume>1</Volume><PubDate><Year>2024</Year></PubDate></JournalIssue>
                        <Title>PubMed Journal</Title></Journal>
                        <ArticleTitle>PubMed Paper {pmid}</ArticleTitle>
                        <Pagination><MedlinePgn>10-20</MedlinePgn></Pagination>
                        <Abstract><AbstractText>Abstract for {pmid}</AbstractText></Abstract>
                        <AuthorList><Author><LastName>Doe</LastName><ForeName>Jane</ForeName></Author></AuthorList>
                        </Article></MedlineCitation>
                        <PubmedData><ArticleIdList><ArticleId IdType="doi">10.1000/pm.{pmid}</ArticleId></ArticleIdList></PubmedData>
                        </PubmedArticle></PubmedArticleSet>"""
                    return httpx.Response(200, text=xml, request=req)
            if "19102" in url:
                cursor = params.get("cursorMark")
                if cursor == "*":
                    return httpx.Response(200, json={
                        "hitCount": 2,
                        "nextCursorMark": "ep-2",
                        "resultList": {"result": [{
                            "title": "EuropePMC Paper 1", "abstractText": "EPMC Abs 1",
                            "doi": "10.1000/ep.1", "pubYear": "2024", "authorString": "Alice Smith",
                            "journalTitle": "EPMC J", "isOpenAccess": "Y",
                        }]},
                    }, request=req)
                return httpx.Response(200, json={
                    "hitCount": 2,
                    "nextCursorMark": "ep-2",
                    "resultList": {"result": [{
                        "title": "EuropePMC Paper 2", "abstractText": "EPMC Abs 2",
                        "doi": "10.1000/ep.2", "pubYear": "2024", "authorString": "Bob Lee",
                    }]},
                }, request=req)
            if "19103" in url:
                token = params.get("pageToken")
                if not token:
                    return httpx.Response(200, json={
                        "totalCount": 2,
                        "nextPageToken": "ct-2",
                        "studies": [{"protocolSection": {
                            "identificationModule": {"nctId": "NCT0001", "briefTitle": "Trial 1"},
                            "descriptionModule": {"briefSummary": "Trial summary 1"},
                            "statusModule": {"startDateStruct": {"date": "2024-02-01"}},
                            "contactsLocationsModule": {"overallOfficials": [{"name": "Dr. Kim"}]},
                        }}],
                    }, request=req)
                return httpx.Response(200, json={
                    "totalCount": 2,
                    "studies": [{"protocolSection": {
                        "identificationModule": {"nctId": "NCT0002", "officialTitle": "Trial 2"},
                        "descriptionModule": {"briefSummary": "Trial summary 2"},
                        "statusModule": {"studyFirstPostDateStruct": {"date": "2023-11-10"}},
                    }}],
                }, request=req)
            raise AssertionError(f"Unexpected URL: {url}")

        monkeypatch.setattr("slr_engine.workflows.search.source_adapters.httpx.get", fake_get)

        handlers = {
            "pubmed_page": process_pubmed_page,
            "europepmc_page": process_europepmc_page,
            "clinicaltrials_page": process_clinicaltrials_page,
        }
        # First pass hits 429 on PubMed, schedules retry, then completes all 6 pages across the 3 adapters
        for _ in range(7):
            db.connection.execute("UPDATE jobs SET available_at=NULL")
            assert run_next(db, handlers)

        for bid in (pm_batch, ep_batch, ct_batch):
            status, received = db.connection.execute(
                "SELECT status, received FROM search_batches WHERE id=?", (bid,)
            ).fetchone()
            assert (status, received) == ("complete", 2)

        assert len(list_papers(db, pid, rev)) == 6

        # Test resume_search and retry_workflow_job mapping for new adapter kinds
        b_id = start_source_search(db, pid, rev, "PubMed", "multimodal AND llm")
        with db.connection:
            db.connection.execute("UPDATE search_batches SET status='incomplete' WHERE id=?", (b_id,))
            db.connection.execute("UPDATE jobs SET status='failed' WHERE kind='pubmed_page'")
        job = next(j for j in list_project_jobs(db, pid) if j["kind"] == "pubmed_page" and j["payload"]["batch_id"] == b_id)
        retry_workflow_job(db, job)
        assert db.connection.execute("SELECT status FROM search_batches WHERE id=?", (b_id,)).fetchone()[0] == "pending"
        assert db.connection.execute("SELECT status FROM jobs WHERE id=?", (job["id"],)).fetchone()[0] == "pending"
        resume_search(db, b_id)


def test_source_adapters_preserve_issn_and_biblio_for_usage_policies(isolated_data_dir, monkeypatch):
    oa_records = openalex_records({
        "results": [{
            "id": "https://openalex.org/W999",
            "title": "OpenAlex ISSN Paper",
            "publication_year": 2024,
            "doi": "https://doi.org/10.1000/oa.issn",
            "biblio": {"volume": "42", "first_page": "10", "last_page": "20"},
            "primary_location": {
                "landing_page_url": "https://example.org/oa",
                "source": {"display_name": "Journal OA", "issn": ["1234-5678"], "issn_l": "1234-5678"},
            },
        }],
    })
    assert oa_records[0]["issn"] == ["1234-5678"]
    assert oa_records[0]["issn_l"] == "1234-5678"
    assert oa_records[0]["biblio"] == {"volume": "42", "first_page": "10", "last_page": "20"}
    assert oa_records[0]["volume"] == "42"
    assert oa_records[0]["pages"] == "10-20"

    pm_xml = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>777</PMID>
        <Article><Journal>
            <ISSN IssnType="Print">2345-6789</ISSN>
            <ISSN IssnType="Electronic">2345-679X</ISSN>
            <JournalIssue><Volume>7</Volume><PubDate><Year>2024</Year></PubDate></JournalIssue>
            <Title>PubMed ISSN Journal</Title>
        </Journal>
        <ArticleTitle>PubMed ISSN Paper</ArticleTitle>
        <Pagination><MedlinePgn>50-60</MedlinePgn></Pagination>
        <Abstract><AbstractText>PubMed ISSN abstract</AbstractText></Abstract>
        </Article>
        <MedlineJournalInfo><ISSNLinking>2345-6789</ISSNLinking></MedlineJournalInfo>
        </MedlineCitation>
        <PubmedData><ArticleIdList><ArticleId IdType="doi">10.1000/pm.issn</ArticleId></ArticleIdList></PubmedData>
        </PubmedArticle></PubmedArticleSet>"""
    pm_records = _pubmed_parse_xml(pm_xml)
    assert pm_records[0]["issn"] == "2345-6789"
    assert pm_records[0]["eissn"] == "2345-679X"
    assert pm_records[0]["volume"] == "7"
    assert pm_records[0]["pages"] == "50-60"

    monkeypatch.setenv("SLR_OFFLINE_TEST", "1")
    monkeypatch.setenv("SLR_EUROPEPMC_BASE_URL", "http://127.0.0.1:19109")
    monkeypatch.setattr(
        "slr_engine.workflows.search.source_adapters.httpx.get",
        lambda url, **kwargs: httpx.Response(200, json={
            "hitCount": 1,
            "resultList": {"result": [{
                "title": "EuropePMC ISSN Paper",
                "abstractText": "EPMC ISSN abstract",
                "doi": "10.1000/ep.issn",
                "pubYear": "2024",
                "journalIssn": "3456-7890; 3456-789X",
                "journalVolume": "11",
                "pageInfo": "70-80",
                "journalInfo": {"volume": "11", "journal": {"title": "EPMC J", "issn": "3456-7890", "essn": "3456-789X"}},
            }]},
        }, request=httpx.Request("GET", url)),
    )
    ep_records, _, _, _ = _europepmc_fetch(
        protocol={"content": {}}, query="llm", executed_query="llm", cursor="*", saved_raw=None,
    )
    assert ep_records[0]["issn"] == "3456-7890"
    assert ep_records[0]["eissn"] == "3456-789X"
    assert set(ep_records[0]["issns"]) == {"3456-7890", "3456-789X"}
    assert ep_records[0]["volume"] == "11"
    assert ep_records[0]["pages"] == "70-80"

    with open_store(isolated_data_dir) as db:
        pid, rev = _setup_project(db)
        import_records(db, pid, rev, "OpenAlex", oa_records, raw=b"oa-issn")
        import_records(db, pid, rev, "PubMed", pm_records, raw=b"pm-issn")
        import_records(db, pid, rev, "EuropePMC", ep_records, raw=b"ep-issn")

        set_issn_policy(db, pid, "1234-5678", ai_allowed=False, reviewer="lead")
        set_issn_policy(db, pid, "2345-679X", ai_allowed=False, reviewer="lead")
        set_issn_policy(db, pid, "3456-789X", ai_allowed=False, reviewer="lead")

        by_title = {p["title"]: p["id"] for p in list_papers(db, pid, rev)}
        assert is_ai_allowed_for_paper(db, pid, by_title["OpenAlex ISSN Paper"]) == (False, "1234-5678")
        assert is_ai_allowed_for_paper(db, pid, by_title["PubMed ISSN Paper"]) == (False, "2345-679X")
        assert is_ai_allowed_for_paper(db, pid, by_title["EuropePMC ISSN Paper"]) == (False, "3456-789X")
