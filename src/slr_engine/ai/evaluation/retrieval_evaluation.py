"""Run retrieval and reranking measurements against the frozen library."""

import hashlib
import json
import re
import unicodedata
from datetime import datetime, timezone
from urllib.parse import parse_qs, unquote, urlsplit
from uuid import uuid4

from slr_engine.core.jobs import enqueue_many
from slr_engine.core.ollama import model_identity, ollama_version
from slr_engine.workflows.extraction.documents import document_integrity
from slr_engine.workflows.reporting.quality import latest_by
from slr_engine.ai.reranking import PROMPT_HASH, rerank
from slr_engine.ai.retrieval import hybrid_search_details
from slr_engine.workflows.reporting.snapshot import get_snapshot

_DOI_RE = re.compile(r"(10\.\d{4,9}/[^\s?#\"'<>]+)")
_URL_SUFFIX_RE = re.compile(r"/(?:abstract|full|epdf|pdf|references|citedby)$", re.I)


def normalize_publisher_doi(value: str | None) -> str | None:
    """Extract canonical lowercase ``10.xxxx/...`` DOI from raw DOIs or publisher URLs."""
    if not value or not isinstance(value, str):
        return None
    raw = value.strip()
    if not raw:
        return None
    is_url = "://" in raw
    candidates: list[str] = []
    if is_url:
        parsed = urlsplit(raw)
        query_params = parse_qs(parsed.query)
        for key in ("doi", "DOI"):
            for item in query_params.get(key, []):
                if item:
                    candidates.append(unquote(item))
        if parsed.path:
            candidates.append(unquote(parsed.path))
    else:
        stripped = re.sub(r"^(?:doi:\s*)", "", raw, flags=re.I)
        candidates.append(unquote(stripped))

    for target in candidates:
        match = _DOI_RE.search(target)
        if not match:
            continue
        doi = match.group(1)
        if is_url:
            doi = _URL_SUFFIX_RE.sub("", doi)
            if doi.lower().endswith(".pdf"):
                doi = doi[:-4]
        doi = doi.rstrip(".,;:)]}>\"'")
        if re.fullmatch(r"10\.\d{4,9}/\S+", doi):
            return doi.lower()
    return None


def _normalize_pmid(value: str | int | None) -> str | None:
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text:
        return None
    if text.isdigit():
        return text
    match = re.search(r"(?:pubmed\.ncbi\.nlm\.nih\.gov/|pmid\s*[:#]?\s*)(\d{4,12})", text, flags=re.I)
    return match.group(1) if match else None


def _normalize_title(value: str | None) -> str:
    if not value:
        return ""
    return " ".join(re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFKC", str(value)).casefold()).split())


def _extract_record_identifiers(record: dict) -> tuple[str | None, str | None, str]:
    meta = record.get("metadata")
    if isinstance(meta, str):
        try:
            meta = json.loads(meta)
        except ValueError:
            meta = {}
    if not isinstance(meta, dict):
        meta = {}
    pmid = _normalize_pmid(record.get("pmid") or meta.get("pmid"))
    doi = (
        normalize_publisher_doi(record.get("doi"))
        or normalize_publisher_doi(record.get("url"))
        or normalize_publisher_doi(meta.get("doi"))
        or normalize_publisher_doi(meta.get("url"))
    )
    title_norm = _normalize_title(record.get("title") or meta.get("title"))
    return pmid, doi, title_norm


def match_paper_record(candidate: dict, targets: list[dict]) -> tuple[dict | None, str | None]:
    """Match a candidate record against targets in strict ``pmid -> doi -> normalized_title`` order."""
    cand_pmid, cand_doi, cand_title = _extract_record_identifiers(candidate)
    indexed = [(target, *_extract_record_identifiers(target)) for target in targets]
    if cand_pmid:
        for target, target_pmid, _, _ in indexed:
            if target_pmid and target_pmid == cand_pmid:
                return target, "pmid"
    if cand_doi:
        for target, _, target_doi, _ in indexed:
            if target_doi and target_doi == cand_doi:
                return target, "doi"
    if cand_title:
        for target, _, _, target_title in indexed:
            if target_title and target_title == cand_title:
                return target, "normalized_title"
    return None, None


def tiered_match_records(candidates: list[dict], targets: list[dict]) -> list[dict]:
    """Return tiered match summaries for each candidate against targets."""
    results = []
    for candidate in candidates:
        matched, tier = match_paper_record(candidate, targets)
        results.append({"candidate": candidate, "match": matched, "tier": tier})
    return results


def queue_retrieval_evaluation(db, snapshot_id: str, eval_set_id: str, model: str) -> int:
    snapshot = get_snapshot(db, snapshot_id)["content"]
    reference = next((item for item in snapshot.get("ai_evaluation_sets", [])
                      if item["id"] == eval_set_id), None)
    if not reference:
        raise ValueError("Bộ tham chiếu không thuộc snapshot này.")
    if hashlib.sha256(reference["manifest"].encode("utf-8")).hexdigest() != reference["sha256"]:
        raise ValueError("Hash bộ tham chiếu không khớp.")
    manifest = json.loads(reference["manifest"])
    queries = manifest.get("retrieval_queries", [])
    if not queries:
        raise ValueError("Bộ tham chiếu chưa có câu hỏi truy xuất.")
    config = snapshot["protocol"]["content"].get("ai_evaluation") or {}
    k = int(config.get("k", 5))
    digest, runtime = model_identity(model), ollama_version()
    if not digest:
        raise ValueError("Không xác định được mô hình.")
    batch_id = str(uuid4())
    payloads = [{"project_id": snapshot["protocol"]["project_id"],
                 "revision": snapshot["protocol"]["id"], "snapshot_id": snapshot_id,
                 "eval_set_id": eval_set_id, "question": query["question"], "k": k,
                 "model": model, "digest": digest, "runtime": runtime,
                 "prompt_hash": PROMPT_HASH, "run_id": str(uuid4()), "batch_id": batch_id}
                for query in queries]
    with db.connection:
        db.connection.execute(
            "INSERT INTO ai_retrieval_batches VALUES (?,?,?,?,?,?,?,?)",
            (batch_id, snapshot_id, eval_set_id, model, digest, runtime, k,
             datetime.now(timezone.utc).isoformat()),
        )
        enqueue_many(db, "retrieval_benchmark", payloads)
    return len(payloads)


def process_retrieval_evaluation(db, payload: dict) -> dict:
    previous = db.connection.execute(
        "SELECT result FROM ai_retrieval_runs WHERE id=?", (payload["run_id"],)
    ).fetchone()
    if previous:
        return json.loads(previous[0])
    if (model_identity(payload["model"]) != payload["digest"]
            or ollama_version() != payload["runtime"] or payload["prompt_hash"] != PROMPT_HASH):
        raise ValueError("Mô hình, runtime hoặc prompt đã thay đổi. Hãy tạo lượt đánh giá mới.")
    snapshot = get_snapshot(db, payload["snapshot_id"])["content"]
    if (snapshot["protocol"]["project_id"], snapshot["protocol"]["id"]) != (
        payload["project_id"], payload["revision"]
    ):
        raise ValueError("Snapshot không thuộc protocol.")
    reference = next((item for item in snapshot.get("ai_evaluation_sets", [])
                      if item["id"] == payload["eval_set_id"]), None)
    if not reference or hashlib.sha256(reference["manifest"].encode("utf-8")).hexdigest() != reference["sha256"]:
        raise ValueError("Bộ tham chiếu không tồn tại hoặc hash không khớp.")
    manifest = json.loads(reference["manifest"])
    if payload["question"] not in {query["question"] for query in manifest.get("retrieval_queries", [])}:
        raise ValueError("Câu hỏi không thuộc bộ tham chiếu.")
    documents = latest_by(snapshot.get("documents", []), "paper_id")
    valid_docs = {}
    unavailable_documents = []
    for doc in documents.values():
        if doc.get("status") == "parsed" and doc.get("integrity") == "verified":
            if document_integrity(doc["path"], doc["sha256"]) != "verified":
                raise ValueError("PDF trong snapshot đã thay đổi hoặc không còn trên máy.")
            valid_docs[doc["id"]] = doc
        else:
            unavailable_documents.append(doc["id"])
    allowed = {passage["id"] for passage in snapshot.get("ai_passages", [])
               if passage["document_id"] in valid_docs}
    indexed_documents = {passage["document_id"] for passage in snapshot.get("ai_passages", [])
                         if passage["document_id"] in valid_docs}
    missing_documents = sorted(set(valid_docs) - indexed_documents)
    query = next(item for item in manifest["retrieval_queries"] if item["question"] == payload["question"])
    if not set(query["passage_ids"]).issubset(allowed):
        raise ValueError("Đoạn tham chiếu không thuộc thư viện hiện hành trong snapshot. Cần khóa lại tập tham chiếu.")
    retrieval = hybrid_search_details(
        db, payload["project_id"], payload["revision"], payload["question"],
        max(payload["k"] * 3, payload["k"]), allowed_ids=allowed,
        index_rows=snapshot.get("ai_document_indexes", []),
    )
    if missing_documents:
        retrieval["warnings"].append(f"{len(missing_documents)} PDF đọc được chưa lập chỉ mục.")
    if unavailable_documents:
        retrieval["warnings"].append(f"{len(unavailable_documents)} PDF chưa có văn bản hoặc chưa thể đọc.")
    ranking = rerank(db, payload["project_id"], payload["question"],
                     retrieval["passage_ids"], payload["model"], include_details=True)
    result = {"trace_id": payload["run_id"], "batch_id": payload["batch_id"],
              "retrieval": retrieval, "reranking": ranking,
              "retrieval_order": retrieval["passage_ids"], "reranked_order": ranking["passage_ids"],
              "indexed_passage_count": len(allowed), "missing_document_ids": missing_documents,
              "unavailable_document_ids": unavailable_documents, "k": payload["k"]}
    with db.connection:
        db.connection.execute(
            """INSERT INTO ai_retrieval_runs
               (id,snapshot_id,evaluation_set_id,question,model,model_digest,runtime,result,created_at,batch_id)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (payload["run_id"], payload["snapshot_id"], payload["eval_set_id"], payload["question"],
             payload["model"], payload["digest"], payload["runtime"],
             json.dumps(result, ensure_ascii=False), datetime.now(timezone.utc).isoformat(), payload["batch_id"]),
        )
    return result
