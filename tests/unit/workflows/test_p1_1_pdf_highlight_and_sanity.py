"""Unit tests for P1-1 inline PDF coordinate highlighting, cropping, and sanity checks."""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image
import pymupdf
import pytest

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import (
    attach_pdf,
    crop_pdf_region,
    latest_document,
    pdf_sanity_checks,
    render_evidence_page,
    render_page_with_highlight,
)
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.search.discovery import import_records, list_papers


def _build_pdf_bytes(pages_text: list[str], *, width: float = 595.0, height: float = 842.0) -> bytes:
    with pymupdf.open() as doc:
        for text in pages_text:
            page = doc.new_page(width=width, height=height)
            page.insert_text((72, 72), text, fontsize=11)
        return doc.tobytes()


def _setup_paper_with_pdf(isolated_data_dir: Path, title: str, authors: str, pages_text: list[str]):
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does PDF coordinate verification work?",
        "sources": ["Synthetic A"],
        "search_string": "pdf verification",
        "inclusion": ["Include synthetic PDF studies"],
        "exclusion": ["Exclude unrelated"],
        "branches": [{"id": "B1", "description": "pdf"}, {"id": "B2", "description": "verification"}],
    }
    db = open_store(isolated_data_dir)
    project_id = create_project(db, "P1-1 PDF Project")
    revision = save_draft(db, project_id, content)
    approve_protocol(db, revision, "researcher")
    record = {
        "title": title,
        "abstract": "Synthetic abstract",
        "doi": "10.5555/p1.001",
        "year": "2025",
        "authors": authors,
    }
    import_records(db, project_id, revision, "Synthetic A", [record], raw=b"synthetic")
    paper_id = list_papers(db, project_id, revision)[0]["id"]
    pdf_bytes = _build_pdf_bytes(pages_text)
    document_id = attach_pdf(db, project_id, paper_id, pdf_bytes)
    return db, project_id, paper_id, document_id


def test_render_page_with_highlight_exact_and_fallbacks(isolated_data_dir):
    page1 = (
        "Museum Question Answering Benchmark\n"
        "Alice Smith, Bob Jones\n"
        "Recall was 0.85 on the\n"
        "synthetic benchmark.\n"
        "Another syn-\n"
        "thetic line here."
    )
    page2 = "Page two conclusion text."
    db, project_id, _, document_id = _setup_paper_with_pdf(
        isolated_data_dir,
        "Museum Question Answering Benchmark",
        "Alice Smith, Bob Jones",
        [page1, page2],
    )
    try:
        exact = render_page_with_highlight(
            db, project_id, document_id, 1, "Recall was 0.85 on the synthetic benchmark."
        )
        assert exact["png"].startswith(b"\x89PNG\r\n\x1a\n")
        assert exact["page"] == 1
        assert exact["page_count"] == 2
        assert exact["width"] == pytest.approx(595.0)
        assert exact["height"] == pytest.approx(842.0)
        assert len(exact["bboxes"]) >= 1
        for box in exact["bboxes"]:
            assert len(box) == 4
            assert 0.0 <= box[0] < box[2] <= 1.0
            assert 0.0 <= box[1] < box[3] <= 1.0

        with Image.open(io.BytesIO(exact["png"])) as img:
            assert img.format == "PNG"
            assert img.size[0] > 0 and img.size[1] > 0

        # Whitespace/newline mismatch fallback
        ws_fallback = render_page_with_highlight(
            db, project_id, document_id, 1, "Recall was 0.85   on\n\nthe   synthetic benchmark."
        )
        assert len(ws_fallback["bboxes"]) >= 1

        # Hyphenated line-break fallback
        hyphen_fallback = render_page_with_highlight(
            db, project_id, document_id, 1, "Another synthetic line here."
        )
        assert len(hyphen_fallback["bboxes"]) >= 2

        # Empty quote and missing quote return PNG with empty bboxes
        no_quote = render_page_with_highlight(db, project_id, document_id, 2, "")
        assert no_quote["png"].startswith(b"\x89PNG")
        assert no_quote["bboxes"] == []

        missing_quote = render_page_with_highlight(db, project_id, document_id, 2, "phrase absent from pdf")
        assert missing_quote["png"].startswith(b"\x89PNG")
        assert missing_quote["bboxes"] == []

        # Backward-compatible render_evidence_page returns PNG bytes
        legacy_png = render_evidence_page(db, project_id, document_id, 1, "Another synthetic line here.")
        assert legacy_png.startswith(b"\x89PNG")
    finally:
        db.connection.close()


def test_render_and_crop_reject_invalid_page_and_corrupted_sha256(isolated_data_dir):
    db, project_id, paper_id, document_id = _setup_paper_with_pdf(
        isolated_data_dir,
        "Integrity Test Paper",
        "Jane Doe",
        ["Integrity Test Paper\nJane Doe\nBody text."],
    )
    try:
        for bad_page in (0, 2, -1, True):
            with pytest.raises(ValueError):
                render_page_with_highlight(db, project_id, document_id, bad_page, "Body")
            with pytest.raises(ValueError):
                crop_pdf_region(db, project_id, document_id, bad_page, (0.1, 0.1, 0.5, 0.5))

        doc_info = latest_document(db, paper_id)
        Path(doc_info["path"]).write_bytes(b"%PDF-1.4\ncorrupted")

        with pytest.raises(ValueError):
            render_page_with_highlight(db, project_id, document_id, 1, "Body")
        with pytest.raises(ValueError):
            crop_pdf_region(db, project_id, document_id, 1, (0.1, 0.1, 0.5, 0.5))
    finally:
        db.connection.close()


def test_crop_pdf_region_dimensions_and_validation(isolated_data_dir):
    db, project_id, _, document_id = _setup_paper_with_pdf(
        isolated_data_dir,
        "Cropping Aspect Paper",
        "Alice Smith",
        ["Cropping Aspect Paper\nAlice Smith\nSome region content here."],
    )
    try:
        full = render_page_with_highlight(db, project_id, document_id, 1, "")
        with Image.open(io.BytesIO(full["png"])) as full_img:
            full_w, full_h = full_img.size

        cropped_bytes = crop_pdf_region(db, project_id, document_id, 1, (0.1, 0.2, 0.6, 0.45))
        assert cropped_bytes.startswith(b"\x89PNG\r\n\x1a\n")
        with Image.open(io.BytesIO(cropped_bytes)) as crop_img:
            assert crop_img.format == "PNG"
            crop_w, crop_h = crop_img.size
            assert crop_w == pytest.approx(full_w * 0.5, abs=3)
            assert crop_h == pytest.approx(full_h * 0.25, abs=3)

        for bad_box in (
            (-0.1, 0.1, 0.5, 0.5),
            (0.1, 0.1, 1.1, 0.5),
            (0.5, 0.1, 0.5, 0.5),
            (0.6, 0.1, 0.4, 0.5),
            (0.1, 0.7, 0.5, 0.3),
            (0.1, 0.1, 0.5),
            (0.1, 0.1, float("nan"), 0.5),
        ):
            with pytest.raises(ValueError):
                crop_pdf_region(db, project_id, document_id, 1, bad_box)  # type: ignore[arg-type]
    finally:
        db.connection.close()


def test_pdf_sanity_checks_matching_and_mismatched_metadata(isolated_data_dir):
    db, _, paper_ok, doc_ok = _setup_paper_with_pdf(
        isolated_data_dir,
        "Heritage Question-Answering: A Survey",
        "Smith, Alice; Jones, Bob",
        [
            "HEADER PAGE",
            "HERITAGE QUESTION ANSWERING\nA SURVEY\nBy Alice Smith and Bob Jones",
            "Page 3 body",
        ],
    )
    try:
        assert pdf_sanity_checks(db, paper_ok, doc_ok) == []
    finally:
        db.connection.close()

    # Mismatched title and author on first 2 pages (even if title appears on page 3)
    db2, _, paper_bad, doc_bad = _setup_paper_with_pdf(
        isolated_data_dir,
        "Quantum Error Correction",
        "Alice Smith",
        [
            "Completely Different Study Title",
            "Written by John Brown",
            "Quantum Error Correction mentioned on page 3 only",
        ],
    )
    try:
        warnings = pdf_sanity_checks(db2, paper_bad, doc_bad)
        assert warnings == ["title_not_in_pdf", "author_not_in_pdf"]
    finally:
        db2.connection.close()

    # Author sharing only first name ("Alice Brown" vs "Alice Smith") still triggers author_not_in_pdf
    db3, _, paper_first_only, doc_first_only = _setup_paper_with_pdf(
        isolated_data_dir,
        "Museum Retrieval Study",
        "Alice Smith",
        ["Museum Retrieval Study\nAlice Brown"],
    )
    try:
        assert pdf_sanity_checks(db3, paper_first_only, doc_first_only) == ["author_not_in_pdf"]
    finally:
        db3.connection.close()
