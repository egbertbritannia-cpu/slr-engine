"""Additional research sources feeding the existing discovery ledger."""

import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid4, uuid5

import httpx

from slr_engine.core.endpoints import (
    clinicaltrials_base,
    europepmc_base,
    pubmed_base,
    semantic_scholar_base,
)
from slr_engine.core.jobs import RetryLater, enqueue
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.search.boolean_ast import (
    parse_boolean_query,
    to_clinicaltrials,
    to_europepmc,
    to_pubmed,
    to_s2,
)
from slr_engine.workflows.search.discovery import (
    import_records,
    normalize_year,
    saved_source_bytes,
    start_openalex_search,
)

FIELDS = "paperId,externalIds,title,abstract,year,citationCount,isOpenAccess,openAccessPdf,venue,authors"

_SOURCE_ADAPTERS = {
    "Semantic Scholar": ("semantic_scholar_page", "*", to_s2, "semantic"),
    "PubMed": ("pubmed_page", "0", to_pubmed, "pubmed"),
    "EuropePMC": ("europepmc_page", "*", to_europepmc, "europepmc"),
    "ClinicalTrials.gov": ("clinicaltrials_page", "*", to_clinicaltrials, "clinicaltrials"),
}


def start_source_search(db, project_id: str, revision: str, source: str, query: str,
                        *, reviewer: str = "", reason: str = "", scope: str = "official") -> str:
    if source == "OpenAlex":
        return start_openalex_search(db, project_id, revision, query, reviewer=reviewer, reason=reason, scope=scope)
    if source not in _SOURCE_ADAPTERS or scope not in ("official", "exploratory"):
        raise ValueError("Nguồn hoặc phạm vi tìm kiếm không hợp lệ.")
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id or not query.strip():
        raise ValueError("Cần protocol và truy vấn hợp lệ.")
    approved = (protocol["content"].get("source_queries") or {}).get(source) or protocol["content"].get("search_string", "")
    if query.strip() != approved.strip() and (not reviewer.strip() or not reason.strip()):
        raise ValueError("Truy vấn bổ sung cần người duyệt và lý do.")
    job_kind, initial_cursor, translator, _ = _SOURCE_ADAPTERS[source]
    executed_query = translator(parse_boolean_query(query))
    batch_id, authorization_id = str(uuid4()), str(uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with db.connection:
        db.connection.execute(
            "INSERT INTO search_authorizations VALUES (?,?,?,?,?,?,?,?)",
            (authorization_id, project_id, revision, query.strip(), "main",
             reviewer.strip() or protocol["approved_by"] or "", reason.strip() or "Theo protocol đã duyệt", now),
        )
        db.connection.execute(
            """INSERT INTO search_batches
               (id,project_id,protocol_id,query,cursor,status,created_at,updated_at,authorization_id,scope,source,executed_query)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (batch_id, project_id, revision, query.strip(), initial_cursor, "pending", now, now,
             authorization_id, scope, source, executed_query),
        )
    enqueue(db, job_kind, {"batch_id": batch_id, "cursor": initial_cursor})
    return batch_id


def _run_source_page(db, payload: dict, *, source: str, job_kind: str, ns_prefix: str, fetch_and_parse) -> dict:
    batch_id, cursor = payload["batch_id"], payload["cursor"]
    batch = db.connection.execute(
        "SELECT project_id,protocol_id,query,status,cursor,scope,executed_query FROM search_batches WHERE id=? AND source=?",
        (batch_id, source),
    ).fetchone()
    if not batch:
        raise ValueError(f"Không tìm thấy lượt {source}.")
    saved_page = db.connection.execute(
        "SELECT run_id,received,next_cursor FROM search_pages WHERE batch_id=? AND cursor=?",
        (batch_id, cursor),
    ).fetchone()
    if saved_page:
        return {"run_id": saved_page[0], "received": saved_page[1], "next_cursor": saved_page[2]}
    project_id, revision, query, status, expected_cursor, scope, executed_query = batch
    if status in ("paused", "complete") or cursor != expected_cursor:
        return {"status": status if status in ("paused", "complete") else "superseded"}
    try:
        run_id = str(uuid5(NAMESPACE_URL, f"slr-engine:{ns_prefix}-source:{batch_id}:{cursor}"))
        page_id = str(uuid5(NAMESPACE_URL, f"slr-engine:{ns_prefix}-page:{batch_id}:{cursor}"))
        raw = saved_source_bytes(db, run_id)
        protocol = require_frozen(db, revision)
        records, raw, next_cursor, total_reported = fetch_and_parse(
            protocol=protocol, query=query, executed_query=executed_query, cursor=cursor, saved_raw=raw,
        )
        imported = import_records(
            db, project_id, revision, source, records, raw=raw, query=query, run_id=run_id, scope=scope,
        )
        now = datetime.now(timezone.utc).isoformat()
        with db.connection:
            inserted = db.connection.execute(
                "INSERT OR IGNORE INTO search_pages VALUES (?,?,?,?,?,?)",
                (page_id, batch_id, cursor, next_cursor, run_id, len(records)),
            ).rowcount
            db.connection.execute(
                """UPDATE search_batches SET cursor=?,total_reported=?,received=received+?,
                   status=CASE WHEN status='paused' AND ? IS NOT NULL THEN 'paused' ELSE ? END,
                   error=NULL,updated_at=? WHERE id=?""",
                (next_cursor, total_reported, len(records) if inserted else 0, next_cursor,
                 "pending" if next_cursor else "complete", now, batch_id),
            )
        current_status = db.connection.execute("SELECT status FROM search_batches WHERE id=?", (batch_id,)).fetchone()[0]
        if next_cursor and current_status == "pending":
            enqueue(db, job_kind, {"batch_id": batch_id, "cursor": next_cursor})
        return {"run_id": imported["run_id"], "received": len(records), "next_cursor": next_cursor}
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code
        if code == 429 or code >= 500:
            retry_after = exc.response.headers.get("Retry-After", "")
            delay = min(300, max(1, int(retry_after))) if retry_after.isdigit() else 30
            with db.connection:
                db.connection.execute(
                    "UPDATE search_batches SET error=?,updated_at=? WHERE id=?",
                    (f"{source} HTTP {code}; thử lại sau {delay} giây.",
                     datetime.now(timezone.utc).isoformat(), batch_id),
                )
            raise RetryLater(f"{source} HTTP {code}", delay) from exc
        with db.connection:
            db.connection.execute(
                "UPDATE search_batches SET status='incomplete',error=?,updated_at=? WHERE id=?",
                (f"{source} HTTP {code}", datetime.now(timezone.utc).isoformat(), batch_id),
            )
        raise
    except Exception as exc:
        with db.connection:
            db.connection.execute(
                "UPDATE search_batches SET status=CASE WHEN status='paused' THEN 'paused' ELSE 'incomplete' END,error=?,updated_at=? WHERE id=?",
                (str(exc), datetime.now(timezone.utc).isoformat(), batch_id),
            )
        raise


def _s2_fetch(*, protocol: dict, query: str, executed_query: str | None, cursor: str, saved_raw: bytes | None):
    if saved_raw is None:
        params = {"query": executed_query or to_s2(parse_boolean_query(query)), "fields": FIELDS}
        if cursor != "*":
            params["token"] = cursor
        if protocol["content"].get("min_year"):
            params["year"] = str(protocol["content"]["min_year"]) + "-"
        key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
        response = httpx.get(
            semantic_scholar_base() + "/graph/v1/paper/search/bulk",
            params=params,
            headers={"x-api-key": key} if key else {},
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
        raw = json.dumps(result, ensure_ascii=False).encode("utf-8")
    else:
        raw = saved_raw
        result = json.loads(raw.decode("utf-8"))
    items = result.get("data")
    if not isinstance(items, list):
        raise ValueError("Semantic Scholar thiếu danh sách dữ liệu.")
    records = []
    for item in items:
        if not isinstance(item, dict):
            records.append({})
            continue
        location = item.get("openAccessPdf") or {}
        url = location.get("url") if isinstance(location, dict) else None
        identifiers = item.get("externalIds") or {}
        records.append({
            "title": item.get("title"),
            "abstract": item.get("abstract"),
            "doi": identifiers.get("DOI") if isinstance(identifiers, dict) else None,
            "year": item.get("year"),
            "authors": [a.get("name", "") for a in item.get("authors") or [] if isinstance(a, dict)],
            "semantic_scholar_id": item.get("paperId"),
            "venue": item.get("venue"),
            "cited_by_count": item.get("citationCount"),
            "open_access": {"is_oa": bool(item.get("isOpenAccess") or url)},
            "best_oa_location": {"pdf_url": url},
        })
    next_cursor = str(result["token"]) if result.get("token") and items else None
    if next_cursor == cursor:
        raise ValueError("Semantic Scholar trả cursor lặp lại.")
    return records, raw, next_cursor, result.get("total")


def process_semantic_scholar_page(db, payload: dict) -> dict:
    return _run_source_page(
        db, payload,
        source="Semantic Scholar",
        job_kind="semantic_scholar_page",
        ns_prefix="semantic",
        fetch_and_parse=_s2_fetch,
    )


def _pubmed_parse_xml(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    records: list[dict] = []
    for article in root.findall(".//PubmedArticle"):
        pmid = (article.findtext("./MedlineCitation/PMID") or "").strip()
        title_el = article.find("./MedlineCitation/Article/ArticleTitle")
        title = "".join(title_el.itertext()).strip() if title_el is not None else ""
        abs_parts = []
        for ab_el in article.findall("./MedlineCitation/Article/Abstract/AbstractText"):
            txt = "".join(ab_el.itertext()).strip()
            if not txt:
                continue
            label = (ab_el.get("Label") or "").strip()
            abs_parts.append(f"{label}: {txt}" if label else txt)
        abstract = " ".join(abs_parts)
        year_raw = (
            article.findtext("./MedlineCitation/Article/Journal/JournalIssue/PubDate/Year")
            or article.findtext("./MedlineCitation/Article/Journal/JournalIssue/PubDate/MedlineDate")
            or ""
        )
        year = normalize_year(year_raw)
        authors: list[str] = []
        for author_el in article.findall("./MedlineCitation/Article/AuthorList/Author"):
            collective = (author_el.findtext("CollectiveName") or "").strip()
            if collective:
                authors.append(collective)
                continue
            last = (author_el.findtext("LastName") or "").strip()
            fore = (author_el.findtext("ForeName") or author_el.findtext("Initials") or "").strip()
            full = f"{last}, {fore}" if (last and fore) else (last or fore)
            if full:
                authors.append(full)
        doi = (
            article.findtext("./PubmedData/ArticleIdList/ArticleId[@IdType='doi']")
            or article.findtext("./MedlineCitation/Article/ELocationID[@EIdType='doi']")
            or ""
        ).strip() or None
        venue = (
            article.findtext("./MedlineCitation/Article/Journal/Title")
            or article.findtext("./MedlineCitation/Article/Journal/ISOAbbreviation")
            or ""
        ).strip() or None
        volume = (article.findtext("./MedlineCitation/Article/Journal/JournalIssue/Volume") or "").strip() or None
        pages = (article.findtext("./MedlineCitation/Article/Pagination/MedlinePgn") or "").strip() or None
        if not pages:
            sp = (article.findtext("./MedlineCitation/Article/Pagination/StartPage") or "").strip()
            ep = (article.findtext("./MedlineCitation/Article/Pagination/EndPage") or "").strip()
            pages = f"{sp}-{ep}" if sp and ep else (sp or ep or None)
        issn: str | None = None
        eissn: str | None = None
        issns: list[str] = []
        for issn_el in article.findall("./MedlineCitation/Article/Journal/ISSN"):
            val = (issn_el.text or "").strip()
            if not val:
                continue
            if val not in issns:
                issns.append(val)
            kind = (issn_el.get("IssnType") or "").strip().lower()
            if kind == "electronic":
                eissn = eissn or val
            elif kind == "print" or issn is None:
                issn = issn or val
        linking_issn = (article.findtext("./MedlineCitation/MedlineJournalInfo/ISSNLinking") or "").strip()
        if linking_issn:
            if linking_issn not in issns:
                issns.append(linking_issn)
            if issn is None:
                issn = linking_issn
        if issn is None and issns:
            issn = issns[0]
        records.append({
            "title": title,
            "abstract": abstract,
            "doi": doi,
            "year": year,
            "authors": authors,
            "pmid": pmid or None,
            "venue": venue,
            "volume": volume,
            "pages": pages,
            "issn": issn,
            "eissn": eissn,
            "issns": issns,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None,
        })
    return records


def _pubmed_fetch(*, protocol: dict, query: str, executed_query: str | None, cursor: str, saved_raw: bytes | None):
    retstart = int(cursor) if cursor.isdigit() else 0
    retmax = 100
    if saved_raw is None:
        base = pubmed_base()
        api_key = os.environ.get("NCBI_API_KEY", "").strip()
        esearch_params: dict[str, object] = {
            "db": "pubmed",
            "term": executed_query or to_pubmed(parse_boolean_query(query)),
            "retmode": "json",
            "retstart": retstart,
            "retmax": retmax,
        }
        if protocol["content"].get("min_year"):
            esearch_params["mindate"] = f"{protocol['content']['min_year']}/01/01"
            esearch_params["maxdate"] = "3000"
            esearch_params["datetype"] = "pdat"
        if api_key:
            esearch_params["api_key"] = api_key
        esearch_resp = httpx.get(f"{base}/entrez/eutils/esearch.fcgi", params=esearch_params, timeout=30)
        esearch_resp.raise_for_status()
        esearch_json = esearch_resp.json().get("esearchresult")
        if not isinstance(esearch_json, dict):
            raise ValueError("PubMed thiếu dữ liệu esearchresult.")
        idlist = esearch_json.get("idlist") or []
        if not isinstance(idlist, list):
            raise ValueError("PubMed thiếu danh sách PMID.")
        count_raw = esearch_json.get("count")
        total_reported = int(count_raw) if str(count_raw).isdigit() else None
        if idlist:
            efetch_params: dict[str, object] = {
                "db": "pubmed",
                "id": ",".join(str(pid) for pid in idlist),
                "retmode": "xml",
            }
            if api_key:
                efetch_params["api_key"] = api_key
            efetch_resp = httpx.get(f"{base}/entrez/eutils/efetch.fcgi", params=efetch_params, timeout=30)
            efetch_resp.raise_for_status()
            xml_text = efetch_resp.text
        else:
            xml_text = "<PubmedArticleSet></PubmedArticleSet>"
        bundle = {"count": total_reported, "idlist": idlist, "xml": xml_text}
        raw = json.dumps(bundle, ensure_ascii=False).encode("utf-8")
    else:
        raw = saved_raw
        bundle = json.loads(raw.decode("utf-8"))
        idlist = bundle.get("idlist") or []
        total_reported = bundle.get("count")
        xml_text = bundle.get("xml") or "<PubmedArticleSet></PubmedArticleSet>"
    records = _pubmed_parse_xml(xml_text) if idlist else []
    if idlist and total_reported is not None and (retstart + len(idlist)) < total_reported:
        next_cursor = str(retstart + len(idlist))
    else:
        next_cursor = None
    return records, raw, next_cursor, total_reported


def process_pubmed_page(db, payload: dict) -> dict:
    return _run_source_page(
        db, payload,
        source="PubMed",
        job_kind="pubmed_page",
        ns_prefix="pubmed",
        fetch_and_parse=_pubmed_fetch,
    )


def _europepmc_fetch(*, protocol: dict, query: str, executed_query: str | None, cursor: str, saved_raw: bytes | None):
    if saved_raw is None:
        q_str = executed_query or to_europepmc(parse_boolean_query(query))
        min_year = protocol["content"].get("min_year")
        if min_year:
            q_str = f"({q_str}) AND PUB_YEAR:[{min_year} TO 3000]"
        params = {
            "query": q_str,
            "format": "json",
            "resultType": "core",
            "pageSize": 100,
            "cursorMark": cursor,
        }
        response = httpx.get(europepmc_base() + "/europepmc/webservices/rest/search", params=params, timeout=30)
        response.raise_for_status()
        result = response.json()
        raw = json.dumps(result, ensure_ascii=False).encode("utf-8")
    else:
        raw = saved_raw
        result = json.loads(raw.decode("utf-8"))
    items = (result.get("resultList") or {}).get("result")
    if not isinstance(items, list):
        raise ValueError("EuropePMC thiếu danh sách dữ liệu.")
    records = []
    for item in items:
        if not isinstance(item, dict):
            records.append({})
            continue
        author_entries = (item.get("authorList") or {}).get("author") or []
        authors = [
            (a.get("fullName") or f"{a.get('lastName', '')} {a.get('firstName', '')}".strip())
            for a in author_entries
            if isinstance(a, dict) and (a.get("fullName") or a.get("lastName"))
        ]
        if not authors and item.get("authorString"):
            authors = [part.strip() for part in str(item["authorString"]).split(",") if part.strip()]
        journal_info = item.get("journalInfo") or {}
        journal_obj = journal_info.get("journal") if isinstance(journal_info, dict) else {}
        venue = (
            (journal_obj.get("title") if isinstance(journal_obj, dict) else None)
            or item.get("journalTitle")
        )
        volume = (
            (journal_info.get("volume") if isinstance(journal_info, dict) else None)
            or item.get("journalVolume")
        )
        journal_issn = journal_obj.get("issn") if isinstance(journal_obj, dict) else None
        journal_essn = journal_obj.get("essn") if isinstance(journal_obj, dict) else None
        raw_journal_issn = item.get("journalIssn")
        issns: list[str] = []
        for candidate_issn in (journal_issn, journal_essn, item.get("issn"), item.get("essn"), raw_journal_issn):
            if isinstance(candidate_issn, str) and candidate_issn.strip():
                for part in candidate_issn.replace(";", ",").split(","):
                    cleaned = part.strip()
                    if cleaned and cleaned not in issns:
                        issns.append(cleaned)
        issn = (journal_issn or item.get("issn") or (issns[0] if issns else None))
        eissn = journal_essn or item.get("essn")
        records.append({
            "title": item.get("title"),
            "abstract": item.get("abstractText"),
            "doi": item.get("doi"),
            "year": item.get("pubYear"),
            "authors": authors,
            "pmid": item.get("pmid"),
            "pmcid": item.get("pmcid"),
            "venue": venue,
            "volume": volume,
            "pages": item.get("pageInfo"),
            "issn": issn,
            "eissn": eissn,
            "issns": issns,
            "open_access": {"is_oa": item.get("isOpenAccess") == "Y"},
        })
    raw_next = result.get("nextCursorMark")
    next_cursor = str(raw_next) if raw_next and items and str(raw_next) != cursor else None
    return records, raw, next_cursor, result.get("hitCount")


def process_europepmc_page(db, payload: dict) -> dict:
    return _run_source_page(
        db, payload,
        source="EuropePMC",
        job_kind="europepmc_page",
        ns_prefix="europepmc",
        fetch_and_parse=_europepmc_fetch,
    )


def _clinicaltrials_fetch(*, protocol: dict, query: str, executed_query: str | None, cursor: str, saved_raw: bytes | None):
    if saved_raw is None:
        params: dict[str, object] = {
            "query.term": executed_query or to_clinicaltrials(parse_boolean_query(query)),
            "pageSize": 100,
            "countTotal": "true",
        }
        if cursor != "*":
            params["pageToken"] = cursor
        response = httpx.get(clinicaltrials_base() + "/api/v2/studies", params=params, timeout=30)
        response.raise_for_status()
        result = response.json()
        raw = json.dumps(result, ensure_ascii=False).encode("utf-8")
    else:
        raw = saved_raw
        result = json.loads(raw.decode("utf-8"))
    items = result.get("studies")
    if not isinstance(items, list):
        raise ValueError("ClinicalTrials.gov thiếu danh sách dữ liệu.")
    records = []
    for study in items:
        if not isinstance(study, dict):
            records.append({})
            continue
        proto = study.get("protocolSection") or {}
        ident = proto.get("identificationModule") or {}
        desc = proto.get("descriptionModule") or {}
        status_mod = proto.get("statusModule") or {}
        contacts = proto.get("contactsLocationsModule") or {}
        nct_id = ident.get("nctId")
        title = ident.get("officialTitle") or ident.get("briefTitle")
        abstract = desc.get("briefSummary") or desc.get("detailedDescription") or ""
        date_str = (
            (status_mod.get("startDateStruct") or {}).get("date")
            or (status_mod.get("studyFirstPostDateStruct") or {}).get("date")
            or ""
        )
        year = normalize_year(str(date_str))
        authors = [
            o.get("name", "") for o in (contacts.get("overallOfficials") or [])
            if isinstance(o, dict) and o.get("name")
        ]
        if not authors:
            org_name = (ident.get("organization") or {}).get("fullName")
            if org_name:
                authors = [org_name]
        records.append({
            "title": title,
            "abstract": abstract,
            "doi": None,
            "year": year,
            "authors": authors,
            "nct_id": nct_id,
            "venue": "ClinicalTrials.gov",
            "url": f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else None,
        })
    raw_next = result.get("nextPageToken")
    next_cursor = str(raw_next) if raw_next and items else None
    if next_cursor == cursor:
        raise ValueError("ClinicalTrials.gov trả cursor lặp lại.")
    return records, raw, next_cursor, result.get("totalCount")


def process_clinicaltrials_page(db, payload: dict) -> dict:
    return _run_source_page(
        db, payload,
        source="ClinicalTrials.gov",
        job_kind="clinicaltrials_page",
        ns_prefix="clinicaltrials",
        fetch_and_parse=_clinicaltrials_fetch,
    )
