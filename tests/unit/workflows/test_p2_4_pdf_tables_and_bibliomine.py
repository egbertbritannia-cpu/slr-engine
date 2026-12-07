"""Unit tests for P2-4 local PDF table extraction and SCR-06 Bibliomine."""

from __future__ import annotations

from pathlib import Path

import pymupdf
import pytest

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import (
    attach_pdf,
    extract_all_tables,
    extract_page_tables,
    latest_document,
    mine_pdf_references,
)
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.search.snowball import approve_seed, mine_seed_references_to_candidates


def _build_table_and_refs_pdf(path: Path | None = None) -> bytes:
    with pymupdf.open() as doc:
        p1 = doc.new_page(width=595, height=842)
        p1.insert_text((72, 50), "Automated Systematic Review Benchmark\nAlice Smith", fontsize=11)
        shape = p1.new_shape()
        x0, y0, x1, y1 = 72, 90, 472, 210
        shape.draw_rect(pymupdf.Rect(x0, y0, x1, y1))
        shape.draw_line((72, 130), (472, 130))
        shape.draw_line((72, 170), (472, 170))
        shape.draw_line((272, 90), (272, 210))
        shape.finish(color=(0, 0, 0), width=1)
        shape.commit()
        p1.insert_text((82, 115), "Method", fontsize=10)
        p1.insert_text((282, 115), "Recall", fontsize=10)
        p1.insert_text((82, 155), "ELAS Hybrid", fontsize=10)
        p1.insert_text((282, 155), "0.95", fontsize=10)
        p1.insert_text((82, 195), "BM25 Baseline", fontsize=10)
        p1.insert_text((282, 195), "0.82", fontsize=10)

        p2 = doc.new_page(width=595, height=842)
        p2.insert_text(
            (72, 72),
            (
                "Discussion\n"
                "Table 1 reports recall on the synthetic benchmark.\n\n"
                "References\n"
                "[1] Doe, J., & Roe, K. (2022). Existing DOI Match Study.\n"
                "Journal of Testing, 10(2), 1-9. https://doi.org/10.5555/existing.doi.1.\n"
                "2. Lee, M. \"Existing Title Match Without DOI!\" "
                "Proceedings of Workshops, 2021, pp. 12-20.\n"
                "[3] Patel, R. (2024). Novel Candidate Paper for Snow-\n"
                "balling Review. AI Medicine, 5, 44-50. (doi:10.1234/novel.2024.99).\n"
            ),
            fontsize=10,
        )
        data = doc.tobytes()
        if path is not None:
            path.write_bytes(data)
        return data


def test_extract_page_tables_and_extract_all_tables_integrity(isolated_data_dir, tmp_path):
    pdf_path = tmp_path / "synthetic_tables.pdf"
    pdf_bytes = _build_table_and_refs_pdf(pdf_path)

    page1_tables = extract_page_tables(pdf_path, 1)
    assert len(page1_tables) == 1
    table = page1_tables[0]
    assert len(table["bbox"]) == 4
    assert table["bbox"][0] < table["bbox"][2]
    assert table["bbox"][1] < table["bbox"][3]
    assert table["rows"] == [
        ["Method", "Recall"],
        ["ELAS Hybrid", "0.95"],
        ["BM25 Baseline", "0.82"],
    ]
    assert "|Method|Recall|" in table["markdown"].replace(" ", "")
    assert "ELAS Hybrid" in table["markdown"]

    assert extract_page_tables(str(pdf_path), 2) == []

    for bad_page in (0, -1, True, 3):
        with pytest.raises(ValueError):
            extract_page_tables(pdf_path, bad_page)

    with open_store(isolated_data_dir) as db:
        project_id = create_project(db, "P2-4 Table Project")
        revision = save_draft(
            db,
            project_id,
            {
                "profile": "Tùy chỉnh",
                "rq": "How do local PDF tables extract?",
                "sources": ["Synthetic A"],
                "search_string": "tables",
                "inclusion": ["Include"],
                "exclusion": ["Exclude"],
                "branches": [{"id": "B1", "description": "tables"}, {"id": "B2", "description": "pdf"}],
            },
        )
        approve_protocol(db, revision, "researcher")
        import_records(
            db,
            project_id,
            revision,
            "Synthetic A",
            [{"title": "Automated Systematic Review Benchmark", "abstract": "Test", "doi": "10.5555/seed.1", "year": "2024", "authors": "Alice Smith"}],
            raw=b"seed",
        )
        paper_id = list_papers(db, project_id, revision)[0]["id"]
        document_id = attach_pdf(db, project_id, paper_id, pdf_bytes)

        all_tables = extract_all_tables(db, project_id, document_id)
        assert list(all_tables.keys()) == [1]
        assert all_tables[1][0]["rows"] == table["rows"]

        with pytest.raises(ValueError):
            extract_all_tables(db, "wrong-project", document_id)

        stored_path = Path(latest_document(db, paper_id)["path"])
        stored_path.write_bytes(b"%PDF-1.4\ntampered")
        with pytest.raises(ValueError):
            extract_all_tables(db, project_id, document_id)


def test_mine_pdf_references_formats_and_edge_cases():
    assert mine_pdf_references([]) == []
    assert mine_pdf_references(["Introduction\nOnly body text here."]) == []

    pages = [
        "Table of Contents\n1. Introduction .... 1\nReferences .... 3\n",
        "1. Introduction\nMain text on page 2.\n",
        (
            "Bibliography\n"
            "[1] Smith, A., & Jones, B. (2022). Deep learning for sys-\n"
            "tematic reviews. Journal of Medical AI, 14(2), 100-112. "
            "https://doi.org/10.1000/jmai.2022.001.\n"
            "• Brown, C., & Lee, D. (2020). Active Learning Screening. "
            "Bioinformatics, 36(4), 1200-1208. doi: 10.1093/bioinformatics/btaa001;\n"
        ),
        (
            "Bibliography\n"
            "Garcia, E., & Wang, L. (2019). Heritage Metadata Linking. "
            "Digital Humanities, 8(1), 5-19. (10.1002/(SICI)1097-0258(1999)).\n"
            "Appendix A\n"
            "1. Supplementary questionnaire item not a reference.\n"
        ),
    ]
    mined = mine_pdf_references(pages)
    assert len(mined) == 3

    assert mined[0]["doi"] == "10.1000/jmai.2022.001"
    assert mined[0]["year"] == "2022"
    assert "Deep learning for systematic reviews" in mined[0]["title"]
    assert "systematic reviews" in mined[0]["raw"]

    assert mined[1]["doi"] == "10.1093/bioinformatics/btaa001"
    assert mined[1]["year"] == "2020"
    assert "Active Learning Screening" in mined[1]["title"]

    assert mined[2]["doi"] == "10.1002/(sici)1097-0258(1999)"
    assert mined[2]["year"] == "2019"
    assert "Heritage Metadata Linking" in mined[2]["title"]


def test_mine_seed_references_to_candidates_flags_existing_without_auto_import(isolated_data_dir):
    pdf_bytes = _build_table_and_refs_pdf()
    with open_store(isolated_data_dir) as db:
        project_id = create_project(db, "P2-4 Bibliomine Project")
        revision = save_draft(
            db,
            project_id,
            {
                "profile": "Tùy chỉnh",
                "rq": "How does citation reference mining behave?",
                "sources": ["Synthetic A"],
                "search_string": "bibliomine",
                "inclusion": ["Include"],
                "exclusion": ["Exclude"],
                "branches": [{"id": "B1", "description": "seed"}, {"id": "B2", "description": "citations"}],
            },
        )
        approve_protocol(db, revision, "researcher")
        import_records(
            db,
            project_id,
            revision,
            "Synthetic A",
            [
                {
                    "title": "Automated Systematic Review Benchmark",
                    "abstract": "Seed abstract",
                    "doi": "10.5555/seed.primary",
                    "year": "2025",
                    "authors": "Alice Smith",
                },
                {
                    "title": "Unrelated Title In Project",
                    "abstract": "Has matching DOI only",
                    "doi": "https://doi.org/10.5555/EXISTING.DOI.1",
                    "year": "2022",
                    "authors": "John Doe",
                },
                {
                    "title": "Existing Title Match Without DOI",
                    "abstract": "Has matching normalized title without DOI",
                    "doi": "",
                    "year": "2021",
                    "authors": "M. Lee",
                },
            ],
            raw=b"initial-records",
        )
        seed_paper_id = next(
            p["id"]
            for p in list_papers(db, project_id, revision)
            if p["title"] == "Automated Systematic Review Benchmark"
        )
        decide(db, project_id, revision, seed_paper_id, "V1", "INCLUDE", "Relevant", "Seed abstract", "researcher")
        attach_pdf(db, project_id, seed_paper_id, pdf_bytes)
        decide(
            db,
            project_id,
            revision,
            seed_paper_id,
            "V2",
            "INCLUDE",
            "Full text matches",
            "Table 1 reports recall on the synthetic benchmark.",
            "researcher",
            page=2,
            near_rq=["P", "I", "O"],
        )
        seed_id = approve_seed(db, project_id, revision, seed_paper_id, "researcher", ["P", "I", "O"], 15)

        before_counts = {
            table: db.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("papers", "source_runs", "snowball_runs", "screening_decisions")
        }

        candidates = mine_seed_references_to_candidates(db, seed_id)
        assert len(candidates) == 3

        by_doi_or_title = {c["title"]: c for c in candidates}
        assert by_doi_or_title["Existing DOI Match Study"]["doi"] == "10.5555/existing.doi.1"
        assert by_doi_or_title["Existing DOI Match Study"]["already_in_project"] is True

        assert by_doi_or_title["Existing Title Match Without DOI!"]["doi"] is None
        assert by_doi_or_title["Existing Title Match Without DOI!"]["year"] == "2021"
        assert by_doi_or_title["Existing Title Match Without DOI!"]["already_in_project"] is True

        novel = by_doi_or_title["Novel Candidate Paper for Snowballing Review"]
        assert novel["doi"] == "10.1234/novel.2024.99"
        assert novel["year"] == "2024"
        assert novel["already_in_project"] is False
        assert novel["seed_id"] == seed_id
        assert novel["seed_paper_id"] == seed_paper_id

        after_counts = {
            table: db.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("papers", "source_runs", "snowball_runs", "screening_decisions")
        }
        assert after_counts == before_counts

        with pytest.raises(ValueError):
            mine_seed_references_to_candidates(db, "missing-seed-id")
