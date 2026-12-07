"""Offline Playwright E2E tests for Milestone M16 (P2-1..P2-4 UI workflows)."""

from __future__ import annotations

import ast
import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

import pymupdf
import rispy
from playwright.sync_api import expect

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.workflows.screening.automation import approve_pilot, create_screening_run, freeze_screening_input, save_reference, start_pilot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from slr_engine.workflows.search.snowball import approve_seed
from tests.support.processes import available_port, start_test_app


def _pick_select(page, label: str, option_name: str) -> None:
    cb = page.get_by_label(label, exact=True)
    expect(cb).to_be_visible(timeout=15000)
    cb.evaluate("el => el.scrollIntoView({block: 'center'})")
    cb.click()
    opt = page.get_by_role("option", name=option_name, exact=True)
    expect(opt).to_be_visible(timeout=15000)
    opt.evaluate(
        """el => {
            el.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true}));
            el.dispatchEvent(new MouseEvent('mousedown', {bubbles: true, cancelable: true}));
            el.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, cancelable: true}));
            el.dispatchEvent(new MouseEvent('mouseup', {bubbles: true, cancelable: true}));
            el.click();
        }"""
    )
    expect(cb).to_have_value(option_name, timeout=10000)


def _make_table_and_refs_pdf() -> bytes:
    with pymupdf.open() as pdf:
        p1 = pdf.new_page()
        p1.insert_text((40, 50), "Study Alpha Table and Outcomes")
        p1.insert_text((40, 72), "Outcome mean1=12.0 sd1=2.0 n1=30 mean2=10.0 sd2=2.0 n2=30")
        # Draw a simple 2x2 bordered table so PyMuPDF find_tables() detects it reliably
        p1.draw_rect(pymupdf.Rect(40, 100, 340, 160))
        p1.draw_line((40, 130), (340, 130))
        p1.draw_line((190, 100), (190, 160))
        p1.insert_text((50, 120), "Arm")
        p1.insert_text((200, 120), "Score")
        p1.insert_text((50, 150), "Intervention")
        p1.insert_text((200, 150), "12.0")

        p2 = pdf.new_page()
        p2.insert_text((40, 50), "References")
        p2.insert_text(
            (40, 80),
            "[1] Doe, J. (2024). Existing Seed Citation Study. Journal of Testing. https://doi.org/10.5555/p2.alpha",
        )
        p2.insert_text(
            (40, 110),
            "[2] Roe, A. (2025). Mined New Reference Discovery. Archive Letters. https://doi.org/10.5555/p2.mined2",
        )
        return pdf.tobytes()


def test_p2_scr07_studification_scr10_scr13_meta_and_living_delta(
    page, isolated_data_dir, fake_services, tmp_path
) -> None:
    pdf_bytes = _make_table_and_refs_pdf()
    p1_quote = "Outcome mean1=12.0 sd1=2.0 n1=30 mean2=10.0 sd2=2.0 n2=30"
    p2_quote = "Outcome mean1=15.0 sd1=2.5 n1=25 mean2=11.0 sd2=2.5 n2=25"
    with pymupdf.open() as pdf2:
        pdf2.new_page().insert_text((40, 50), f"Study Beta Results\n{p2_quote}")
        pdf2_bytes = pdf2.tobytes()

    content = {
        "profile": "Tùy chỉnh",
        "rq": "Does intervention improve numeric outcomes across studies?",
        "pico": {"P": "archives", "I": "intervention", "C": "control", "O": "score"},
        "sources": ["synthetic"],
        "search_string": "archives AND intervention",
        "inclusion": ["quantitative outcome"],
        "exclusion": ["editorial"],
        "branches": [{"id": "B1", "description": "quantitative outcome"}],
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

    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P2 Study Meta Living E2E")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "lead-reviewer")
        import_records(
            db,
            project,
            revision,
            "synthetic",
            [
                {
                    "title": "Alpha Primary Study",
                    "abstract": "Quantitative outcome primary paper.",
                    "doi": "10.5555/p2.alpha",
                    "year": 2025,
                    "authors": "Jane Doe",
                },
                {
                    "title": "Alpha Companion Report",
                    "abstract": "Quantitative outcome companion paper.",
                    "doi": "10.5555/p2.alpha.comp",
                    "year": 2025,
                    "authors": "Jane Doe",
                },
                {
                    "title": "Beta Independent Study",
                    "abstract": "Second quantitative outcome paper.",
                    "doi": "10.5555/p2.beta",
                    "year": 2025,
                    "authors": "Alan Turing",
                },
            ],
            raw=b"p2-meta-seed",
        )
        papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
        alpha_id = papers["Alpha Primary Study"]
        comp_id = papers["Alpha Companion Report"]
        beta_id = papers["Beta Independent Study"]

        for pid, p_bytes, q_txt, val in (
            (alpha_id, pdf_bytes, p1_quote, "mean1=12.0;sd1=2.0;n1=30;mean2=10.0;sd2=2.0;n2=30"),
            (comp_id, pdf_bytes, p1_quote, "N/A"),
            (beta_id, pdf2_bytes, p2_quote, "mean1=15.0;sd1=2.5;n1=25;mean2=11.0;sd2=2.5;n2=25"),
        ):
            decide(db, project, revision, pid, "V1", "INCLUDE", "Eligible", "outcome", "lead-reviewer")
            doc_id = attach_pdf(db, project, pid, p_bytes)
            decide(db, project, revision, pid, "V2", "INCLUDE", "Verified", q_txt, "lead-reviewer", page=1)
            if val != "N/A":
                save_evidence(
                    db,
                    project,
                    revision,
                    pid,
                    "Kết quả",
                    val,
                    doc_id,
                    1,
                    q_txt,
                    "lead-reviewer",
                    numeric_result_verified=True,
                )

        pinned_snap_id = create_snapshot(db, revision)
        # Ensure subsequent living updates have strictly greater created_at timestamps
        time.sleep(0.02)
        import_records(
            db,
            project,
            revision,
            "synthetic",
            [
                {
                    "title": "Gamma Living Update Paper",
                    "abstract": "New quantitative paper arriving after pinned snapshot.",
                    "doi": "10.5555/p2.gamma",
                    "year": 2026,
                    "authors": "Grace Hopper",
                }
            ],
            raw=b"p2-living-delta",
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
        page.set_viewport_size({"width": 1366, "height": 960})
        page.goto(app.url, wait_until="domcontentloaded")
        nav = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
        expect(nav).to_be_visible(timeout=45000)

        # P2-1 & P2-4 on SCR-07: Study grouping + hierarchical Arm/Timepoint/Repeat + PyMuPDF table preview
        nav.get_by_role("button", name="Bằng chứng", exact=True).click()
        expect(page.get_by_role("heading", name="Bằng chứng đã duyệt", exact=True)).to_be_visible(timeout=30000)
        expect(page.locator('input[type="file"]')).to_have_count(0)

        page.get_by_text("Bảng trích xuất từ trang 1 (PyMuPDF)", exact=True).click()
        expect(page.get_by_text("Intervention", exact=False).first).to_be_visible(timeout=15000)

        page.get_by_text("Nhóm bài báo thành Study (1:N)", exact=True).click()
        page.get_by_label("Tên Study mới", exact=True).fill("Trial Alpha Canonical")
        ms_papers = page.get_by_label("Các bài báo thuộc Study", exact=True)
        ms_papers.evaluate("el => el.scrollIntoView({block: 'center'})")
        ms_papers.click()
        opt_comp = page.get_by_role("option", name="Alpha Companion Report", exact=True)
        expect(opt_comp).to_be_visible(timeout=10000)
        opt_comp.evaluate("el => el.click()")
        ms_papers.press("Escape")
        page.get_by_role("button", name="Tạo Study", exact=True).click()

        deadline = time.monotonic() + 15
        study_row = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                study_row = db.connection.execute(
                    "SELECT id, label FROM studies WHERE label='Trial Alpha Canonical'"
                ).fetchone()
            if study_row:
                break
            time.sleep(0.1)
        assert study_row is not None
        study_id = study_row[0]
        expect(
            page.get_by_role("combobox", name="Chọn Study để liên kết bài hiện tại", exact=True)
        ).to_have_value("Trial Alpha Canonical", timeout=30000)
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)

        # Save hierarchical evidence with Arm x Timepoint x Repeat Index
        page.get_by_label("Giá trị", exact=True).fill("Outcome mean1=12.0")
        page.get_by_label("Đoạn dẫn nguyên văn", exact=True).fill(p1_quote)
        page.get_by_label("Người duyệt", exact=True).fill("p2-reviewer")
        page.get_by_text("Phân tầng Arm × Timepoint × Outcome (tùy chọn)", exact=True).click()
        _pick_select(page, "Study gắn với bằng chứng", "Trial Alpha Canonical")
        page.get_by_label("Nhánh nghiên cứu (Arm)", exact=True).fill("Arm A")
        page.get_by_label("Thời điểm (Timepoint)", exact=True).fill("Week 12")
        page.get_by_label("Chỉ số lặp (Repeat Index)", exact=True).fill("1")
        page.get_by_role("button", name="Lưu bằng chứng", exact=True).click()

        deadline = time.monotonic() + 15
        hier_row = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                hier_row = db.connection.execute(
                    "SELECT study_id, arm_label, timepoint_label, repeat_index FROM evidence_values WHERE arm_label='Arm A'"
                ).fetchone()
            if hier_row:
                break
            time.sleep(0.1)
        assert hier_row == (study_id, "Arm A", "Week 12", 1)

        # P2-2 & P2-3 on SCR-10: Pinned snapshot + living_review_delta banner + Meta-Analysis SMD/Fixed SVG preview
        nav.get_by_role("button", name="Tổng hợp", exact=True).click()
        expect(page.get_by_role("heading", name="Nhận định theo câu hỏi nghiên cứu", exact=True)).to_be_visible(timeout=30000)
        expect(page.get_by_text("Living Review: Có cập nhật mới sau snapshot đang ghim", exact=False)).to_be_visible(timeout=15000)
        expect(page.get_by_text("1 bài mới", exact=False)).to_be_visible()

        expect(page.locator('img[src^="data:image/svg+xml;base64,"]')).to_have_count(2, timeout=30000)
        _pick_select(page, "Thước đo hiệu ứng", "SMD")
        _pick_select(page, "Mô hình Meta-Analysis", "Fixed-Effect (IV)")
        expect(page.locator('img[src^="data:image/svg+xml;base64,"]')).to_have_count(2, timeout=30000)

        # Verify pinned snapshot stays pinned on SCR-10 even after creating a new snapshot on SCR-13
        nav.get_by_role("button", name="Xuất hồ sơ", exact=True).click()
        expect(page.get_by_role("heading", name="Hồ sơ nghiên cứu", exact=True)).to_be_visible(timeout=30000)
        # First check P2-2 Meta-Analysis SVG preview & downloads on pinned snapshot
        expect(page.get_by_role("heading", name="Phân tích gộp định lượng (Meta-Analysis)", exact=True)).to_be_visible(timeout=30000)
        with page.expect_download(timeout=30000) as forest_dl:
            page.get_by_role("button", name="Tải Forest Plot (.svg)", exact=True).click()
        forest_svg_path = tmp_path / "forest-plot.svg"
        forest_dl.value.save_as(forest_svg_path)
        assert ET.fromstring(forest_svg_path.read_text(encoding="utf-8")).tag == "{http://www.w3.org/2000/svg}svg"

        with page.expect_download(timeout=30000) as funnel_dl:
            page.get_by_role("button", name="Tải Funnel Plot (.svg)", exact=True).click()
        funnel_svg_path = tmp_path / "funnel-plot.svg"
        funnel_dl.value.save_as(funnel_svg_path)
        assert ET.fromstring(funnel_svg_path.read_text(encoding="utf-8")).tag == "{http://www.w3.org/2000/svg}svg"

        # Create a newer snapshot on SCR-13, then return to SCR-10 and verify pinned snapshot stayed pinned
        page.get_by_role("button", name="Tạo snapshot", exact=True).click()
        deadline = time.monotonic() + 15
        snap_count = 0
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                snap_count = db.connection.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
            if snap_count >= 2:
                break
            time.sleep(0.1)
        assert snap_count >= 2
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)

        nav.get_by_role("button", name="Tổng hợp", exact=True).click()
        expect(page.get_by_role("button", name="Chuyển sang snapshot mới nhất", exact=True)).to_be_visible(timeout=30000)

        assert not external_requests
        assert page.locator('[data-testid="stException"]').count() == 0
    finally:
        app.close()


def test_ui_untrusted_text_safety_no_markdown_or_caption_leaks() -> None:
    ui_root = Path(__file__).resolve().parents[2] / "src" / "slr_engine" / "ui"
    for py_file in sorted(ui_root.rglob("*.py")):
        source = py_file.read_text(encoding="utf-8")
        assert "unsafe_allow_html" not in source, f"Found unsafe_allow_html in {py_file}"
        tree = ast.parse(source, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "markdown":
                    raise AssertionError(f"Forbidden st.markdown call in {py_file}:{node.lineno}")
                if node.func.attr == "caption":
                    call_src = ast.get_source_segment(source, node) or ""
                    for forbidden in ("quote", "doi_a", "doi_b"):
                        assert forbidden not in call_src, (
                            f"Untrusted field {forbidden!r} rendered via .caption() in {py_file}:{node.lineno}"
                        )


def test_p2_issn_policy_living_v1_pending_pdf_tables_and_bibliomine(
    page, isolated_data_dir, fake_services, monkeypatch, tmp_path
) -> None:
    pdf_bytes = _make_table_and_refs_pdf()
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How do ISSN policies and Bibliomine work?",
        "pico": {"P": "papers", "I": "bibliomine", "C": "manual", "O": "recall"},
        "sources": ["synthetic"],
        "search_string": "papers AND bibliomine",
        "inclusion": ["empirical"],
        "exclusion": ["editorial"],
        "branches": [{"id": "B1", "description": "empirical"}],
        "pilot": {"min_reference": 1, "min_recall": 0.0, "min_precision": 0.0, "max_false_exclusions": 1, "max_invalid_outputs": 0},
        "synthesis": {"require_counter_search": False},
    }

    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P2 ISSN and Bibliomine E2E")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "lead-reviewer")
        import_records(
            db,
            project,
            revision,
            "synthetic",
            [
                {
                    "title": "Restricted ISSN Seed Paper",
                    "abstract": "Empirical study in restricted ISSN journal.",
                    "doi": "10.5555/p2.alpha",
                    "year": 2025,
                    "authors": "Jane Doe",
                    "issn": "1234-5678",
                },
                {
                    "title": "Unrestricted Pending Paper",
                    "abstract": "Empirical study awaiting V1 screening.",
                    "doi": "10.5555/p2.open",
                    "year": 2025,
                    "authors": "Alan Turing",
                    "issn": "9999-0001",
                },
            ],
            raw=b"p2-issn-seed",
        )
        papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
        restricted_id = papers["Restricted ISSN Seed Paper"]
        decide(db, project, revision, restricted_id, "V1", "INCLUDE", "Eligible", "Empirical", "lead-reviewer")
        attach_pdf(db, project, restricted_id, pdf_bytes)
        decide(
            db,
            project,
            revision,
            restricted_id,
            "V2",
            "INCLUDE",
            "Verified fulltext",
            "Study Alpha Table and Outcomes",
            "lead-reviewer",
            near_rq=["P", "I", "O"],
            page=1,
        )
        approve_seed(db, project, revision, restricted_id, "lead-reviewer", ["P", "I", "O"], 15)

        # Freeze input and approve a 1-paper pilot so Living V1 skip_verified_primaries can be exercised
        input_id = freeze_screening_input(db, project, revision)
        pilot_assessment = {
            "branches": [{"id": "B1", "answer": "YES", "quote": "Empirical study in restricted ISSN journal."}],
            "exclusions": [{"id": "E1", "answer": "NO", "quote": "Empirical study in restricted ISSN journal."}],
        }
        fake_services.enqueue("POST", "/api/generate", {"json": {"response": json.dumps(pilot_assessment)}})
        with monkeypatch.context() as setup:
            from slr_engine.workflows.screening import automation
            setup.setattr(automation, "ollama_base", lambda: fake_services.url)
            setup.setattr(automation, "model_identity", lambda m: "qwen-digest")
            setup.setattr(automation, "ollama_version", lambda: "runtime")
            pilot_id = create_screening_run(db, project, revision, "pilot", "qwen3.5:4b", [restricted_id], input_id, 42)
            save_reference(db, pilot_id, restricted_id, "INCLUDE", "lead-reviewer")
            start_pilot(db, pilot_id)
            automation.process_v1_paper(db, {"run_id": pilot_id, "paper_id": restricted_id})
            approve_pilot(db, pilot_id, "lead-reviewer")

    fake_services.enqueue(
        "GET",
        "/api/tags",
        *([{"json": {"models": [{"name": "qwen3.5:4b", "digest": "qwen-digest"}]}}] * 10),
    )
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 10))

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
        page.set_viewport_size({"width": 1366, "height": 960})
        page.goto(app.url, wait_until="domcontentloaded")
        nav = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
        expect(nav).to_be_visible(timeout=45000)

        # P2-3: Manage per-ISSN AI usage policy on SCR-03 using distinct reviewer label
        nav.get_by_role("button", name="Tìm và nhập bài", exact=True).click()
        expect(page.get_by_role("heading", name="Tìm trên OpenAlex", exact=True)).to_be_visible(timeout=30000)
        page.get_by_text("Chính sách sử dụng AI theo ISSN (Usage Rights)", exact=True).click()
        page.get_by_label("Mã ISSN (XXXX-XXXX)", exact=True).fill("1234-5678")
        page.get_by_label("Nhà xuất bản / Tạp chí", exact=True).fill("Restricted Press")
        page.get_by_text("Cho phép AI xử lý bài thuộc ISSN này", exact=True).click()  # uncheck -> False
        page.get_by_label("Ghi chú chính sách ISSN", exact=True).fill("No TDM/AI permitted")
        page.get_by_label("Người duyệt chính sách ISSN", exact=True).fill("policy-admin")
        page.get_by_role("button", name="Lưu chính sách ISSN", exact=True).click()
        expect(page.get_by_text("Có 1 bài bị hạn chế AI theo chính sách ISSN", exact=False)).to_be_visible(timeout=15000)

        # P2-3 on SCR-04: manual-only indicator + Living V1 pending count & skip_verified_primaries
        nav.get_by_role("button", name="Sàng lọc V1", exact=True).click()
        expect(page.get_by_role("heading", name="Quyết định V1", exact=True)).to_be_visible(timeout=30000)
        expect(page.get_by_text("Chính sách ISSN (1234-5678): Chỉ sàng lọc thủ công", exact=False)).to_be_visible(timeout=15000)

        page.get_by_text("Pilot và sàng lọc bằng Ollama", exact=True).click()
        expect(page.get_by_text("Living V1 pending): 1 / 2", exact=False)).to_be_visible(timeout=15000)
        _pick_select(page, "Loại lượt", "Toàn bộ")
        page.get_by_text("Bỏ qua bài đã có quyết định V1 chính thức (skip_verified_primaries)", exact=True).click()
        page.get_by_role("button", name="Tạo lượt V1", exact=True).click()

        deadline = time.monotonic() + 15
        full_run_pids = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                row = db.connection.execute(
                    "SELECT paper_ids FROM screening_runs WHERE mode='full' ORDER BY rowid DESC LIMIT 1"
                ).fetchone()
                if row:
                    full_run_pids = json.loads(row[0])
                    break
            time.sleep(0.1)
        assert full_run_pids == [papers["Unrestricted Pending Paper"]]

        # P2-3 & P2-4 on SCR-05: single file input, PyMuPDF table preview, manual-only ISSN guard
        nav.get_by_role("button", name="Toàn văn V2", exact=True).click()
        expect(page.get_by_role("heading", name="Toàn văn", exact=True).first).to_be_visible(timeout=30000)
        expect(page.locator('input[type="file"]')).to_have_count(1, timeout=30000)
        expect(page.get_by_text("Chính sách ISSN (1234-5678): Chỉ xử lý thủ công", exact=False)).to_be_visible(timeout=15000)
        page.get_by_text("Đọc toàn văn với Ollama", exact=True).click()
        expect(page.get_by_role("button", name="Tạo lượt đọc V2", exact=True)).to_be_disabled()
        page.get_by_text("Bảng trích xuất từ trang 1 (PyMuPDF)", exact=True).click()
        expect(page.get_by_text("Intervention", exact=False).first).to_be_visible(timeout=15000)

        # P2-4 on SCR-06: Bibliomine reference mining, RIS download, and staged import_snowball
        nav.get_by_role("button", name="Snowballing", exact=True).click()
        expect(page.get_by_role("heading", name="Seed và lượt truy vết", exact=True)).to_be_visible(timeout=30000)
        page.get_by_text("Mine References from Seed PDF (Bibliomine)", exact=True).click()
        expect(page.get_by_text("Mined New Reference Discovery", exact=False).first).to_be_visible(timeout=15000)

        with page.expect_download(timeout=30000) as ris_dl:
            page.get_by_role("button", name="Tải tham khảo Bibliomine (.ris)", exact=True).click()
        ris_path = tmp_path / "bibliomine.ris"
        ris_dl.value.save_as(ris_path)
        ris_entries = rispy.loads(ris_path.read_text(encoding="utf-8"))
        assert len(ris_entries) == 2

        page.get_by_role("button", name="Đưa tham khảo đã chọn vào Snowballing (chờ V1/V2)", exact=True).click()
        deadline = time.monotonic() + 15
        mined_paper = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                mined_paper = db.connection.execute(
                    "SELECT id, title FROM papers WHERE doi='10.5555/p2.mined2'"
                ).fetchone()
            if mined_paper:
                break
            time.sleep(0.1)
        assert mined_paper is not None
        with open_store(isolated_data_dir) as db:
            # Verify staged paper has no auto-created screening decisions (must go through V1 & V2)
            assert db.connection.execute(
                "SELECT COUNT(*) FROM screening_decisions WHERE paper_id=?",
                (mined_paper[0],),
            ).fetchone()[0] == 0

        assert not external_requests
        assert page.locator('[data-testid="stException"]').count() == 0
    finally:
        app.close()


def test_ui_untrusted_text_safety_no_markdown_or_caption_leaks() -> None:
    ui_root = Path(__file__).resolve().parents[2] / "src" / "slr_engine" / "ui"
    for py_file in sorted(ui_root.rglob("*.py")):
        source = py_file.read_text(encoding="utf-8")
        assert "unsafe_allow_html" not in source, f"Found unsafe_allow_html in {py_file}"
        tree = ast.parse(source, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "markdown":
                    raise AssertionError(f"Forbidden st.markdown call in {py_file}:{node.lineno}")
                if node.func.attr == "caption":
                    call_src = ast.get_source_segment(source, node) or ""
                    for forbidden in ("quote", "doi_a", "doi_b"):
                        assert forbidden not in call_src, (
                            f"Untrusted field {forbidden!r} rendered via .caption() in {py_file}:{node.lineno}"
                        )
