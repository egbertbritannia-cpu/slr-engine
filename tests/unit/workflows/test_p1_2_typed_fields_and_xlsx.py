"""Unit tests for P1-2 typed extraction fields, bbox_json persistence, telemetry, and pure-stdlib .xlsx round-trip."""

from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf, latest_document
from slr_engine.workflows.extraction.evidence import evidence_for, save_evidence
from slr_engine.workflows.extraction.extraction import (
    EXTRACTION_HASH,
    approve_evidence_proposal,
    field_acceptance_telemetry,
)
from slr_engine.workflows.extraction.xlsx_io import (
    _build_xlsx,
    export_extraction_workbook,
    parse_extraction_workbook,
)
from slr_engine.workflows.protocol import approve_protocol, get_protocol, save_draft, validate_protocol
from slr_engine.workflows.reporting.quality import readiness
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.review.stages import record_review
from slr_engine.workflows.review.team_import import (
    accept_contribution_evidence,
    import_extraction_workbook,
)
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.synthesis.synthesis import save_claim

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "slr"
QUOTE = "Recall was 0.8 on the synthetic benchmark."


def _base_protocol(evidence_fields: list[dict] | None = None) -> dict:
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does QA support heritage?",
        "sources": ["Synthetic A"],
        "search_string": "heritage QA",
        "inclusion": ["Heritage study"],
        "exclusion": ["Agriculture"],
        "branches": [{"id": "B1", "description": "heritage QA"}],
        "crosscheck": {"v1_ratio": 0.0, "evidence_ratio": 0.0, "evidence_min_papers": 0},
        "quality_gates": {
            "min_papers": 1,
            "tool_ratio": 0.0,
            "numeric_ratio": 0.0,
            "limitations_ratio": 0.0,
            "require_metric": False,
        },
        "snowballing": {"enabled": False},
        "synthesis": {"require_counter_search": False},
    }
    if evidence_fields is not None:
        content["evidence_fields"] = evidence_fields
    return content


def _all_eight_fields() -> list[dict]:
    return [
        {"name": "Notes", "type": "text"},
        {"name": "Score", "type": "number"},
        {"name": "DatasetURL", "type": "url"},
        {"name": "OpenSource", "type": "boolean"},
        {"name": "SampleSize", "type": "integer"},
        {"name": "PublishedDate", "type": "date"},
        {"name": "StudyDesign", "type": "select_one", "options": ["RCT", "Cohort", "CaseStudy"]},
        {"name": "Modalities", "type": "select_many", "options": ["Text", "Image", "Audio"]},
    ]


def _setup_included_paper(tmp_path, evidence_fields: list[dict] | None = None):
    db = open_store(tmp_path)
    project = create_project(db, "Typed Fields Project")
    revision = save_draft(db, project, _base_protocol(evidence_fields))
    approve_protocol(db, revision, "lead-researcher")
    raw = (FIXTURES / "records.csv").read_bytes()
    from slr_engine.workflows.search.discovery import parse_import

    import_records(db, project, revision, "Synthetic A", parse_import(raw, "csv"), raw=raw, query="heritage QA")
    paper_id = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Museum question answering")
    v1_id = decide(db, project, revision, paper_id, "V1", "INCLUDE", "Matches B1", "Heritage question answering", "lead-researcher")
    doc_id = attach_pdf(db, project, paper_id, (FIXTURES / "source.pdf").read_bytes())
    v2_id = decide(db, project, revision, paper_id, "V2", "INCLUDE", "Full text", QUOTE, "lead-researcher", page=1)
    return db, project, revision, paper_id, doc_id, v1_id, v2_id


def test_validate_protocol_eight_types_and_options():
    assert validate_protocol(_base_protocol(_all_eight_fields())) == []

    # Invalid field type
    bad_type = _base_protocol([{"name": "F1", "type": "float_list"}])
    assert validate_protocol(bad_type)

    # select_one / select_many options checks
    for kind in ("select_one", "select_many"):
        assert validate_protocol(_base_protocol([{"name": "F", "type": kind}]))
        assert validate_protocol(_base_protocol([{"name": "F", "type": kind, "options": []}]))
        assert validate_protocol(_base_protocol([{"name": "F", "type": kind, "options": ["A", ""]}]))
        assert validate_protocol(_base_protocol([{"name": "F", "type": kind, "options": ["A", "A"]}]))
        assert validate_protocol(_base_protocol([{"name": "F", "type": kind, "options": ["A", " A "]}]))
        assert validate_protocol(_base_protocol([{"name": "F", "type": kind, "options": [1, 2]}]))


def test_save_evidence_typed_validation_and_na(tmp_path):
    db, project, revision, paper_id, doc_id, _, _ = _setup_included_paper(tmp_path, _all_eight_fields())
    with db:
        # Valid values for all 8 types
        save_evidence(db, project, revision, paper_id, "Notes", "Synthetic note", doc_id, 1, QUOTE, "alice")
        save_evidence(db, project, revision, paper_id, "Score", "0.85", doc_id, 1, QUOTE, "alice")
        save_evidence(db, project, revision, paper_id, "DatasetURL", "https://example.org/ds", doc_id, 1, QUOTE, "alice")
        for bval in ("true", "FALSE", "Yes", "no", "1", "0"):
            save_evidence(db, project, revision, paper_id, "OpenSource", bval, doc_id, 1, QUOTE, "alice")
        for ival in ("42", "-7", "0"):
            save_evidence(db, project, revision, paper_id, "SampleSize", ival, doc_id, 1, QUOTE, "alice")
        save_evidence(db, project, revision, paper_id, "PublishedDate", "2026-03-15", doc_id, 1, QUOTE, "alice")
        save_evidence(db, project, revision, paper_id, "StudyDesign", "Cohort", doc_id, 1, QUOTE, "alice")
        save_evidence(db, project, revision, paper_id, "Modalities", '["Text", "Image"]', doc_id, 1, QUOTE, "alice")
        save_evidence(db, project, revision, paper_id, "Modalities", "Text; Audio", doc_id, 1, QUOTE, "alice")

        # N/A bypasses type check
        save_evidence(db, project, revision, paper_id, "SampleSize", "N/A", None, None, "", "alice")
        save_evidence(db, project, revision, paper_id, "StudyDesign", "N/A", None, None, "", "alice")

        # Invalid values rejected
        bad_cases = [
            ("Score", "nan"),
            ("Score", "not-a-number"),
            ("DatasetURL", "ftp://example.org/file"),
            ("OpenSource", "maybe"),
            ("SampleSize", "3.0"),
            ("SampleSize", "3.5"),
            ("SampleSize", "true"),
            ("SampleSize", "1_000"),
            ("PublishedDate", "15/03/2026"),
            ("PublishedDate", "2026-13-01"),
            ("StudyDesign", "CrossSectional"),
            ("Modalities", "[]"),
            ("Modalities", '["Text", "Video"]'),
            ("Modalities", "Text; Video"),
            ("Modalities", "Text; "),
            ("Modalities", "[broken"),
        ]
        for field, bad_val in bad_cases:
            with pytest.raises(ValueError):
                save_evidence(db, project, revision, paper_id, field, bad_val, doc_id, 1, QUOTE, "alice")


def test_bbox_json_persistence_and_telemetry(tmp_path):
    db, project, revision, paper_id, doc_id, _, v2_id = _setup_included_paper(tmp_path, _all_eight_fields())
    with db:
        bbox1 = json.dumps([[0.1, 0.2, 0.3, 0.4]])
        ev_id = save_evidence(db, project, revision, paper_id, "Notes", "With bbox", doc_id, 1, QUOTE, "alice", bbox_json=bbox1)
        rows = evidence_for(db, paper_id, revision)
        assert len(rows) == 1
        assert rows[0]["id"] == ev_id
        assert rows[0]["bbox_json"] == bbox1

        # Seed extraction run + proposals (one with bbox_json, one without, one invalid_quote)
        run_id = str(uuid4())
        now = datetime.now(timezone.utc).isoformat()
        doc_sha = latest_document(db, paper_id)["sha256"]
        with db.connection:
            db.connection.execute(
                "INSERT INTO evidence_extraction_runs (id,project_id,protocol_id,paper_id,document_id,document_sha256,model,model_digest,prompt_hash,task_keys,status,created_at,ollama_version,basis_v2_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, project, revision, paper_id, doc_id, doc_sha, "qwen3.5:4b", "digest-1", EXTRACTION_HASH, "[]", "completed", now, "0.5", v2_id),
            )
            p_with_bbox = str(uuid4())
            p_override_bbox = str(uuid4())
            p_invalid = str(uuid4())
            p_pending = str(uuid4())
            preset_bbox = json.dumps([[0.25, 0.25, 0.5, 0.5]])
            override_bbox = json.dumps([[0.6, 0.6, 0.8, 0.8]])
            db.connection.execute(
                "INSERT INTO evidence_proposals (id,run_id,task_key,field,value,page,quote,status,details,created_at,bbox_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (p_with_bbox, run_id, "1:0", "SampleSize", "100", 1, QUOTE, "needs_review", "{}", now, preset_bbox),
            )
            db.connection.execute(
                "INSERT INTO evidence_proposals (id,run_id,task_key,field,value,page,quote,status,details,created_at,bbox_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (p_override_bbox, run_id, "1:0", "OpenSource", "true", 1, QUOTE, "needs_review", "{}", now, None),
            )
            db.connection.execute(
                "INSERT INTO evidence_proposals (id,run_id,task_key,field,value,page,quote,status,details,created_at,bbox_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (p_invalid, run_id, "1:0", "SampleSize", "99", 1, "not in page", "invalid_quote", "{}", now, None),
            )
            db.connection.execute(
                "INSERT INTO evidence_proposals (id,run_id,task_key,field,value,page,quote,status,details,created_at,bbox_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (p_pending, run_id, "1:0", "SampleSize", "50", 1, QUOTE, "needs_review", "{}", now, None),
            )

        # Approve using preset bbox_json on proposal
        ev2 = approve_evidence_proposal(db, p_with_bbox, "alice")
        # Approve with explicit bbox_json override (persisted to both evidence_proposals and evidence_values)
        ev3 = approve_evidence_proposal(db, p_override_bbox, "alice", bbox_json=override_bbox)

        by_id = {row["id"]: row for row in evidence_for(db, paper_id, revision)}
        assert by_id[ev2]["bbox_json"] == preset_bbox
        assert by_id[ev3]["bbox_json"] == override_bbox
        prop_bbox = db.connection.execute(
            "SELECT bbox_json FROM evidence_proposals WHERE id=?", (p_override_bbox,)
        ).fetchone()[0]
        assert prop_bbox == override_bbox

        telemetry = {row["field"]: row for row in field_acceptance_telemetry(db, project, revision)}
        assert telemetry["OpenSource"] == {
            "field": "OpenSource",
            "total_proposals": 1,
            "needs_review": 0,
            "invalid_quote": 0,
            "approved": 1,
            "acceptance_rate": 1.0,
        }
        assert telemetry["SampleSize"] == {
            "field": "SampleSize",
            "total_proposals": 3,
            "needs_review": 1,
            "invalid_quote": 1,
            "approved": 1,
            "acceptance_rate": pytest.approx(1 / 3),
        }


def test_xlsx_stdlib_export_parse_and_inline_str(tmp_path):
    assert "openpyxl" not in sys.modules
    db, project, revision, paper_id, doc_id, _, _ = _setup_included_paper(tmp_path, _all_eight_fields())
    with db:
        save_evidence(db, project, revision, paper_id, "Notes", "Pre-filled note", doc_id, 1, QUOTE, "alice")
        blob_a = export_extraction_workbook(db, project, revision)
        blob_b = export_extraction_workbook(db, project, revision)
        assert blob_a == blob_b  # Deterministic bytes
        assert "openpyxl" not in sys.modules

        parsed = parse_extraction_workbook(blob_a)
        protocol = get_protocol(db, revision)
        assert parsed["schema"]["protocol_hash"] == protocol["hash"]
        assert len(parsed["schema"]["fields"]) == 8
        assert len(parsed["rows"]) == 1
        row = parsed["rows"][0]
        assert row["paper_id"] == paper_id
        assert row["document_id"] == doc_id
        assert row["Notes"] == "Pre-filled note"
        assert row["Notes_page"] == 1
        assert row["Notes_quote"] == QUOTE
        assert row["Notes_reviewer"] == "alice"

    # Verify parser handles inlineStr + numeric cells without sharedStrings.xml
    inline_wb = _build_xlsx([
        ("Extraction", [["paper_id", "SampleSize"], ["p1", 42]]),
        ("Schema", [["key", "value"], ["protocol_hash", "abc"]]),
    ])
    with zipfile.ZipFile(io.BytesIO(inline_wb), "r") as zin:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zout:
            for item in zin.infolist():
                if item.filename == "xl/sharedStrings.xml":
                    continue
                if item.filename == "xl/worksheets/sheet1.xml":
                    xml = (
                        b'<?xml version="1.0" encoding="UTF-8"?>'
                        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                        b'<sheetData>'
                        b'<row r="1"><c r="A1" t="inlineStr"><is><t>paper_id</t></is></c>'
                        b'<c r="B1" t="inlineStr"><is><t>SampleSize</t></is></c></row>'
                        b'<row r="2"><c r="A2" t="inlineStr"><is><t>p1</t></is></c>'
                        b'<c r="B2"><v>42</v></c></row>'
                        b'</sheetData></worksheet>'
                    )
                    zout.writestr(item.filename, xml)
                elif item.filename == "xl/worksheets/sheet2.xml":
                    xml = (
                        b'<?xml version="1.0" encoding="UTF-8"?>'
                        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                        b'<sheetData>'
                        b'<row r="1"><c r="A1" t="inlineStr"><is><t>key</t></is></c>'
                        b'<c r="B1" t="inlineStr"><is><t>value</t></is></c></row>'
                        b'<row r="2"><c r="A2" t="inlineStr"><is><t>protocol_hash</t></is></c>'
                        b'<c r="B2" t="inlineStr"><is><t>abc</t></is></c></row>'
                        b'</sheetData></worksheet>'
                    )
                    zout.writestr(item.filename, xml)
                else:
                    zout.writestr(item.filename, zin.read(item.filename))
    parsed_inline = parse_extraction_workbook(buf.getvalue())
    assert parsed_inline["schema"] == {"protocol_hash": "abc"}
    assert parsed_inline["rows"] == [{"paper_id": "p1", "SampleSize": 42}]


def _build_edited_xlsx(protocol_hash: str, fields: list[dict], rows: list[dict]) -> bytes:
    field_names = [f["name"] for f in fields]
    headers = ["paper_id", "title", "document_id"]
    for name in field_names:
        headers.extend([name, f"{name}_page", f"{name}_quote", f"{name}_reviewer"])
    grid = [headers]
    for r in rows:
        grid.append([r.get(col, "") for col in headers])
    schema_grid = [
        ["key", "value"],
        ["protocol_hash", protocol_hash],
        ["fields", json.dumps(fields, ensure_ascii=False)],
    ]
    return _build_xlsx([("Extraction", grid), ("Schema", schema_grid)])


def test_import_extraction_workbook_end_to_end_and_readiness(tmp_path):
    db, project, revision, paper_id, doc_id, _, _ = _setup_included_paper(tmp_path, _all_eight_fields())
    with db:
        exported = export_extraction_workbook(db, project, revision)
        parsed = parse_extraction_workbook(exported)
        protocol_hash = parsed["schema"]["protocol_hash"]
        fields = parsed["schema"]["fields"]
        doc_sha = latest_document(db, paper_id)["sha256"]

        # Collaborator fills all 8 typed fields in Excel
        edited_row = dict(parsed["rows"][0])
        values = {
            "Notes": "Verified note",
            "Score": "0.8",
            "DatasetURL": "https://example.org/bench",
            "OpenSource": "yes",
            "SampleSize": 120,
            "PublishedDate": "2025-11-01",
            "StudyDesign": "RCT",
            "Modalities": "Text; Image",
        }
        for name, val in values.items():
            edited_row[name] = val
            edited_row[f"{name}_page"] = 1
            edited_row[f"{name}_quote"] = QUOTE
            edited_row[f"{name}_reviewer"] = "collab-bob"

        edited_blob = _build_edited_xlsx(protocol_hash, fields, [edited_row])
        contribution_id = import_extraction_workbook(db, project, revision, edited_blob, "collab-bob")
        # Idempotent on identical blob
        assert import_extraction_workbook(db, project, revision, edited_blob, "collab-bob") == contribution_id

        # Check source_runs + contribution_evidence provenance
        run_id = db.connection.execute(
            "SELECT source_run_id FROM contributions WHERE id=?", (contribution_id,)
        ).fetchone()[0]
        src_row = db.connection.execute(
            "SELECT status, scope, raw_sha256 FROM source_runs WHERE id=?", (run_id,)
        ).fetchone()
        assert src_row[0] == "complete" and src_row[1] == "official" and src_row[2]

        pending_ev = db.connection.execute(
            "SELECT id, field, document_sha256, status FROM contribution_evidence WHERE contribution_id=?",
            (contribution_id,),
        ).fetchall()
        assert len(pending_ev) == 8
        assert all(row[2] == doc_sha and row[3] == "pending" for row in pending_ev)

        # Human approval via accept_contribution_evidence
        accepted_ids = [accept_contribution_evidence(db, contribution_id, row[0]) for row in pending_ev]
        assert len(accepted_ids) == 8
        saved_fields = {item["field"]: item["value"] for item in evidence_for(db, paper_id, revision)}
        assert saved_fields["SampleSize"] == "120"
        assert saved_fields["OpenSource"] == "yes"
        assert saved_fields["Modalities"] == "Text; Image"

        # Complete V1 screening on remaining records, synthesis claim, and stage approvals
        for other in list_papers(db, project, revision):
            if other["id"] != paper_id:
                decide(db, project, revision, other["id"], "V1", "EXCLUDE", "Out of scope", other["title"], "lead-researcher")
        save_claim(db, project, revision, "RQ1", "QA supports heritage benchmarks.", [accepted_ids[0]], "lead-researcher")
        for stage in ("discovery", "v1", "v2", "evidence", "crosscheck", "quality", "synthesis"):
            record_review(db, project, revision, stage, "approved", "lead-researcher", "verified")
        snapshot = get_snapshot(db, create_snapshot(db, revision))
        report = readiness(snapshot["content"])
        assert report["problems"] == []
        assert report["ready"] is True


def test_import_extraction_workbook_rejections(tmp_path):
    db, project, revision, paper_id, doc_id, _, _ = _setup_included_paper(tmp_path, _all_eight_fields())
    with db:
        parsed = parse_extraction_workbook(export_extraction_workbook(db, project, revision))
        protocol_hash = parsed["schema"]["protocol_hash"]
        fields = parsed["schema"]["fields"]

        def make_row(**overrides):
            row = dict(parsed["rows"][0])
            row.update({
                "SampleSize": "42",
                "SampleSize_page": 1,
                "SampleSize_quote": QUOTE,
                "SampleSize_reviewer": "bob",
            })
            row.update(overrides)
            return row

        # 1. Bad protocol_hash
        bad_hash_blob = _build_edited_xlsx("deadbeef" * 8, fields, [make_row()])
        with pytest.raises(ValueError, match="hash"):
            import_extraction_workbook(db, project, revision, bad_hash_blob, "bob")

        # 2. Bad type (float in integer field)
        bad_type_blob = _build_edited_xlsx(protocol_hash, fields, [make_row(SampleSize="3.14")])
        with pytest.raises(ValueError):
            import_extraction_workbook(db, project, revision, bad_type_blob, "bob")

        # 3. Bad select_one option
        bad_opt_blob = _build_edited_xlsx(protocol_hash, fields, [
            make_row(StudyDesign="InvalidDesign", StudyDesign_page=1, StudyDesign_quote=QUOTE),
        ])
        with pytest.raises(ValueError):
            import_extraction_workbook(db, project, revision, bad_opt_blob, "bob")

        # 4. Missing / non-verbatim quote
        bad_quote_blob = _build_edited_xlsx(protocol_hash, fields, [make_row(SampleSize_quote="hallucinated quote")])
        with pytest.raises(ValueError, match="nguyên văn"):
            import_extraction_workbook(db, project, revision, bad_quote_blob, "bob")

        # 5. Stale document_id
        stale_doc_blob = _build_edited_xlsx(protocol_hash, fields, [make_row(document_id="stale-doc-id")])
        with pytest.raises(ValueError, match="document_id"):
            import_extraction_workbook(db, project, revision, stale_doc_blob, "bob")

        # 6. Stale after new PDF attached
        attach_pdf(db, project, paper_id, (FIXTURES / "source.pdf").read_bytes())
        old_doc_blob = _build_edited_xlsx(protocol_hash, fields, [make_row()])
        with pytest.raises(ValueError):
            import_extraction_workbook(db, project, revision, old_doc_blob, "bob")


def _replace_sheet1_xml(base_blob: bytes, sheet1_xml: bytes) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(base_blob), "r") as zin, zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename == "xl/worksheets/sheet1.xml":
                zout.writestr(item.filename, sheet1_xml)
            else:
                zout.writestr(item.filename, zin.read(item.filename))
    return buf.getvalue()


def test_xlsx_parser_rejects_oversized_refs_and_xml_bombs(monkeypatch):
    base = _build_xlsx([
        ("Extraction", [["paper_id"], ["p1"]]),
        ("Schema", [["key", "value"], ["protocol_hash", "abc"]]),
    ])

    # 1. Adversarial huge column reference <c r="ZZZZZZ1"> must fail cleanly without MemoryError
    huge_col_xml = (
        b'<?xml version="1.0" encoding="UTF-8"?>'
        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<sheetData><row r="1"><c r="ZZZZZZ1" t="inlineStr"><is><t>x</t></is></c></row></sheetData>'
        b'</worksheet>'
    )
    with pytest.raises(ValueError, match="16.384"):
        parse_extraction_workbook(_replace_sheet1_xml(base, huge_col_xml))

    # 2. Column just above OOXML XFD (16,384) -> XFE1 must be rejected; XFD1 succeeds
    xfe_xml = (
        b'<?xml version="1.0" encoding="UTF-8"?>'
        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<sheetData><row r="1"><c r="XFE1" t="inlineStr"><is><t>x</t></is></c></row></sheetData>'
        b'</worksheet>'
    )
    with pytest.raises(ValueError, match="16.384"):
        parse_extraction_workbook(_replace_sheet1_xml(base, xfe_xml))

    xfd_xml = (
        b'<?xml version="1.0" encoding="UTF-8"?>'
        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>paper_id</t></is></c>'
        b'<c r="XFD1" t="inlineStr"><is><t>last</t></is></c></row></sheetData>'
        b'</worksheet>'
    )
    assert parse_extraction_workbook(_replace_sheet1_xml(base, xfd_xml))["rows"] == []

    # 3. Row index above OOXML max (1,048,576) must be rejected
    huge_row_xml = (
        b'<?xml version="1.0" encoding="UTF-8"?>'
        b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<sheetData><row r="1048577"><c r="A1048577" t="inlineStr"><is><t>x</t></is></c></row></sheetData>'
        b'</worksheet>'
    )
    with pytest.raises(ValueError, match="1.048.576"):
        parse_extraction_workbook(_replace_sheet1_xml(base, huge_row_xml))

    # 4. Uncompressed member size guard rejects oversized XML parts before parsing
    from slr_engine.workflows.extraction import xlsx_io

    monkeypatch.setattr(xlsx_io, "_MAX_XML_BYTES", 100)
    with pytest.raises(ValueError, match="vượt quá giới hạn"):
        parse_extraction_workbook(base)
