"""Unit and offline Playwright E2E tests for Milestone M11 (P1 UI workflows)."""

from __future__ import annotations

import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

import pymupdf
import pytest
from playwright.sync_api import expect

from slr_engine.core.store import create_project, open_store
from slr_engine.ui.protocol_inputs import build_picoc_boolean_query, format_fields, parse_fields
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.xlsx_io import parse_extraction_workbook
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.boolean_ast import lint_boolean_query, parse_boolean_query
from slr_engine.workflows.search.discovery import import_records, list_papers
from tests.support.processes import available_port, start_test_app


def test_parse_fields_typed_and_vocabulary_syntax() -> None:
    raw = "\n".join([
        "Notes:text",
        "Effect:number",
        "Repo:url",
        "PeerReviewed:boolean",
        "SampleSize:integer",
        "PublishedOn:date",
        "StudyDesign:select_one|RCT;Cohort;Case-Control",
        "Outcomes:select_many|Accuracy;Latency;F1",
    ])
    parsed = parse_fields(raw)
    assert parsed == [
        {"name": "Notes", "type": "text"},
        {"name": "Effect", "type": "number"},
        {"name": "Repo", "type": "url"},
        {"name": "PeerReviewed", "type": "boolean"},
        {"name": "SampleSize", "type": "integer"},
        {"name": "PublishedOn", "type": "date"},
        {"name": "StudyDesign", "type": "select_one", "options": ["RCT", "Cohort", "Case-Control"]},
        {"name": "Outcomes", "type": "select_many", "options": ["Accuracy", "Latency", "F1"]},
    ]
    assert parse_fields(format_fields(parsed)) == parsed

    for bad in (
        "NoType",
        ":text",
        "Bad:unknown",
        "Choice:select_one",
        "Choice:select_one|",
        "Choice:select_one|A;;B",
        "Choice:select_many|A;A",
        "Plain:text|A;B",
    ):
        with pytest.raises(ValueError):
            parse_fields(bad)


def test_build_picoc_boolean_query_parses_and_lints_cleanly() -> None:
    rows = [
        {"element": "P", "keywords": "heritage", "synonyms": "cultural heritage; museum"},
        {"element": "I", "keywords": "retrieval augmented", "synonyms": "RAG"},
        {"element": "C", "keywords": "", "synonyms": ""},
        {"element": "O", "keywords": "recall", "synonyms": "OR"},
    ]
    query = build_picoc_boolean_query(rows)
    assert query == '(heritage OR "cultural heritage" OR museum) AND ("retrieval augmented" OR RAG) AND (recall OR "OR")'
    ast = parse_boolean_query(query)
    assert ast is not None
    assert lint_boolean_query(query) == []
    assert build_picoc_boolean_query([]) == ""


def test_p1_scr02_picoc_linter_and_scr03_adapters_enw_diff_bulk_confirm(
    page, isolated_data_dir, fake_services
) -> None:
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does retrieval help heritage archives?",
        "pico": {"P": "heritage", "I": "retrieval", "C": "bm25", "O": "recall"},
        "sources": ["OpenAlex", "PubMed"],
        "search_string": "heritage AND retrieval",
        "inclusion": ["benchmark evaluation"],
        "exclusion": ["survey only"],
        "branches": [{"id": "B1", "description": "benchmark evaluation"}],
    }
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P1 SCR-02/03 E2E")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "lead-reviewer")
        import_records(
            db,
            project,
            revision,
            "OpenAlex",
            [
                {
                    "title": "Heritage Retrieval <script>alert(1)</script> Alpha",
                    "abstract": "Baseline heritage retrieval study with 100 archives.",
                    "doi": "10.5555/vh.1",
                    "year": 2025,
                    "authors": "Ada Lovelace",
                },
                {
                    "title": "Heritage Retrieval <script>alert(1)</script> Alpha",
                    "abstract": "Updated heritage retrieval study with 200 archives.",
                    "doi": "10.5555/vh.2",
                    "year": 2025,
                    "authors": "Ada Lovelace",
                },
                {
                    "title": "Museum Benchmark Evaluation Study",
                    "abstract": "Museum retrieval evaluation.",
                    "doi": "10.5555/same.1",
                    "year": 2025,
                    "authors": "Grace Hopper",
                },
                {
                    "title": "Museum Benchmark Evaluation Studies",
                    "abstract": "Museum retrieval evaluation extended.",
                    "doi": "10.5555/same.2",
                    "year": 2025,
                    "authors": "Grace Hopper",
                },
            ],
            raw=b"p1-scr03-seed",
        )
        # Promote first pair to very_high confidence (>=0.95) for bulk confirmation
        # and keep second pair open (<0.95) for diff inspection.
        candidates = db.connection.execute(
            "SELECT id, paper_a, paper_b FROM dedup_candidates WHERE project_id=? ORDER BY rowid",
            (project,),
        ).fetchall()
        assert len(candidates) >= 2
        with db.connection:
            db.connection.execute(
                "UPDATE dedup_candidates SET confidence_score=0.98, confidence_tier='very_high' WHERE id=?",
                (candidates[0][0],),
            )
            db.connection.execute(
                "UPDATE dedup_candidates SET confidence_score=0.88, confidence_tier='high' WHERE id=?",
                (candidates[1][0],),
            )

    app = start_test_app(
        isolated_data_dir,
        available_port(),
        {"SLR_OLLAMA_BASE_URL": fake_services.url, "SLR_OPENALEX_BASE_URL": fake_services.url},
    )
    external_requests: list[str] = []
    dialogs: list[str] = []
    page.on(
        "request",
        lambda req: external_requests.append(req.url)
        if req.url.startswith(("http:", "https:")) and urlparse(req.url).hostname not in ("127.0.0.1", "localhost")
        else None,
    )
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))

    try:
        page.goto(app.url, wait_until="domcontentloaded")
        nav = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
        expect(nav).to_be_visible(timeout=45000)

        # SCR-02: PICOC builder + live Boolean linter + multi-platform translation preview
        nav.get_by_role("button", name="Protocol", exact=True).click()
        expect(page.get_by_role("heading", name="Tạo protocol", exact=True)).to_be_visible(timeout=30000)
        page.get_by_text("Trình tạo truy vấn P/I/C/O/C (Parsifal)", exact=True).click()
        page.get_by_label("P — Đối tượng / Quần thể (Từ khóa)", exact=True).fill("heritage")
        page.get_by_label("P — Đối tượng / Quần thể (Từ đồng nghĩa)", exact=True).fill("cultural heritage; museum")
        page.get_by_label("I — Can thiệp / Phương pháp (Từ khóa)", exact=True).fill("retrieval")
        page.get_by_role("button", name="Đưa chuỗi P/I/C/O/C vào biểu mẫu", exact=True).click()

        expected_built = '(heritage OR "cultural heritage" OR museum) AND retrieval'
        expect(page.get_by_label("Chuỗi tìm kiếm", exact=True)).to_have_value(expected_built, timeout=15000)

        page.get_by_text("Kiểm tra & dịch chuỗi tìm kiếm Boolean", exact=True).click()
        preview_box = page.get_by_label("Chuỗi Boolean cần kiểm tra và dịch", exact=True)
        expect(preview_box).to_have_value(expected_built, timeout=15000)
        expect(page.get_by_text("Chuỗi tìm kiếm Boolean hợp lệ, không có cảnh báo.", exact=True)).to_be_visible()
        for platform in ("OpenAlex:", "Semantic Scholar:", "PubMed:", "Scopus:", "Web of Science:", "EuropePMC:", "ClinicalTrials.gov:"):
            expect(page.get_by_text(platform, exact=False).first).to_be_visible()

        preview_box.fill("heritage AND retrieval OR survey")
        preview_box.press("Enter")
        expect(page.get_by_text("[mixed_operators_without_parens]", exact=False)).to_be_visible(timeout=15000)

        # SCR-03: PubMed/EuropePMC/CT.gov adapters, .enw import, XSS-safe word diff, bulk very-high confirm
        nav.get_by_role("button", name="Tìm và nhập bài", exact=True).click()
        expect(page.get_by_role("heading", name="Tìm trên OpenAlex", exact=True)).to_be_visible(timeout=30000)

        for expander_name in ("Tìm trên PubMed", "Tìm trên EuropePMC", "Tìm trên ClinicalTrials.gov"):
            expect(page.get_by_text(expander_name, exact=True)).to_be_visible()

        page.get_by_text("Tìm trên PubMed", exact=True).click()
        page.get_by_role("button", name="Bắt đầu tìm trên PubMed", exact=True).click()
        deadline = time.monotonic() + 15
        pubmed_batch = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                pubmed_batch = db.connection.execute(
                    "SELECT source, executed_query FROM search_batches WHERE source='PubMed'"
                ).fetchone()
            if pubmed_batch:
                break
            time.sleep(0.1)
        assert pubmed_batch == ("PubMed", "heritage AND retrieval")

        # Word-level diff renders safely without executing XSS payload
        expect(page.locator(".mac-word-diff del").first).to_be_visible(timeout=15000)
        expect(page.locator(".mac-word-diff ins").first).to_be_visible(timeout=15000)
        assert not dialogs
        assert page.locator("script").evaluate_all(
            "nodes => nodes.some(node => node.textContent.includes('alert(1)'))"
        ) is False

        # Bulk confirm very-high-confidence candidates using distinct reviewer label
        page.get_by_label("Người duyệt gộp tự động (Very-High-Confidence)", exact=True).fill("dedup-lead")
        page.get_by_role("button", name="Confirm All Very-High-Confidence Candidates", exact=True).click()
        deadline = time.monotonic() + 15
        vh_status = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                vh_status = db.connection.execute(
                    "SELECT status, resolution, resolved_by FROM dedup_candidates WHERE id=?",
                    (candidates[0][0],),
                ).fetchone()
            if vh_status and vh_status[0] == "resolved":
                break
            time.sleep(0.1)
        assert vh_status == ("resolved", "keep_a", "dedup-lead")

        # Import .enw file
        enw_file = isolated_data_dir / "sample.enw"
        enw_file.write_text(
            "%0 Journal Article\n%T EndNote Imported Benchmark\n%A Alan Turing\n%D 2025\n%X Synthetic ENW abstract.\n%R 10.5555/enw.1\n",
            encoding="utf-8",
        )
        page.get_by_label("Truy vấn đã sử dụng", exact=True).fill("enw test query")
        page.locator('input[type="file"]').set_input_files(str(enw_file))
        page.get_by_role("button", name="Nhập bản ghi", exact=True).click()
        expect(page.get_by_text("Đã nhận 1 bản ghi", exact=False)).to_be_visible(timeout=15000)

        assert not external_requests
        assert page.locator('[data-testid="stException"]').count() == 0
    finally:
        app.close()


def test_p1_scr05_scr07_scr09_scr13_pdf_typed_fields_xlsx_and_rob(
    page, isolated_data_dir, fake_services, tmp_path
) -> None:
    page1_text = "Synthetic Multi-Page PDF Study\nPage 1 intro text."
    page2_text = "Page 2 target quote: 42 participants."
    content = {
        "profile": "Tùy chỉnh",
        "rq": "What is the sample size and design?",
        "pico": {"P": "archives", "I": "llm", "C": "baseline", "O": "accuracy"},
        "sources": ["synthetic"],
        "search_string": "archives",
        "inclusion": ["empirical"],
        "exclusion": ["opinion"],
        "branches": [{"id": "B1", "description": "empirical"}],
        "evidence_fields": [
            {"name": "Notes", "type": "text"},
            {"name": "PeerReviewed", "type": "boolean"},
            {"name": "SampleSize", "type": "integer"},
            {"name": "StudyDesign", "type": "select_one", "options": ["RCT", "Cohort"]},
            {"name": "Outcomes", "type": "select_many", "options": ["Accuracy", "Latency"]},
        ],
        "quality_gates": {
            "min_papers": 0,
            "tool_ratio": 0.0,
            "numeric_ratio": 0.0,
            "limitations_ratio": 0.0,
            "require_metric": False,
        },
        "crosscheck": {"v1_ratio": 0.0, "evidence_ratio": 0.0, "evidence_min_papers": 0, "max_cell_disagreement": 1.0},
        "synthesis": {"require_counter_search": False},
    }
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((40, 60), page1_text)
        pdf.new_page().insert_text((40, 60), page2_text)
        pdf_bytes = pdf.tobytes()

    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P1 SCR-05/07/09/13 E2E")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "lead-reviewer")
        import_records(
            db,
            project,
            revision,
            "synthetic",
            [
                {
                    "title": "Synthetic Multi-Page PDF Study",
                    "abstract": "Empirical study.",
                    "doi": "10.5555/mp.1",
                    "year": 2025,
                    "authors": "MissingSurname Author",
                }
            ],
            raw=b"p1-pdf-seed",
        )
        paper_id = list_papers(db, project, revision)[0]["id"]
        decide(db, project, revision, paper_id, "V1", "INCLUDE", "Matches", "Empirical", "lead-reviewer")
        doc_id = attach_pdf(db, project, paper_id, pdf_bytes)
        v2_seed_id = decide(db, project, revision, paper_id, "V2", "INCLUDE", "Initial V2", page2_text, "lead-reviewer", page=2)
        # Seed a completed extraction proposal row to verify field_acceptance_telemetry display
        with db.connection:
            db.connection.execute(
                """INSERT INTO evidence_extraction_runs
                   (id,project_id,protocol_id,paper_id,document_id,document_sha256,model,model_digest,prompt_hash,task_keys,status,created_at,ollama_version,basis_v2_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                ("ex-run-1", project, revision, paper_id, doc_id, "sha", "qwen3.5:4b", "dig", "ph", "[]", "completed", "2026-12-07T00:00:00Z", "runtime", v2_seed_id),
            )
            db.connection.execute(
                """INSERT INTO evidence_proposals
                   (id,run_id,task_key,field,value,page,quote,status,details,created_at,bbox_json)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                ("prop-1", "ex-run-1", "2:0", "SampleSize", "42", 2, page2_text, "needs_review", "{}", "2026-12-07T00:00:00Z", None),
            )

    app = start_test_app(
        isolated_data_dir,
        available_port(),
        {"SLR_OLLAMA_BASE_URL": fake_services.url, "SLR_OPENALEX_BASE_URL": fake_services.url},
    )
    external_requests: list[str] = []
    page.on(
        "request",
        lambda req: external_requests.append(req.url)
        if req.url.startswith(("http:", "https:")) and urlparse(req.url).hostname not in ("127.0.0.1", "localhost")
        else None,
    )

    try:
        page.goto(app.url, wait_until="domcontentloaded")
        nav = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
        expect(nav).to_be_visible(timeout=45000)

        # SCR-05: Split-pane PDF viewer, sanity check warning, Prev/Next, Crop, V2 decision + Jump to PDF Quote
        nav.get_by_role("button", name="Toàn văn V2", exact=True).click()
        expect(page.get_by_role("heading", name="Toàn văn", exact=True).first).to_be_visible(timeout=30000)
        expect(page.locator('input[type="file"]')).to_have_count(1, timeout=30000)
        expect(page.get_by_text("author_not_in_pdf", exact=False)).to_be_visible(timeout=15000)
        expect(page.get_by_text("Trang 1 / 2", exact=True)).to_be_visible()

        page.get_by_role("button", name="Trang sau ▶", exact=True).click()
        expect(page.get_by_text("Trang 2 / 2", exact=True)).to_be_visible(timeout=15000)
        page.get_by_role("button", name="◀ Trang trước", exact=True).click()
        expect(page.get_by_text("Trang 1 / 2", exact=True)).to_be_visible(timeout=15000)

        page.get_by_text("Cắt vùng PDF (Crop)", exact=True).click()
        page.get_by_role("button", name="Cắt vùng PDF", exact=True).click()
        expect(page.get_by_text("Vùng cắt trang 1", exact=True)).to_be_visible(timeout=15000)

        page.get_by_label("Lý do và tiêu chí", exact=True).fill("Fulltext verified on page 2")
        page.get_by_label("Đoạn dẫn nguyên văn", exact=True).fill(page2_text)
        page.get_by_label("Trang chứa đoạn dẫn V2", exact=True).fill("2")
        page.get_by_label("Người duyệt", exact=True).fill("v2-reviewer")
        page.get_by_role("button", name="Lưu quyết định", exact=True).click()
        expect(page.get_by_role("button", name="Jump to PDF Quote", exact=True).first).to_be_visible(timeout=15000)
        page.get_by_role("button", name="Jump to PDF Quote", exact=True).first.click()
        expect(page.get_by_text("Trang 2 / 2", exact=True)).to_be_visible(timeout=15000)
        expect(page.get_by_label("Đoạn tô sáng trên PDF", exact=True)).to_have_value(page2_text)

        # SCR-07: Typed fields, telemetry, Jump to PDF Quote, .xlsx download (zero uploaders), RoB2 + Stoplight
        nav.get_by_role("button", name="Bằng chứng", exact=True).click()
        expect(page.get_by_role("heading", name="Bằng chứng đã duyệt", exact=True)).to_be_visible(timeout=30000)
        expect(page.get_by_role("button", name="Lưu bằng chứng", exact=True)).to_be_visible(timeout=30000)
        expect(page.locator('input[type="file"]')).to_have_count(0)
        expect(page.get_by_text("Thống kê chấp nhận đề xuất theo trường", exact=True)).to_be_visible()

        # Select integer field SampleSize and save value 42 with quote on page 2
        field_cb = page.get_by_label("Trường", exact=True)
        expect(field_cb).to_be_visible(timeout=15000)
        field_cb.scroll_into_view_if_needed()
        field_cb.click()
        page.get_by_role("option", name="SampleSize", exact=True).click()
        expect(page.get_by_label("Giá trị số nguyên", exact=True)).to_be_visible(timeout=15000)
        page.get_by_label("Giá trị số nguyên", exact=True).fill("42")
        page.get_by_label("Trang PDF", exact=True).fill("2")
        page.get_by_label("Đoạn dẫn nguyên văn", exact=True).fill(page2_text)
        page.get_by_label("Người duyệt", exact=True).fill("ev-reviewer")
        page.get_by_role("button", name="Lưu bằng chứng", exact=True).click()

        deadline = time.monotonic() + 15
        ev_row = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                ev_row = db.connection.execute(
                    "SELECT id, field, value, bbox_json FROM evidence_values WHERE paper_id=? AND field='SampleSize'",
                    (paper_id,),
                ).fetchone()
            if ev_row:
                break
            time.sleep(0.1)
        assert ev_row is not None and ev_row[2] == "42"
        assert ev_row[3] is not None and json.loads(ev_row[3])

        # Jump to PDF Quote from saved evidence cell
        page.get_by_role("button", name="Jump to PDF Quote", exact=True).first.click()
        expect(page.get_by_text("Trang 2 / 2", exact=True)).to_be_visible(timeout=15000)

        # Download .xlsx from SCR-07
        with page.expect_download(timeout=30000) as xlsx_dl:
            page.get_by_role("button", name="Tải bảng trích xuất (.xlsx)", exact=True).click()
        xlsx_path = tmp_path / "scr07-extraction.xlsx"
        xlsx_dl.value.save_as(xlsx_path)
        parsed_wb = parse_extraction_workbook(xlsx_path.read_bytes())
        assert len(parsed_wb["rows"]) == 1
        assert str(parsed_wb["rows"][0]["SampleSize"]) == "42"

        # Save RoB2 assessment on SCR-07 and verify Stoplight SVG preview
        page.get_by_text("Đánh giá Risk of Bias (RoB / QA)", exact=True).click()
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)
        ev_label_prefix = "SampleSize — 42"
        for idx, dom_label in enumerate((
            "Domain 1: Randomization process",
            "Domain 2: Deviations from intended interventions",
            "Domain 3: Missing outcome data",
            "Domain 4: Measurement of the outcome",
            "Domain 5: Selection of the reported result",
        )):
            ms = page.get_by_label(f"Bằng chứng cho {dom_label}", exact=True)
            ms.evaluate("el => el.scrollIntoView({block: 'center'})")
            ms.click()
            opt = page.get_by_role("option", name=ev_label_prefix, exact=True)
            expect(opt).to_be_visible(timeout=10000)
            opt.evaluate(
                """el => {
                    el.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true}));
                    el.dispatchEvent(new MouseEvent('mousedown', {bubbles: true, cancelable: true}));
                    el.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, cancelable: true}));
                    el.dispatchEvent(new MouseEvent('mouseup', {bubbles: true, cancelable: true}));
                    el.click();
                }"""
            )
            expect(page.locator(f'button[aria-label="Remove {ev_label_prefix}"]')).to_have_count(idx + 1, timeout=10000)
            ms.press("Escape")
            expect(page.get_by_role("listbox")).to_have_count(0, timeout=10000)
            expect(page.get_by_role("button", name=f"Remove {ev_label_prefix}")).to_have_count(idx + 1, timeout=10000)
        page.get_by_label("Người đánh giá RoB", exact=True).fill("rob-reviewer")
        page.get_by_role("button", name="Lưu đánh giá RoB", exact=True).click()

        expect(page.get_by_role("heading", name="Bảng tóm tắt Risk of Bias (Stoplight)", exact=True)).to_be_visible(timeout=30000)
        expect(page.locator('img[src^="data:image/svg+xml;base64,"]')).to_be_visible(timeout=15000)

        # SCR-09: Download & Upload .xlsx workbook into team contribution staging
        nav.get_by_role("button", name="Đóng góp nhóm", exact=True).click()
        expect(page.get_by_role("heading", name="Trao đổi đóng góp nhóm", exact=True)).to_be_visible(timeout=30000)
        with page.expect_download(timeout=30000) as scr09_dl:
            page.get_by_role("button", name="Tải bảng trích xuất nhóm (.xlsx)", exact=True).click()
        scr09_xlsx = tmp_path / "scr09-extraction.xlsx"
        scr09_dl.value.save_as(scr09_xlsx)

        page.get_by_text("Nhập bảng trích xuất nhóm (.xlsx)", exact=True).click()
        page.get_by_label("Tên thành viên nộp bảng (.xlsx)", exact=True).fill("peer-alice")
        page.locator("input[type='file']").nth(1).set_input_files(str(scr09_xlsx))
        page.get_by_role("button", name="Nhập bảng trích xuất (.xlsx)", exact=True).click()

        deadline = time.monotonic() + 15
        contrib_ev = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                contrib_ev = db.connection.execute(
                    "SELECT field, value, status FROM contribution_evidence WHERE paper_id=?",
                    (paper_id,),
                ).fetchone()
            if contrib_ev:
                break
            time.sleep(0.1)
        assert contrib_ev == ("SampleSize", "42", "pending")

        # SCR-13: Snapshot renders RoB Stoplight summary & SVG download
        nav.get_by_role("button", name="Xuất hồ sơ", exact=True).click()
        expect(page.get_by_role("heading", name="Hồ sơ nghiên cứu", exact=True)).to_be_visible(timeout=30000)
        page.get_by_role("button", name="Tạo snapshot", exact=True).click()
        expect(page.get_by_role("heading", name="Risk of Bias Stoplight", exact=True)).to_be_visible(timeout=30000)

        with page.expect_download(timeout=30000) as rob_dl:
            page.get_by_role("button", name="Tải sơ đồ RoB Stoplight (.svg)", exact=True).click()
        rob_svg_path = tmp_path / "rob-stoplight.svg"
        rob_dl.value.save_as(rob_svg_path)
        rob_root = ET.fromstring(rob_svg_path.read_text(encoding="utf-8"))
        assert rob_root.tag == "{http://www.w3.org/2000/svg}svg"

        assert not external_requests
        assert page.locator('[data-testid="stException"]').count() == 0
    finally:
        app.close()
