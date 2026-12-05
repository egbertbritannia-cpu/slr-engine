"""Immutable reference sets for AI evaluation."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.protocol import require_frozen


def save_eval_draft(db, project_id: str, revision: str, manifest: dict) -> None:
    if require_frozen(db, revision)["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    if not isinstance(manifest, dict):
        raise ValueError("Bản nháp cần là một object JSON.")
    with db.connection:
        db.connection.execute(
            """INSERT INTO ai_evaluation_drafts VALUES (?,?,?,?)
               ON CONFLICT(project_id,protocol_id) DO UPDATE SET
               manifest=excluded.manifest,updated_at=excluded.updated_at""",
            (project_id, revision, json.dumps(manifest, ensure_ascii=False),
             datetime.now(timezone.utc).isoformat()),
        )


def get_eval_draft(db, project_id: str, revision: str) -> dict | None:
    row = db.connection.execute(
        "SELECT manifest FROM ai_evaluation_drafts WHERE project_id=? AND protocol_id=?",
        (project_id, revision),
    ).fetchone()
    return json.loads(row[0]) if row else None


def _canonical_paper(db, project_id: str, paper_id: str) -> str:
    seen = set()
    while True:
        if paper_id in seen:
            raise ValueError("Chuỗi bài trùng chứa vòng lặp.")
        seen.add(paper_id)
        row = db.connection.execute(
            "SELECT id FROM papers WHERE id=? AND project_id=?", (paper_id, project_id)
        ).fetchone()
        if not row:
            raise ValueError("Bài tham chiếu không thuộc dự án.")
        alias = db.connection.execute(
            "SELECT canonical_id FROM paper_aliases WHERE duplicate_id=?", (paper_id,)
        ).fetchone()
        if not alias:
            return paper_id
        paper_id = alias[0]


def freeze_eval_set(db, project_id: str, revision: str, manifest: dict) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    if not isinstance(manifest, dict) or manifest.get("dataset_kind") not in ("synthetic", "real"):
        raise ValueError("Cần loại bộ tham chiếu synthetic hoặc real.")
    normalized = json.loads(json.dumps(manifest, ensure_ascii=False))
    split_ids = {}
    for split in ("train", "replay", "holdout"):
        entries = normalized.get(split, [])
        if not isinstance(entries, list):
            raise ValueError(f"{split} cần là danh sách.")
        split_ids[split] = set()
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("paper_id"), str):
                raise ValueError("Mỗi nhãn tham chiếu cần paper_id.")
            entry["paper_id"] = _canonical_paper(db, project_id, entry["paper_id"])
            if not db.connection.execute(
                """SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                   WHERE s.paper_id=? AND r.project_id=? AND r.protocol_id=? AND r.scope='official' LIMIT 1""",
                (entry["paper_id"], project_id, revision),
            ).fetchone():
                raise ValueError("Bài tham chiếu cần thuộc tập nguồn chính thức của protocol.")
            if entry["paper_id"] in split_ids[split]:
                raise ValueError(f"Bài bị lặp trong {split}.")
            if entry.get("label") not in ("INCLUDE", "EXCLUDE"):
                raise ValueError("Nhãn tham chiếu cần là INCLUDE hoặc EXCLUDE.")
            split_ids[split].add(entry["paper_id"])
    if (split_ids["train"] & split_ids["holdout"] or split_ids["train"] & split_ids["replay"]
            or split_ids["replay"] & split_ids["holdout"]):
        raise ValueError("Một bài xuất hiện trong nhiều tập train, replay hoặc holdout.")
    queries = normalized.get("retrieval_queries", [])
    extraction = normalized.get("extraction", [])
    if not isinstance(queries, list) or not isinstance(extraction, list):
        raise ValueError("retrieval_queries và extraction cần là danh sách.")
    questions = set()
    for query in queries:
        if not isinstance(query, dict) or not isinstance(query.get("question"), str) or not query["question"].strip():
            raise ValueError("Mỗi truy vấn đánh giá cần question.")
        if query["question"] in questions:
            raise ValueError("Câu hỏi đánh giá không được lặp.")
        questions.add(query["question"])
        if not isinstance(query.get("passage_ids"), list) or not query["passage_ids"]:
            raise ValueError("Mỗi truy vấn đánh giá cần passage_ids.")
        if any(not isinstance(passage_id, str) for passage_id in query["passage_ids"]):
            raise ValueError("Mã đoạn tham chiếu cần là chuỗi.")
        if len(set(query["passage_ids"])) != len(query["passage_ids"]):
            raise ValueError("Mã đoạn tham chiếu không được lặp trong cùng câu hỏi.")
        for passage_id in query["passage_ids"]:
            passage = db.connection.execute(
                "SELECT paper_id FROM ai_passages WHERE id=? AND project_id=?", (passage_id, project_id)
            ).fetchone()
            if not passage or _canonical_paper(db, project_id, passage[0]) not in split_ids["holdout"]:
                raise ValueError("Đoạn đánh giá phải thuộc bài trong holdout.")
    cells = set()
    for cell in extraction:
        if not isinstance(cell, dict) or not all(key in cell for key in ("paper_id", "field", "value")):
            raise ValueError("Ô tham chiếu cần paper_id, field và value.")
        if not isinstance(cell["paper_id"], str) or not isinstance(cell["field"], str) or not cell["field"].strip():
            raise ValueError("Ô tham chiếu cần mã bài và trường bằng chứng hợp lệ.")
        cell["paper_id"] = _canonical_paper(db, project_id, cell["paper_id"])
        if cell["paper_id"] not in split_ids["holdout"]:
            raise ValueError("Ô đánh giá phải thuộc bài trong holdout.")
        key = (cell["paper_id"], cell["field"])
        if key in cells:
            raise ValueError("Ô đánh giá trùng bài và trường bằng chứng.")
        cells.add(key)
    serialized = json.dumps(normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
    set_id = str(uuid4())
    with db.connection:
        db.connection.execute(
            "INSERT INTO ai_evaluation_sets VALUES (?,?,?,?,?,?)",
            (set_id, project_id, revision, serialized, digest, datetime.now(timezone.utc).isoformat()),
        )
    return set_id


def holdout_paper_ids(db, project_id: str, revision: str) -> set[str]:
    rows = db.connection.execute(
        "SELECT manifest FROM ai_evaluation_sets WHERE project_id=? AND protocol_id=?",
        (project_id, revision),
    ).fetchall()
    return {
        _canonical_paper(db, project_id, entry["paper_id"])
        for row in rows
        for entry in json.loads(row[0]).get("holdout", [])
    }
