"""Unit tests for P0-5 graphical PRISMA 2020 SVG and filtered RIS/BibTeX export."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

import bibtexparser
import rispy

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.exporting import export_snapshot
from slr_engine.workflows.reporting.prisma_svg import (
    records_to_bibtex,
    records_to_ris,
    render_prisma_svg,
)
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers, parse_import

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "slr"
QUOTE = "Recall was 0.8 on the synthetic benchmark."


def _sample_prisma(*, with_team: bool = True) -> dict:
    team = (
        {
            "by_member": {"Alice & Bob": 4, "Carol": 3},
            "by_source_before_team_dedup": {"OpenAlex": 5, "snowball": 2},
            "snowball_before_team_dedup": 2,
            "sum_before_team_dedup": 7,
            "unique_across_imported_members": 5,
            "duplicates_between_imported_members": 2,
        }
        if with_team
        else {
            "by_member": {},
            "by_source_before_team_dedup": {},
            "snowball_before_team_dedup": 0,
            "sum_before_team_dedup": 0,
            "unique_across_imported_members": 0,
            "duplicates_between_imported_members": 0,
        }
    )
    return {
        "main": {
            "identified": 120,
            "unusable_before_v1": 5,
            "after_dedup": 95,
            "v1_excluded": 70,
            "v1_pending": 0,
            "v2_eligible": 25,
            "v2_unavailable": 3,
            "v2_excluded": 10,
            "v2_included": 12,
            "v2_fulltext_read": 22,
            "v2_pending": 0,
        },
        "snowball": {
            "identified": 18,
            "unusable_before_v1": 1,
            "after_dedup": 14,
            "v1_excluded": 9,
            "v1_pending": 0,
            "v2_eligible": 5,
            "v2_unavailable": 1,
            "v2_excluded": 2,
            "v2_included": 2,
            "v2_fulltext_read": 4,
            "v2_pending": 0,
        },
        "included_total": 14,
        "team": team,
    }


def test_render_prisma_svg_xml_escaping_and_counts():
    prisma = _sample_prisma(with_team=True)
    xss_title = '<script>alert("xss")</script> & "PRISMA"'
    svg_a = render_prisma_svg(prisma, title=xss_title)
    svg_b = render_prisma_svg(prisma, title=xss_title)

    assert svg_a == svg_b
    assert 'viewBox="0 0 960 640"' in svg_a
    svg_without_ns = svg_a.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert "http://" not in svg_without_ns and "https://" not in svg_without_ns
    assert "<script>" not in svg_a
    assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt; &amp; &quot;PRISMA&quot;" in svg_a

    root = ET.fromstring(svg_a)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    all_text = "\n".join(node.text for node in root.iter() if node.text)

    for expected in (
        "n = 120",
        "Unusable pre-V1: n = 5",
        "After dedup: n = 95",
        "n = 70",
        "n = 25",
        "n = 3",
        "n = 10",
        "V2 included: n = 12",
        "n = 18",
        "n = 14",
        "n = 9",
        "n = 5",
        "n = 1",
        "n = 2",
        "V2 included: n = 2",
        "included_total = 14",
        "Unique across imported members: 5",
        "Duplicates between members: 2",
        "Sum before dedup: 7",
        "Snowball before team dedup: 2",
        "Alice & Bob: 4, Carol: 3",
    ):
        assert expected in all_text

    solo_svg = render_prisma_svg(_sample_prisma(with_team=False))
    ET.fromstring(solo_svg)
    assert "Team Deduplication Summary" not in solo_svg


def test_records_to_ris_and_bibtex_roundtrip_and_determinism():
    rows = [
        {
            "paper_id": "p-1",
            "record_id": "rec-1",
            "database": "OpenAlex",
            "title": "Heritage {QA} & Benchmarks",
            "authors": "Nguyễn, Văn A.; Jane Smith",
            "year": "2024",
            "doi": "10.5555/slr.101",
            "abstract": "Line one\nLine two",
            "venue": "Journal of Heritage AI",
            "url": "https://doi.org/10.5555/slr.101",
        },
        {
            "paper_id": "p-2",
            "record_id": "rec-2",
            "database": "Synthetic",
            "title": "Unbalanced {brace title",
            "authors": "Nguyễn, Văn A.; Bob Lee",
            "year": "2024",
            "doi": "10.5555/slr.102",
            "abstract": "Closing } brace test",
            "venue": "Conf Proc",
            "url": "",
        },
    ]

    ris_a = records_to_ris(rows)
    ris_b = records_to_ris(rows)
    assert ris_a == ris_b
    parsed_ris = rispy.loads(ris_a.decode("utf-8"))
    assert len(parsed_ris) == 2
    assert parsed_ris[0]["title"] == "Heritage {QA} & Benchmarks"
    assert parsed_ris[0]["authors"] == ["Nguyễn, Văn A.", "Jane Smith"]
    assert parsed_ris[0]["doi"] == "10.5555/slr.101"
    assert parsed_ris[1]["title"] == "Unbalanced {brace title"

    bib_a = records_to_bibtex(rows)
    bib_b = records_to_bibtex(rows)
    assert bib_a == bib_b
    parsed_bib = bibtexparser.parse_string(bib_a.decode("utf-8"))
    assert not parsed_bib.failed_blocks
    assert len(parsed_bib.entries) == 2
    keys = [entry.key for entry in parsed_bib.entries]
    assert len(set(keys)) == 2
    assert keys[0] == "nguyen2024"
    assert keys[1] == "nguyen2024_2"
    assert parsed_bib.entries[0].fields_dict["doi"].value == "10.5555/slr.101"

    assert records_to_ris([]) == b""
    assert records_to_bibtex([]) == b""


def test_export_snapshot_includes_prisma_svg_and_filtered_ris_bib(isolated_data_dir):
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does question answering support heritage?",
        "sources": ["Synthetic A"],
        "search_string": "heritage QA",
        "inclusion": ["Heritage study"],
        "exclusion": ["Agriculture"],
        "branches": [{"id": "B1", "description": "heritage QA"}],
    }
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P0-5 Export Test")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "researcher")

        raw = (FIXTURES / "records.csv").read_bytes()
        import_records(db, project, revision, "Synthetic A", parse_import(raw, "csv"), raw=raw, query="heritage QA")
        papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}

        inc_id = papers["Museum question answering"]
        exc_id = papers["Agricultural machinery"]
        pdf_bytes = (FIXTURES / "source.pdf").read_bytes()

        decide(db, project, revision, inc_id, "V1", "INCLUDE", "Relevant", "Heritage question answering", "researcher")
        attach_pdf(db, project, inc_id, pdf_bytes)
        decide(db, project, revision, inc_id, "V2", "INCLUDE", "Included", QUOTE, "researcher", page=1)

        decide(db, project, revision, exc_id, "V1", "INCLUDE", "Check fulltext", "tractors", "researcher")
        attach_pdf(db, project, exc_id, pdf_bytes)
        decide(db, project, revision, exc_id, "V2", "EXCLUDE", "Out of scope", QUOTE, "researcher", page=1)

        snapshot_id = create_snapshot(db, revision)
        first = export_snapshot(db, snapshot_id, "draft")
        second = export_snapshot(db, snapshot_id, "draft")

    with zipfile.ZipFile(io.BytesIO(first)) as z1, zipfile.ZipFile(io.BytesIO(second)) as z2:
        names = set(z1.namelist())
        assert {"prisma-flow.svg", "03_final_included.ris", "03_final_included.bib"}.issubset(names)
        assert names == set(z2.namelist())

        for target in ("prisma-flow.svg", "03_final_included.ris", "03_final_included.bib"):
            assert z1.read(target) == z2.read(target)

        manifest = json.loads(z1.read("manifest.json").decode("utf-8"))
        for target in ("prisma-flow.svg", "03_final_included.ris", "03_final_included.bib"):
            assert manifest["files"][target] == hashlib.sha256(z1.read(target)).hexdigest()

        csv_rows = list(csv.DictReader(io.StringIO(z1.read("03_final_included.csv").decode("utf-8-sig"))))
        ris_rows = rispy.loads(z1.read("03_final_included.ris").decode("utf-8"))
        bib_lib = bibtexparser.parse_string(z1.read("03_final_included.bib").decode("utf-8"))

        assert len(csv_rows) == 1
        assert csv_rows[0]["title"] == "Museum question answering"
        assert len(ris_rows) == len(csv_rows) == 1
        assert ris_rows[0]["title"] == "Museum question answering"
        assert not bib_lib.failed_blocks
        assert len(bib_lib.entries) == len(csv_rows) == 1
        assert bib_lib.entries[0].fields_dict["title"].value == "Museum question answering"

        svg_root = ET.fromstring(z1.read("prisma-flow.svg").decode("utf-8"))
        assert svg_root.tag == "{http://www.w3.org/2000/svg}svg"
