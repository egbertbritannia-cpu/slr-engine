"""Minimal browser acceptance of project creation and persistence."""

from pathlib import Path
import json
import time
import zipfile

import pytest
from playwright.sync_api import expect

from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.search.discovery import import_records
from slr_engine.workflows.protocol import approve_protocol, save_draft
from tests.support.processes import available_port, start_test_app


@pytest.fixture
def seeded_app_url(isolated_data_dir, fake_services):
    content = {"profile": "Tùy chỉnh", "rq": "Synthetic RQ", "sources": ["synthetic"],
               "search_string": "synthetic", "inclusion": ["eligible"], "exclusion": ["excluded"],
               "branches": [{"id": "B1", "description": "eligible"}]}
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Dự án nghiệm thu")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "synthetic")
        import_records(db, project, revision, "synthetic",
                       [{"title": "Synthetic paper", "abstract": "Synthetic evidence **untrusted** ![external](https://example.invalid/abstract.png)", "doi": "10.5555/ui.1"}],
                       raw=b"synthetic")
    app = start_test_app(isolated_data_dir, available_port(), {
        "SLR_OLLAMA_BASE_URL": fake_services.url,
        "SLR_OPENALEX_BASE_URL": fake_services.url,
    })
    try:
        yield app.url
    finally:
        app.close()


def test_create_project_and_reload(page, app_url):
    page.goto(app_url, wait_until="domcontentloaded")
    expect(page.get_by_text("Dự án nghiên cứu")).to_be_visible(timeout=45000)
    menu=page.get_by_role("navigation",name="Quản lý dự án")
    menu.get_by_role("button",name="Dự án",exact=True).click()
    menu.get_by_role("menuitem",name="Tạo dự án…").click()
    page.get_by_role("dialog").get_by_label("Tên dự án").fill("Nghiên cứu thử nghiệm")
    page.get_by_role("dialog").get_by_role("button", name="Tạo dự án",exact=True).click()
    expect(menu.locator('.current')).to_have_text("Nghiên cứu thử nghiệm",timeout=45000)
    page.reload()
    expect(menu.locator('.current')).to_have_text("Nghiên cứu thử nghiệm",timeout=45000)


def test_navigation_shows_each_stage_without_application_exception(page, seeded_app_url):
    page.goto(seeded_app_url, wait_until="domcontentloaded")
    expect(page.get_by_role("heading", name="Quy trình nghiên cứu")).to_be_visible(timeout=120000)
    stages = [
        ("Protocol", "Tạo protocol"),
        ("Tìm và nhập bài", "Tìm trên OpenAlex"),
        ("Sàng lọc V1", "Quyết định V1"),
        ("Toàn văn V2", "Toàn văn"),
        ("Snowballing", "Snowballing"),
        ("Bằng chứng", "Bằng chứng đã duyệt"),
        ("Kiểm chéo", "Kiểm chéo độc lập V1"),
        ("Đóng góp nhóm", "Trao đổi đóng góp nhóm"),
        ("Tổng hợp", "Nhận định theo câu hỏi nghiên cứu"),
        ("Kiểm định", "Kiểm định từng giai đoạn"),
        ("Tác vụ", "Tiến độ xử lý"),
        ("Xuất hồ sơ", "Hồ sơ nghiên cứu"),
    ]
    sidebar = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
    for stage, heading in stages:
        sidebar.get_by_role("button", name=stage, exact=True).click()
        expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible(timeout=30000)
        assert page.locator('[data-testid="stException"]').count() == 0


def test_review_pdf_evidence_and_draft_download(page, seeded_app_url, tmp_path, isolated_data_dir):
    external=[]
    reason='**Synthetic inclusion** ![external](https://example.invalid/leak.png)'
    page.route('https://example.invalid/**',lambda route:(external.append(route.request.url),route.abort()))
    page.goto(seeded_app_url, wait_until="domcontentloaded")
    sidebar = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
    expect(page.get_by_role("heading", name="Quy trình nghiên cứu")).to_be_visible(timeout=120000)
    sidebar.get_by_role("button", name="Sàng lọc V1", exact=True).click()
    expect(page.get_by_role("heading", name="Quyết định V1")).to_be_visible(timeout=30000)
    expect(page.get_by_text('Synthetic evidence **untrusted** ![external](https://example.invalid/abstract.png)',exact=True)).to_be_visible()
    page.get_by_label("Lý do và tiêu chí").fill(reason)
    page.get_by_label("Đoạn dẫn nguyên văn").fill("Synthetic evidence")
    page.get_by_label("Người duyệt", exact=True).fill("synthetic-reviewer")
    page.get_by_role("button", name="Lưu quyết định").click()
    expect(page.get_by_text("Quyết định gần nhất:", exact=False)).to_be_visible(timeout=30000)
    expect(page.get_by_text('Quyết định gần nhất: INCLUDE — '+reason,exact=True)).to_be_visible()
    assert 'FindersKeepers SLR' in page.get_by_text('Quyết định gần nhất: INCLUDE — '+reason,exact=True).evaluate('(e)=>getComputedStyle(e).fontFamily')
    assert not external

    sidebar.get_by_role("button", name="Toàn văn V2", exact=True).click()
    expect(page.get_by_role("heading", name="Toàn văn", exact=True)).to_be_visible(timeout=30000)
    pdf = Path(__file__).resolve().parents[1] / "fixtures" / "slr" / "source.pdf"
    page.locator('input[type="file"]').set_input_files(str(pdf))
    expect(page.get_by_role("button", name="Lưu PDF")).to_be_enabled(timeout=30000)
    page.get_by_role("button", name="Lưu PDF").click()
    expect(page.get_by_text("Trạng thái PDF: parsed", exact=False)).to_be_visible(timeout=30000)
    page.get_by_label("Lý do và tiêu chí").fill("Synthetic full text")
    page.get_by_label("Đoạn dẫn nguyên văn").fill("Recall was 0.8 on the synthetic benchmark.")
    page.get_by_label("Người duyệt", exact=True).fill("synthetic-reviewer")
    page.get_by_role("button", name="Lưu quyết định").click()
    expect(page.get_by_text("Quyết định gần nhất:", exact=False)).to_be_visible(timeout=30000)

    sidebar.get_by_role("button", name="Bằng chứng", exact=True).click()
    expect(page.get_by_role("heading", name="Bằng chứng đã duyệt")).to_be_visible(timeout=30000)
    page.get_by_label("Giá trị").fill("Synthetic heritage question answering")
    page.get_by_label("Đoạn dẫn nguyên văn").fill("Synthetic heritage question answering")
    page.get_by_label("Người duyệt", exact=True).fill("synthetic-reviewer")
    page.get_by_role("button", name="Lưu bằng chứng").click()
    deadline = time.monotonic() + 15
    saved = None
    while time.monotonic() < deadline:
        with open_store(isolated_data_dir) as db:
            saved = db.connection.execute("SELECT field,value FROM evidence_values").fetchone()
        if saved:
            break
        time.sleep(0.1)
    assert saved == ("Paper", "Synthetic heritage question answering"), f"Evidence was not saved. UI alerts: {page.locator('[data-testid=stAlert]').all_inner_texts()}"

    sidebar.get_by_role("button", name="Xuất hồ sơ", exact=True).click()
    expect(page.get_by_role("heading", name="Hồ sơ nghiên cứu")).to_be_visible(timeout=30000)
    page.get_by_role("button", name="Tạo snapshot").click()
    expect(page.get_by_role("button", name="Chuẩn bị hồ sơ")).to_be_visible(timeout=30000)
    page.get_by_role("button", name="Chuẩn bị hồ sơ").click()
    with page.expect_download(timeout=30000) as info:
        page.get_by_role("button", name="Tải hồ sơ").click()
    destination = tmp_path / "draft.zip"
    info.value.save_as(str(destination))
    with zipfile.ZipFile(destination) as archive:
        assert {"manifest.json", "prisma.json", "evidence.csv", "03_final_included.csv"} <= set(archive.namelist())
        assert json.loads(archive.read("prisma.json"))["included_total"] == 1
        assert "Synthetic heritage question answering" in archive.read("evidence.csv").decode("utf-8-sig")
