"""Reviewable records of the specialist workflow jobs."""

import json

ROLES = {
    "openalex_page": "discovery",
    "semantic_scholar_page": "discovery",
    "snowball_page": "discovery",
    "v1_paper": "screening",
    "v2_page": "screening",
    "evidence_page": "extraction",
    "critic_evidence": "critic",
    "synthesis_batch": "synthesis",
    "synthesis_merge": "synthesis",
    "rag_answer": "synthesis",
    "graph_pair": "extraction",
    "index_document": "extraction",
    "retrieval_benchmark": "discovery",
}

RUN_TABLES = {
    "v1_paper": "screening_runs",
    "v2_page": "v2_runs",
    "evidence_page": "evidence_extraction_runs",
    "synthesis_batch": "synthesis_runs",
    "synthesis_merge": "synthesis_runs",
}


def agent_result(db, job_key: str) -> dict:
    row = db.connection.execute(
        "SELECT id,kind,payload,status,result,error,updated_at FROM jobs WHERE id=? OR key=?",
        (job_key, job_key),
    ).fetchone()
    if not row:
        raise ValueError("Không tìm thấy tác vụ.")
    job_id, kind, raw, status, output, error, updated = row
    payload = json.loads(raw)
    detail = {"id": job_id, "role": ROLES.get(kind, kind), "kind": kind, "status": status,
              "input_ref": payload, "output": json.loads(output) if output else None,
              "error": error, "updated_at": updated, "project_id": payload.get("project_id"),
              "protocol_id": payload.get("revision"), "model": payload.get("model"),
              "model_digest": payload.get("digest"), "prompt_hash": payload.get("prompt_hash"),
              "runtime": payload.get("ollama_version") or payload.get("runtime")}
    refs = {name: payload[name] for name in ("paper_id", "document_id", "evidence_id",
                                             "snapshot_id", "batch_id", "run_id")
            if name in payload}
    if isinstance(detail["output"], dict):
        refs.update({name: detail["output"][name] for name in ("run_id", "finding_id", "edge_id", "trace_id")
                     if name in detail["output"] and detail["output"][name]})
    detail["source_refs"] = refs
    table = RUN_TABLES.get(kind)
    if table and payload.get("run_id"):
        cursor = db.connection.execute(f"SELECT * FROM {table} WHERE id=?", (payload["run_id"],))
        values = cursor.fetchone()
        if values:
            data = dict(zip((column[0] for column in cursor.description), values))
            for name in ("project_id", "protocol_id", "model", "model_digest", "prompt_hash"):
                detail[name] = data.get(name)
            detail["runtime"] = data.get("ollama_version")
    if kind in ("openalex_page", "semantic_scholar_page") and payload.get("batch_id"):
        batch = db.connection.execute(
            "SELECT project_id,protocol_id,source FROM search_batches WHERE id=?", (payload["batch_id"],)
        ).fetchone()
        if batch:
            detail["project_id"], detail["protocol_id"], detail["source"] = batch
            detail["adapter_version"] = "semantic-scholar-graph-v1-bulk" if kind == "semantic_scholar_page" else "openalex-works-v1"
    if kind == "snowball_page" and payload.get("batch_id"):
        batch = db.connection.execute(
            """SELECT s.project_id,s.protocol_id FROM citation_batches b
               JOIN snowball_runs r ON r.id=b.snowball_run_id
               JOIN snowball_seeds s ON s.id=r.seed_id WHERE b.id=?""", (payload["batch_id"],)
        ).fetchone()
        if batch:
            detail["project_id"], detail["protocol_id"] = batch
    return detail
