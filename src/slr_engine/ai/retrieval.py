"""Page-level passage indexing and combined lexical and semantic retrieval."""

import hashlib
import json
import math
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from uuid import uuid4, uuid5, NAMESPACE_URL

import httpx

from slr_engine.core.endpoints import ollama_base
from slr_engine.core.jobs import enqueue
from slr_engine.core.ollama import model_identity, ollama_version
from slr_engine.workflows.protocol import require_frozen


def _embeddings(model: str, texts: list[str]) -> list[list[float]]:
    response = httpx.post(
        ollama_base() + "/api/embed", json={"model": model, "input": texts}, timeout=300
    )
    response.raise_for_status()
    vectors = response.json().get("embeddings")
    if not isinstance(vectors, list) or len(vectors) != len(texts):
        raise ValueError("Mô hình embedding trả kết quả không hợp lệ.")
    if any(not isinstance(vector, list) or not vector for vector in vectors):
        raise ValueError("Mô hình embedding trả vector rỗng.")
    if any(len(vector) != len(vectors[0]) or any(
        isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
        for value in vector
    ) for vector in vectors):
        raise ValueError("Mô hình embedding trả vector không hợp lệ hoặc không cùng kích thước.")
    return vectors


def queue_document_index(db, project_id: str, document_id: str, embed_model: str) -> str:
    if not db.connection.execute(
        """SELECT 1 FROM documents d JOIN papers p ON p.id=d.paper_id
           WHERE d.id=? AND p.project_id=?""", (document_id, project_id)
    ).fetchone():
        raise ValueError("Tài liệu không thuộc dự án.")
    try:
        digest = model_identity(embed_model)
        runtime = ollama_version()
    except (httpx.HTTPError, ValueError):
        digest, runtime = None, None
    rows = db.connection.execute(
        "SELECT id,payload FROM jobs WHERE kind='index_document' AND status IN ('pending','running','paused')"
    ).fetchall()
    for job_id, raw in rows:
        queued = json.loads(raw)
        if (queued.get("project_id"), queued.get("document_id"), queued.get("model"),
                queued.get("digest"), queued.get("runtime")) == (
            project_id, document_id, embed_model, digest, runtime
        ):
            return job_id
    return enqueue(db, "index_document", {
        "project_id": project_id, "document_id": document_id, "model": embed_model,
        "digest": digest, "runtime": runtime, "request_id": str(uuid4()),
    })


def process_document_index(db, payload: dict) -> dict:
    if payload["digest"] and (
        model_identity(payload["model"]) != payload["digest"] or ollama_version() != payload["runtime"]
    ):
        raise ValueError("Mô hình hoặc runtime embedding đã thay đổi. Hãy tạo lượt mới.")
    count = index_document(db, payload["project_id"], payload["document_id"], payload["model"])
    return {"document_id": payload["document_id"], "passages": count}


def index_document(db, project_id: str, document_id: str, embed_model: str) -> int:
    row = db.connection.execute(
        """SELECT d.paper_id,d.pages,d.status,d.path,d.sha256 FROM documents d JOIN papers p ON p.id=d.paper_id
           WHERE d.id=? AND p.project_id=?""", (document_id, project_id)
    ).fetchone()
    if not row:
        raise ValueError("Tài liệu không thuộc dự án.")
    if row[2] != "parsed" or not row[1]:
        raise ValueError("Tài liệu chưa có văn bản theo trang.")
    from slr_engine.workflows.extraction.documents import document_integrity
    if document_integrity(row[3], row[4]) != "verified":
        raise ValueError("PDF không còn nguyên vẹn, cần khôi phục tài liệu trước khi lập chỉ mục.")
    pages = json.loads(row[1])
    passages = []
    for number, page in enumerate(pages, 1):
        for start in range(0, len(page), 1050):
            value = page[start:start + 1200]
            if not value.strip():
                continue
            text_hash = hashlib.sha256(value.encode("utf-8")).hexdigest()
            key = f"{document_id}:{number}:{start}:{start + len(value)}:{text_hash}"
            passages.append((str(uuid5(NAMESPACE_URL, key)), project_id, row[0], document_id,
                             text_hash, number, start, start + len(value), value))
    if not passages:
        raise ValueError("Tài liệu không có đoạn văn bản để lập chỉ mục.")
    lexical_ready = False
    errors = []
    with db.connection:
        try:
            db.connection.execute(
                "CREATE VIRTUAL TABLE IF NOT EXISTS ai_passage_fts USING fts5(passage_id UNINDEXED, text)"
            )
            lexical_ready = True
        except sqlite3.OperationalError as exc:
            errors.append(f"FTS5: {exc}")
        for passage in passages:
            db.connection.execute("INSERT OR IGNORE INTO ai_passages VALUES (?,?,?,?,?,?,?,?,?)", passage)
            if lexical_ready:
                db.connection.execute("DELETE FROM ai_passage_fts WHERE passage_id=?", (passage[0],))
                db.connection.execute("INSERT INTO ai_passage_fts(passage_id,text) VALUES (?,?)",
                                      (passage[0], passage[8]))
    digest = None
    runtime = None
    semantic_ready = False
    try:
        digest = model_identity(embed_model)
        if not digest:
            raise ValueError("Không xác định được phiên bản mô hình embedding.")
        runtime = ollama_version()
        vectors = []
        for offset in range(0, len(passages), 32):
            vectors.extend(_embeddings(embed_model, [item[8] for item in passages[offset:offset + 32]]))
        with db.connection:
            for passage, vector in zip(passages, vectors):
                db.connection.execute(
                    "INSERT OR IGNORE INTO ai_embedding_versions VALUES (?,?,?,?,?)",
                    (passage[0], embed_model, digest, runtime, json.dumps(vector)),
                )
        semantic_ready = True
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        errors.append(f"Embedding: {exc}")
    with db.connection:
        db.connection.execute(
            """INSERT INTO ai_document_indexes
               (document_id,model,model_digest,lexical_ready,semantic_ready,error,updated_at,runtime)
               VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(document_id) DO UPDATE SET model=excluded.model,model_digest=excluded.model_digest,
               lexical_ready=excluded.lexical_ready,semantic_ready=excluded.semantic_ready,
               error=excluded.error,updated_at=excluded.updated_at,runtime=excluded.runtime""",
            (document_id, embed_model, digest, int(lexical_ready), int(semantic_ready),
             "; ".join(errors) or None, datetime.now(timezone.utc).isoformat(), runtime),
        )
    if errors:
        raise ValueError(f"Đã lưu {len(passages)} đoạn. " + "; ".join(errors))
    return len(passages)


def read_passage(db, project_id: str, passage_id: str) -> dict:
    cursor = db.connection.execute(
        """SELECT id,paper_id,document_id,text_hash,page,start_offset,end_offset,text
           FROM ai_passages WHERE id=? AND project_id=?""", (passage_id, project_id)
    )
    row = cursor.fetchone()
    if not row:
        raise ValueError("Không tìm thấy đoạn trong dự án.")
    return dict(zip(("id", "paper_id", "document_id", "text_hash", "page", "start", "end", "text"), row))


def hybrid_search(db, project_id: str, revision: str, rq: str, k: int,
                  *, allowed_ids: set[str] | None = None) -> list[str]:
    return hybrid_search_details(db, project_id, revision, rq, k, allowed_ids=allowed_ids)["passage_ids"]


def hybrid_search_details(db, project_id: str, revision: str, rq: str, k: int,
                          *, allowed_ids: set[str] | None = None,
                          index_rows: list[dict] | None = None) -> dict:
    if require_frozen(db, revision)["project_id"] != project_id or k < 1 or not rq.strip():
        raise ValueError("Câu hỏi, dự án hoặc số kết quả không hợp lệ.")
    if allowed_ids is not None:
        rows = db.connection.execute(
            "SELECT id,document_id,text FROM ai_passages WHERE project_id=? ORDER BY id", (project_id,)
        ).fetchall()
        rows = [row for row in rows if row[0] in allowed_ids]
    else:
        rows = db.connection.execute(
            """SELECT p.id,p.document_id,p.text FROM ai_passages p WHERE p.project_id=?
               AND EXISTS (SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                           WHERE s.paper_id=p.paper_id AND r.project_id=? AND r.protocol_id=? AND r.scope='official')
               ORDER BY p.id""", (project_id, project_id, revision)
        ).fetchall()
        current_documents = {row[0] for row in db.connection.execute(
            """SELECT d.id FROM documents d JOIN papers p ON p.id=d.paper_id WHERE p.project_id=?
               AND d.rowid=(SELECT MAX(d2.rowid) FROM documents d2 WHERE d2.paper_id=d.paper_id)""",
            (project_id,),
        )}
        rows = [row for row in rows if row[1] in current_documents]
    if not rows:
        return {"passage_ids": [], "mode": "empty", "warnings": [],
                "model": None, "model_digest": None, "lexical_order": [], "semantic_order": []}
    candidates = {row[0] for row in rows}
    document_ids = {row[1] for row in rows}
    if index_rows is None:
        indexes = db.connection.execute(
            "SELECT document_id,model,model_digest,lexical_ready,semantic_ready,error,runtime FROM ai_document_indexes ORDER BY updated_at DESC"
        ).fetchall()
    else:
        indexes = [(row["document_id"], row["model"], row["model_digest"], row["lexical_ready"],
                    row["semantic_ready"], row["error"], row.get("runtime"))
                   for row in sorted(index_rows, key=lambda item: item["updated_at"], reverse=True)]
    indexes = [row for row in indexes if row[0] in document_ids]
    warnings = [row[5] for row in indexes if row[5]]
    if {row[0] for row in indexes} != document_ids:
        warnings.append("Một số tài liệu chưa có trạng thái lập chỉ mục hiện hành.")
    if any(not row[3] for row in indexes):
        warnings.append("Một số tài liệu thiếu chỉ mục từ khóa.")
    selected = next((row for row in indexes if row[4] and row[2]), None)
    semantic = []
    if not selected:
        warnings.append("Chưa có chỉ mục ngữ nghĩa. Kết quả dùng từ khóa nếu FTS5 khả dụng.")
    if selected:
        model, digest = selected[1:3]
        matching_documents = {row[0] for row in indexes
                              if row[4] and row[2] == digest and row[6] == selected[6]}
        semantic_candidates = {row[0] for row in rows if row[1] in matching_documents}
        try:
            if model_identity(model) != digest:
                raise ValueError("Mô hình embedding đã đổi, cần lập lại chỉ mục.")
            if selected[6] and ollama_version() != selected[6]:
                raise ValueError("Phiên bản Ollama đã đổi, cần lập lại chỉ mục.")
            if not selected[6]:
                warnings.append("Chỉ mục cũ chưa lưu phiên bản Ollama.")
            query_vector = _embeddings(model, [rq])[0]
            query_norm = math.sqrt(sum(float(x) ** 2 for x in query_vector))
            scored = []
            if selected[6]:
                vectors = db.connection.execute(
                    """SELECT v.passage_id,v.vector FROM ai_embedding_versions v
                       JOIN ai_passages p ON p.id=v.passage_id
                       WHERE p.project_id=? AND v.model_digest=? AND v.runtime=?""",
                    (project_id, digest, selected[6]),
                ).fetchall()
            else:
                vectors = db.connection.execute(
                    """SELECT v.passage_id,v.vector FROM ai_embeddings v
                       JOIN ai_passages p ON p.id=v.passage_id WHERE p.project_id=? AND v.model_digest=?""",
                    (project_id, digest),
                ).fetchall()
            for passage_id, encoded in vectors:
                if passage_id not in semantic_candidates:
                    continue
                vector = json.loads(encoded)
                if len(vector) != len(query_vector):
                    raise ValueError("Vector trong chỉ mục có kích thước không khớp.")
                norm = math.sqrt(sum(float(x) ** 2 for x in vector))
                similarity = sum(float(a) * float(b) for a, b in zip(vector, query_vector)) / (norm * query_norm) if norm and query_norm else 0
                scored.append((passage_id, similarity))
            semantic = [item[0] for item in sorted(scored, key=lambda item: (-item[1], item[0]))[:k]]
            if len(scored) < len(candidates):
                warnings.append("Một số đoạn chưa có embedding của mô hình đang chọn.")
        except (httpx.HTTPError, ValueError, TypeError) as exc:
            warnings.append(f"Tìm theo nghĩa không khả dụng: {exc}")
    terms = re.findall(r"\w+", rq, flags=re.UNICODE)
    lexical = []
    if terms:
        expression = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)
        try:
            has_persistent_fts = (
                len(indexes) == len(document_ids)
                and all(row[3] for row in indexes)
                and bool(db.connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='ai_passage_fts'"
                ).fetchone())
            )
            if has_persistent_fts:
                matches = db.connection.execute(
                    "SELECT passage_id FROM ai_passage_fts WHERE ai_passage_fts MATCH ? ORDER BY bm25(ai_passage_fts),passage_id",
                    (expression,),
                ).fetchall()
                lexical = [row[0] for row in matches if row[0] in candidates][:k]
            else:
                with closing(sqlite3.connect(":memory:")) as search_db:
                    search_db.execute("CREATE VIRTUAL TABLE passages USING fts5(passage_id UNINDEXED, text)")
                    search_db.executemany(
                        "INSERT INTO passages(passage_id,text) VALUES (?,?)",
                        ((row[0], row[2]) for row in rows),
                    )
                    lexical = [row[0] for row in search_db.execute(
                        "SELECT passage_id FROM passages WHERE passages MATCH ? ORDER BY bm25(passages),passage_id LIMIT ?",
                        (expression, k),
                    )]
        except sqlite3.OperationalError as exc:
            warnings.append(f"Tìm theo từ khóa không khả dụng: {exc}")
    scores = {}
    for ranking in (lexical, semantic):
        for rank, passage_id in enumerate(ranking, 1):
            scores[passage_id] = scores.get(passage_id, 0.0) + 1 / (60 + rank)
    mode = "hybrid" if semantic and not any("từ khóa" in item for item in warnings) else (
        "semantic" if semantic else "lexical")
    if not scores and warnings and not semantic and any("từ khóa không khả dụng" in item for item in warnings):
        raise ValueError("Không có kênh truy xuất khả dụng. " + "; ".join(warnings))
    return {"passage_ids": sorted(scores, key=lambda passage_id: (-scores[passage_id], passage_id))[:k],
            "mode": mode, "warnings": warnings, "lexical_order": lexical, "semantic_order": semantic,
            "model": selected[1] if selected else None, "model_digest": selected[2] if selected else None}
