"""Blind review packets and import of independent decisions."""

import csv
import io
import json
import math
import random
import re
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.extraction.documents import latest_document
from slr_engine.workflows.screening.screening import current_v2


def _matches_v2_pico(field: str, value: str, decision: dict) -> bool:
    if field != "Gần RQ" or decision.get("near_rq") is None:
        return True
    factors = set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", value.upper()))
    return factors == set(decision["near_rq"])


def create_v1_packet(db, project_id: str, revision: str, seed: int, ratio: float = 0.2) -> tuple[str, bytes]:
    if require_frozen(db, revision)["project_id"] != project_id or not 0 < ratio <= 1:
        raise ValueError("Protocol hoặc tỷ lệ không hợp lệ.")
    rows = db.connection.execute("""
        SELECT p.id,p.title,p.abstract,d.id,d.label
        FROM papers p JOIN screening_decisions d ON d.paper_id=p.id
        WHERE p.project_id=? AND d.protocol_id=? AND d.stage='V1'
          AND EXISTS (SELECT 1 FROM source_records sr JOIN source_runs rr ON rr.id=sr.run_id
                      WHERE sr.paper_id=p.id AND rr.protocol_id=d.protocol_id AND rr.scope='official')
          AND d.rowid=(SELECT MAX(x.rowid) FROM screening_decisions x
                       WHERE x.paper_id=p.id AND x.protocol_id=? AND x.stage='V1')
        ORDER BY p.id
    """, (project_id, revision, revision)).fetchall()
    generator = random.Random(seed)
    retained = [row for row in rows if row[4] in ("INCLUDE", "Unsure")]
    excluded = [row for row in rows if row[4] == "EXCLUDE"]
    count = math.ceil(len(rows) * ratio)
    if retained and excluded:
        count = max(2, count)
        chosen = [generator.choice(retained), generator.choice(excluded)]
        remaining = [row for row in rows if row not in chosen]
        sample = chosen + generator.sample(remaining, min(len(remaining), count - 2))
        generator.shuffle(sample)
    else:
        sample = generator.sample(rows, count) if rows else []
    packet_id = str(uuid4())
    internal = [{"paper_id": row[0], "decision_id": row[3]} for row in sample]
    with db.connection:
        db.connection.execute("INSERT INTO review_packets VALUES (?,?,?,?,?,?)",
            (packet_id, project_id, revision, seed, json.dumps(internal),
             datetime.now(timezone.utc).isoformat()))
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("packet_id", "paper_id", "title", "abstract", "label", "reason", "reviewer"))
    for paper_id, title, abstract, _, _ in sample:
        writer.writerow((packet_id, paper_id, title, abstract, "", "", ""))
    return packet_id, output.getvalue().encode("utf-8-sig")


def import_v1_reviews(db, packet_id: str, blob: bytes) -> int:
    packet = db.connection.execute("SELECT protocol_id,items FROM review_packets WHERE id=?", (packet_id,)).fetchone()
    if not packet:
        raise ValueError("Không tìm thấy phiếu kiểm.")
    revision, raw_items = packet
    items = {item["paper_id"]: item["decision_id"] for item in json.loads(raw_items)}
    rows = list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))))
    if len(rows) != len(items) or len({row.get("paper_id") for row in rows}) != len(items):
        raise ValueError("Phiếu thiếu dòng hoặc có dòng trùng.")
    validated = []
    for row in rows:
        paper_id = row.get("paper_id", "")
        label, reason, reviewer = row.get("label", "").strip(), row.get("reason", "").strip(), row.get("reviewer", "").strip()
        if row.get("packet_id") != packet_id or paper_id not in items or label not in ("INCLUDE", "EXCLUDE", "Unsure") or not reason or not reviewer:
            raise ValueError("Phiếu không hợp lệ hoặc chưa điền đầy đủ.")
        current = db.connection.execute(
            "SELECT id,reviewer FROM screening_decisions WHERE paper_id=? AND protocol_id=? AND stage='V1' ORDER BY rowid DESC LIMIT 1",
            (paper_id, revision),
        ).fetchone()
        if not current or current[0] != items[paper_id]:
            raise ValueError("Quyết định đã thay đổi từ khi xuất phiếu. Cần tạo phiếu mới.")
        if current[1].strip().casefold() == reviewer.casefold():
            raise ValueError("Người kiểm chéo phải khác người duyệt V1 ban đầu.")
        validated.append((paper_id, label, reason, reviewer))
    with db.connection:
        if db.connection.execute("SELECT 1 FROM independent_reviews WHERE packet_id=?", (packet_id,)).fetchone():
            raise ValueError("Phiếu này đã được nhập.")
        for paper_id, label, reason, reviewer in validated:
            db.connection.execute("INSERT INTO independent_reviews VALUES (?,?,?,?,?,?,?,?)",
                (str(uuid4()), packet_id, paper_id, items[paper_id], label, reason, reviewer,
                 datetime.now(timezone.utc).isoformat()))
    return len(validated)


def save_evidence_review(db, project_id: str, revision: str, evidence_id: str,
                         reviewer: str, value: str, note: str) -> str:
    row = db.connection.execute("""
        SELECT e.paper_id,e.reviewer,e.value,e.field,e.document_id FROM evidence_values e
        JOIN papers p ON p.id=e.paper_id
        WHERE e.id=? AND e.protocol_id=? AND p.project_id=?
    """, (evidence_id, revision, project_id)).fetchone()
    if not row or not reviewer.strip() or not value.strip():
        raise ValueError("Cần bằng chứng, reviewer và giá trị kiểm chéo.")
    if reviewer.strip().casefold() == row[1].strip().casefold():
        raise ValueError("Người kiểm chéo phải khác người duyệt bằng chứng.")
    current = db.connection.execute(
        "SELECT id FROM evidence_values WHERE paper_id=? AND protocol_id=? AND field=? ORDER BY rowid DESC LIMIT 1",
        (row[0], revision, row[3]),
    ).fetchone()
    v2 = current_v2(db, row[0], revision)
    document = latest_document(db, row[0]) if v2 and v2["label"] == "INCLUDE" else None
    if (not current or current[0] != evidence_id or not document or document["status"] != "parsed"
            or (row[2].strip().upper() != "N/A" and row[4] != document["id"])
            or not _matches_v2_pico(row[3], row[2], v2)):
        raise ValueError("Bằng chứng, quyết định V2 hoặc PDF đã thay đổi; cần duyệt lại trước khi kiểm chéo.")
    review_id = str(uuid4())
    with db.connection:
        db.connection.execute("INSERT INTO evidence_reviews VALUES (?,?,?,?,?,?,?,?,?)",
            (review_id, project_id, revision, row[0], evidence_id, reviewer.strip(), value.strip(),
             note.strip(), datetime.now(timezone.utc).isoformat()))
    return review_id


def resolve_conflict(db, project_id: str, revision: str, kind: str, review_id: str,
                     decision: str, reason: str, reviewer: str) -> str:
    if kind not in ("v1", "evidence") or not all((decision.strip(), reason.strip(), reviewer.strip())):
        raise ValueError("Cần loại bất đồng, quyết định, lý do và reviewer.")
    if kind == "v1":
        exists = db.connection.execute(
            "SELECT 1 FROM independent_reviews i JOIN review_packets p ON p.id=i.packet_id WHERE i.id=? AND p.project_id=? AND p.protocol_id=?",
            (review_id, project_id, revision),
        ).fetchone()
    else:
        exists = db.connection.execute(
            "SELECT 1 FROM evidence_reviews WHERE id=? AND project_id=? AND protocol_id=?",
            (review_id, project_id, revision),
        ).fetchone()
    if not exists:
        raise ValueError("Không tìm thấy kiểm chéo thuộc dự án.")
    if kind == "v1":
        row = db.connection.execute("""
            SELECT i.paper_id FROM independent_reviews i WHERE i.id=?
        """, (review_id,)).fetchone()
        current = db.connection.execute(
            "SELECT label FROM screening_decisions WHERE paper_id=? AND protocol_id=? AND stage='V1' ORDER BY rowid DESC LIMIT 1",
            (row[0], revision),
        ).fetchone()
        if decision not in ("INCLUDE", "EXCLUDE", "Unsure") or not current or current[0] != decision:
            raise ValueError("Kết luận phải khớp quyết định V1 hiện tại; hãy sửa quyết định trước.")
    else:
        row = db.connection.execute("""
            SELECT e.paper_id,e.field FROM evidence_reviews r JOIN evidence_values e ON e.id=r.evidence_id
            WHERE r.id=?
        """, (review_id,)).fetchone()
        current = db.connection.execute(
            "SELECT value FROM evidence_values WHERE paper_id=? AND protocol_id=? AND field=? ORDER BY rowid DESC LIMIT 1",
            (row[0], revision, row[1]),
        ).fetchone()
        if not current or current[0] != decision.strip():
            raise ValueError("Kết luận phải khớp bằng chứng hiện tại; hãy sửa bằng chứng trước.")
    resolution_id = str(uuid4())
    with db.connection:
        db.connection.execute("INSERT INTO conflict_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
            (resolution_id, project_id, revision, kind, review_id, decision.strip(), reason.strip(),
             reviewer.strip(), datetime.now(timezone.utc).isoformat()))
    return resolution_id


def create_evidence_packet(db, project_id: str, revision: str, seed: int, ratio: float = .2) -> tuple[str, bytes]:
    if require_frozen(db, revision)["project_id"] != project_id or not 0 < ratio <= 1:
        raise ValueError("Protocol hoặc tỷ lệ không hợp lệ.")
    rows = db.connection.execute("""
        SELECT e.id,e.paper_id,p.title,e.field,e.value,e.page,e.quote,e.reviewer,e.document_id
        FROM evidence_values e JOIN papers p ON p.id=e.paper_id
        WHERE p.project_id=? AND e.protocol_id=?
          AND EXISTS (SELECT 1 FROM source_records sr JOIN source_runs rr ON rr.id=sr.run_id
                      WHERE sr.paper_id=e.paper_id AND rr.protocol_id=e.protocol_id AND rr.scope='official')
          AND e.rowid=(SELECT MAX(x.rowid) FROM evidence_values x
                       WHERE x.paper_id=e.paper_id AND x.protocol_id=e.protocol_id AND x.field=e.field)
          AND EXISTS (SELECT 1 FROM screening_decisions d WHERE d.paper_id=e.paper_id AND d.protocol_id=e.protocol_id
                      AND d.stage='V2' AND d.label='INCLUDE'
                      AND d.rowid=(SELECT MAX(y.rowid) FROM screening_decisions y
                                   WHERE y.paper_id=e.paper_id AND y.protocol_id=e.protocol_id AND y.stage='V2'))
        ORDER BY e.paper_id,e.field
    """, (project_id, revision)).fetchall()
    valid_documents, current_decisions = {}, {}
    for paper_id in {row[1] for row in rows}:
        v2 = current_v2(db, paper_id, revision)
        current_decisions[paper_id] = v2
        valid_documents[paper_id] = latest_document(db, paper_id) if v2 and v2["label"] == "INCLUDE" else None
    rows = [row for row in rows if valid_documents[row[1]] and
            (row[4].strip().upper() == "N/A" or valid_documents[row[1]]["id"] == row[8]) and
            _matches_v2_pico(row[3], row[4], current_decisions[row[1]])]
    paper_ids = sorted({row[1] for row in rows})
    count = min(len(paper_ids), max(3, math.ceil(len(paper_ids) * ratio))) if paper_ids else 0
    near = set()
    for paper_id in paper_ids:
        factors = set(current_decisions[paper_id].get("near_rq") or [])
        if len(factors) >= 3:
            near.add(paper_id)
    generator = random.Random(seed)
    priority = generator.sample(sorted(near), min(count, len(near)))
    remaining = [paper_id for paper_id in paper_ids if paper_id not in priority]
    chosen = set(priority + generator.sample(remaining, count - len(priority)))
    selected = [row for row in rows if row[1] in chosen]
    packet_id = str(uuid4())
    items = [{"evidence_id": row[0], "paper_id": row[1]} for row in selected]
    with db.connection:
        db.connection.execute("INSERT INTO evidence_packets VALUES (?,?,?,?,?,?)",
            (packet_id, project_id, revision, seed, json.dumps(items), datetime.now(timezone.utc).isoformat()))
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("packet_id", "evidence_id", "paper_id", "title", "field", "original_value", "page", "quote",
                     "reviewed_value", "reviewer", "note"))
    for evidence_id, paper_id, title, field, value, page, quote, _, _ in selected:
        writer.writerow((packet_id, evidence_id, paper_id, title, field, value, page or "", quote, "", "", ""))
    return packet_id, output.getvalue().encode("utf-8-sig")


def import_evidence_packet(db, packet_id: str, blob: bytes) -> int:
    packet = db.connection.execute(
        "SELECT project_id,protocol_id,items FROM evidence_packets WHERE id=?", (packet_id,)
    ).fetchone()
    if not packet:
        raise ValueError("Không tìm thấy phiếu kiểm bằng chứng.")
    expected = {item["evidence_id"]: item["paper_id"] for item in json.loads(packet[2])}
    rows = list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))))
    if len(rows) != len(expected) or len({r.get("evidence_id") for r in rows}) != len(expected):
        raise ValueError("Phiếu thiếu dòng hoặc có dòng trùng.")
    validated = []
    document_cache, decision_cache = {}, {}
    for row in rows:
        evidence_id = row.get("evidence_id", "")
        if row.get("packet_id") != packet_id or expected.get(evidence_id) != row.get("paper_id"):
            raise ValueError("Phiếu không khớp nội dung đã xuất.")
        source = db.connection.execute("""
            SELECT field,reviewer,document_id,value FROM evidence_values WHERE id=? AND protocol_id=?
        """, (evidence_id, packet[1])).fetchone()
        if not source or not row.get("reviewed_value", "").strip() or not row.get("reviewer", "").strip():
            raise ValueError("Cần giá trị và người kiểm chéo cho mọi ô.")
        current = db.connection.execute("""
            SELECT id FROM evidence_values WHERE paper_id=? AND protocol_id=? AND field=? ORDER BY rowid DESC LIMIT 1
        """, (expected[evidence_id], packet[1], source[0])).fetchone()
        if not current or current[0] != evidence_id:
            raise ValueError("Bằng chứng đã thay đổi; cần xuất phiếu mới.")
        paper_id = expected[evidence_id]
        if paper_id not in document_cache:
            v2 = current_v2(db, paper_id, packet[1])
            decision_cache[paper_id] = v2
            document_cache[paper_id] = latest_document(db, paper_id) if v2 and v2["label"] == "INCLUDE" else None
        document = document_cache[paper_id]
        if not document or document["status"] != "parsed" or (source[3].strip().upper() != "N/A" and source[2] != document["id"]):
            raise ValueError("PDF hoặc quyết định V2 đã thay đổi; cần xuất phiếu mới.")
        if not _matches_v2_pico(source[0], source[3], decision_cache[paper_id]):
            raise ValueError("PICO của V2 đã thay đổi; cần duyệt lại bằng chứng và xuất phiếu mới.")
        if source[1].strip().casefold() == row["reviewer"].strip().casefold():
            raise ValueError("Người kiểm chéo phải khác người trích xuất.")
        validated.append((evidence_id, expected[evidence_id], row["reviewer"].strip(),
                          row["reviewed_value"].strip(), row.get("note", "").strip()))
    with db.connection:
        for evidence_id, paper_id, reviewer, value, note in validated:
            if db.connection.execute(
                "SELECT 1 FROM evidence_reviews WHERE evidence_id=? AND reviewer=?", (evidence_id, reviewer)
            ).fetchone():
                raise ValueError("Đã có kết quả kiểm chéo của reviewer cho ô này.")
            db.connection.execute("INSERT INTO evidence_reviews VALUES (?,?,?,?,?,?,?,?,?)",
                (str(uuid4()), packet[0], packet[1], paper_id, evidence_id, reviewer, value, note,
                 datetime.now(timezone.utc).isoformat()))
    return len(validated)
