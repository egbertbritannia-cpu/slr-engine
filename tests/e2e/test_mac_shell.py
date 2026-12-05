"""Checks for the classic Mac shell around the real Streamlit workflow."""

import os
from pathlib import Path

from playwright.sync_api import expect

from slr_engine.core.store import create_project, open_store
from tests.support.processes import available_port, start_test_app
from tests.e2e.test_acceptance_ui import seeded_app_url


def test_shell_matches_reference_and_preserves_text(page, isolated_data_dir, fake_services):
    title = "Nghiên cứu <script>alert(1)</script> Đặng"
    with open_store(isolated_data_dir) as db:
        create_project(db, title)
    app = start_test_app(isolated_data_dir, available_port(), {
        "SLR_OLLAMA_BASE_URL": fake_services.url,
        "SLR_OPENALEX_BASE_URL": fake_services.url,
    })
    try:
        dialogs = []
        page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
        page.set_viewport_size({"width": 1366, "height": 768})
        page.goto(app.url, wait_until="domcontentloaded")
        expect(page.get_by_role("navigation", name="Quản lý dự án").locator('.current')).to_have_text(title, timeout=45000)
        expect(page.locator(".st-key-mac-window")).to_be_visible(timeout=120000)
        expect(page.get_by_role("navigation", name="Quản lý dự án")).to_be_visible()
        assert not dialogs
        assert page.locator("script").evaluate_all(
            "nodes => nodes.some(node => node.textContent.includes('alert(1)'))"
        ) is False
    finally:
        app.close()


def test_navigation_has_accessible_active_state(page, seeded_app_url):
    page.goto(seeded_app_url, wait_until="domcontentloaded")
    nav = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
    expect(nav.get_by_role("button", name="Tổng quan", exact=True)).to_have_attribute(
        "aria-current", "page", timeout=45000
    )
    target = nav.get_by_role("button", name="Protocol", exact=True)
    target.focus()
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="Tạo protocol")).to_be_visible(timeout=30000)
    expect(target).to_have_attribute("aria-current", "page")
    expect(target).to_be_focused()


def test_keyboard_all_stages_and_capture_reference(page, seeded_app_url):
    page.set_viewport_size({"width": 1366, "height": 768})
    page.goto(seeded_app_url, wait_until="domcontentloaded")
    nav = page.get_by_role("navigation", name="Giai đoạn nghiên cứu")
    stages = [
        ("Tổng quan", "Quy trình nghiên cứu", "overview"),
        ("Protocol", "Tạo protocol", "protocol"),
        ("Tìm và nhập bài", "Tìm trên OpenAlex", None),
        ("Sàng lọc V1", "Quyết định V1", "v1"),
        ("Toàn văn V2", "Toàn văn", "v2"),
        ("Snowballing", "Snowballing", None),
        ("Bằng chứng", "Bằng chứng đã duyệt", "evidence"),
        ("Kiểm chéo", "Kiểm chéo độc lập V1", None),
        ("Đóng góp nhóm", "Trao đổi đóng góp nhóm", None),
        ("Tổng hợp", "Nhận định theo câu hỏi nghiên cứu", None),
        ("Kiểm định", "Kiểm định từng giai đoạn", None),
        ("Tác vụ", "Tiến độ xử lý", None),
        ("Xuất hồ sơ", "Hồ sơ nghiên cứu", "export"),
    ]
    screenshots = os.environ.get("SLR_MAC_SCREENSHOTS")
    for index, (stage, heading, filename) in enumerate(stages):
        button = nav.get_by_role("button", name=stage, exact=True)
        expect(button).to_be_visible(timeout=45000)
        button.focus()
        page.keyboard.press("Space" if index % 2 else "Enter")
        expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible(timeout=30000)
        expect(button).to_have_attribute("aria-current", "page")
        assert page.locator('[data-testid="stException"]').count() == 0
        if screenshots and filename:
            # Wait for the current Streamlit run to finish replacing the preceding page.
            expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)
            page.wait_for_timeout(1000)
            page.screenshot(path=str(Path(screenshots) / f"{filename}-1366.png"))
    # A 1024-pixel window at 200% browser zoom has about 512 CSS pixels.
    page.set_viewport_size({"width": 512, "height": 384})
    page.reload()
    expect(page.get_by_role("heading", name="Quy trình nghiên cứu")).to_be_visible(timeout=45000)
    window = page.locator(".st-key-mac-window")
    box = window.bounding_box()
    assert box["width"] >= 200 and box["x"] >= 0 and box["x"] + box["width"] <= 512
    if screenshots:
        page.screenshot(path=str(Path(screenshots) / "overview-512-css-px.png"))
