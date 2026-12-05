"""Run retrieval and reranking measurements against the frozen library."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.core.jobs import enqueue_many
from slr_engine.core.ollama import model_identity, ollama_version
from slr_engine.workflows.extraction.documents import document_integrity
from slr_engine.workflows.reporting.quality import latest_by
from slr_engine.ai.reranking import PROMPT_HASH, rerank
from slr_engine.ai.retrieval import hybrid_search_details
from slr_engine.workflows.reporting.snapshot import get_snapshot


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
