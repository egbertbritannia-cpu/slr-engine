"""Generate a clearly labelled research draft from stored decisions."""

import csv
import io
import json
import zipfile
from collections import Counter

from slr_engine.workflow.discovery import list_papers
from slr_engine.workflow.evidence import evidence_for
from slr_engine.workflow.protocol import require_frozen
from slr_engine.workflow.screening import latest_decision
from slr_engine.workflow.synthesis import list_claims


def export_draft(db, project_id: str, revision: str) -> bytes:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    papers = list_papers(db, project_id)
    table = io.StringIO(newline="")
    writer = csv.DictWriter(table, fieldnames=["id", "title", "doi", "year", "v1", "v2"])
    writer.writeheader()
    counts = Counter()
    evidence = []
    for paper in papers:
        v1 = latest_decision(db, paper["id"], revision, "V1")
        v2 = latest_decision(db, paper["id"], revision, "V2")
        counts["v1_" + (v1["label"] if v1 else "PENDING")] += 1
        counts["v2_" + (v2["label"] if v2 else "PENDING")] += 1
        writer.writerow({"id": paper["id"], "title": paper["title"], "doi": paper["doi"],
                         "year": paper["year"], "v1": v1["label"] if v1 else "",
                         "v2": v2["label"] if v2 else ""})
        evidence.extend(evidence_for(db, paper["id"], revision))
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("README.txt", "BẢN NHÁP: chưa đối chiếu PRISMA, nguồn, kiểm chéo hoặc quality gates.\n")
        archive.writestr("protocol.json", json.dumps(protocol, ensure_ascii=False, indent=2))
        archive.writestr("papers.csv", table.getvalue().encode("utf-8-sig"))
        archive.writestr("counts.json", json.dumps(counts, ensure_ascii=False, indent=2))
        archive.writestr("evidence.json", json.dumps(evidence, ensure_ascii=False, indent=2))
        archive.writestr("synthesis.json", json.dumps(list_claims(db, project_id, revision), ensure_ascii=False, indent=2))
    return output.getvalue()
