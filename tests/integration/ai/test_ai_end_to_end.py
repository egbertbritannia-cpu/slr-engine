"""Deterministic RQ-to-official-export acceptance on synthetic research."""

import csv
import io
import json
import hashlib
import zipfile

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.screening.crosscheck import create_v1_packet, import_v1_reviews, save_evidence_review
from slr_engine.workflows.search.discovery import import_records, list_papers, authorize_imported_search
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.reporting.exporting import export_snapshot
from slr_engine.workflows.protocol import save_draft, approve_protocol
from slr_engine.workflows.reporting.quality import readiness
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.review.stages import record_review
from slr_engine.workflows.synthesis.synthesis import save_claim
from tests.integration.test_acceptance_core import FIXTURES, QUOTE


def test_synthetic_rq_finishes_with_validated_official_export(isolated_data_dir, tmp_path):
    rq = "What recall is reported by the synthetic heritage QA benchmark?"
    fields = ["Tool/LLM", "Metric", "Kết quả", "Hạn chế"]
    protocol = {
        "profile": "Tùy chỉnh", "rq": rq, "sources": ["Synthetic fixture"],
        "search_string": "synthetic heritage QA", "inclusion": ["Synthetic benchmark"],
        "exclusion": ["Out of scope"], "branches": [{"id": "B1", "description": "Heritage QA"}],
        "snowballing": {"enabled": False},
        "evidence_fields": [{"name": name, "type": "text"} for name in fields],
        "quality_gates": {"min_papers": 1, "tool_ratio": 1, "numeric_ratio": 1,
                          "limitations_ratio": 1, "require_metric": True},
        "crosscheck": {"v1_ratio": 1, "evidence_ratio": 1, "evidence_min_papers": 1,
                       "max_cell_disagreement": 0},
    }
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Synthetic RQ acceptance")
        revision = save_draft(db, project, protocol)
        approve_protocol(db, revision, "fixture-primary")
        metadata = [{"title": "Synthetic heritage question answering",
                     "abstract": QUOTE, "doi": "10.5555/synthetic.end-to-end", "year": 2025},
                    {"title": "Museum retrieval benchmark", "abstract": QUOTE,
                     "doi": "10.5555/synthetic.second", "year": 2025},
                    {"title": "Agricultural irrigation study", "abstract": "Irrigation",
                     "doi": "10.5555/synthetic.excluded", "year": 2025}]
        import_records(db, project, revision, "Synthetic fixture", metadata,
                       raw=json.dumps(metadata).encode(), query=protocol["search_string"])
        papers = list_papers(db, project, revision)
        paper = next(row["id"] for row in papers if row["title"] == metadata[0]["title"])
        second = next(row["id"] for row in papers if row["title"] == metadata[1]["title"])
        excluded = next(row["id"] for row in papers if row["title"] == metadata[2]["title"])
        decide(db, project, revision, excluded, "V1", "EXCLUDE", "Out of scope", "Irrigation", "fixture-primary")
        decide(db, project, revision, paper, "V1", "INCLUDE", "Synthetic benchmark", QUOTE, "fixture-primary")
        document = attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
        decide(db, project, revision, paper, "V2", "INCLUDE", "Synthetic full text",
               QUOTE, "fixture-primary", page=1)
        ids = []
        values = ["Synthetic QA", "Recall", "0.8", "Synthetic data only"]
        for field, value in zip(fields, values):
            evidence = save_evidence(db, project, revision, paper, field, value,
                document, 1, QUOTE, "fixture-primary",
                numeric_result_verified=field == "Kết quả", specific_metric_verified=field == "Metric")
            ids.append(evidence)
            save_evidence_review(db, project, revision, evidence, "fixture-independent",
                                 value, "Compared against fixed synthetic reference")
        decide(db, project, revision, second, "V1", "INCLUDE", "Synthetic benchmark", QUOTE, "fixture-primary")
        second_document = attach_pdf(db, project, second, (FIXTURES / "source.pdf").read_bytes())
        decide(db, project, revision, second, "V2", "INCLUDE", "Synthetic full text",
               QUOTE, "fixture-primary", page=1)
        for field, value in zip(fields, values):
            evidence = save_evidence(db, project, revision, second, field, value,
                second_document, 1, QUOTE, "fixture-primary",
                numeric_result_verified=field == "Kết quả", specific_metric_verified=field == "Metric")
            save_evidence_review(db, project, revision, evidence, "fixture-independent",
                                 value, "Compared against fixed synthetic reference")
        packet, blob = create_v1_packet(db, project, revision, 42, ratio=1)
        rows = list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))))
        for row in rows:
            row.update(label="EXCLUDE" if row["paper_id"] == excluded else "INCLUDE",
                       reason="Matches fixed synthetic reference", reviewer="fixture-independent")
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        import_v1_reviews(db, packet, output.getvalue().encode())
        counter = import_records(db, project, revision, "Synthetic fixture", [],
                                 raw=b'{"results":[]}', query="synthetic contradictory benchmark")
        authorize_imported_search(db, project, revision, counter["run_id"], purpose="counter",
                                  reviewer="fixture-primary", reason="Synthetic counter-search with no results")
        save_claim(db, project, revision, rq, QUOTE, [ids[2]], "fixture-primary")
        for stage in ("discovery", "v1", "v2", "evidence", "crosscheck", "quality", "synthesis"):
            record_review(db, project, revision, stage, "approved", "fixture-primary", "Synthetic acceptance reference")
        snapshot = create_snapshot(db, revision)
        state = readiness(get_snapshot(db, snapshot)["content"])
        assert state["ready"], state["problems"]
        exported = export_snapshot(db, snapshot, "official")
        (tmp_path / "synthetic-final-slr.zip").write_bytes(exported)
        with zipfile.ZipFile(io.BytesIO(exported)) as archive:
            assert archive.testzip() is None
            manifest = json.loads(archive.read("manifest.json"))
            for name, digest in manifest["files"].items():
                assert hashlib.sha256(archive.read(name)).hexdigest() == digest
            prisma = json.loads(archive.read("prisma.json"))
            assert prisma["main"]["identified"] == 3
            assert prisma["included_total"] == 2
            assert prisma["main"]["v1_excluded"] == 1
            assert prisma["main"]["v1_pending"] == prisma["main"]["v2_pending"] == 0
            synthesis = json.loads(archive.read("rq-synthesis.json"))
            assert synthesis["claims"][0]["claim"] == QUOTE
            assert synthesis["links"][0]["evidence_id"] == ids[2]
            evidence_rows = list(csv.DictReader(io.StringIO(archive.read("evidence.csv").decode("utf-8-sig"))))
            assert len(evidence_rows) == 2
            evidence_row = next(row for row in evidence_rows if row["paper_id"] == paper)
            for field, value in zip(fields, values):
                assert evidence_row[field] == value
                source = json.loads(evidence_row[field + "_source"])
                assert source["document_id"] == document
                assert source["page"] == 1 and source["quote"] == QUOTE
            assert any(name.endswith(".csv") for name in archive.namelist())
            assert any(name.endswith(".md") for name in archive.namelist())
