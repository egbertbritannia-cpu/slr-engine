import pytest
from playwright.sync_api import expect
from slr_engine.core.store import create_project, list_projects, open_store
from slr_engine.workflows.protocol import approve_protocol, save_draft
from tests.support.processes import available_port, start_test_app


@pytest.fixture
def two_projects(isolated_data_dir, fake_services):
    with open_store(isolated_data_dir) as db:
        for title in ("Dự án A", "Dự án B", "Chưa duyệt"):
            project = create_project(db, title)
            if title == "Chưa duyệt":
                continue
            for rq in ("RQ một", "RQ hai"):
                content = {"profile":"Tùy chỉnh", "rq":title+" "+rq,"sources":["synthetic"],"search_string":"synthetic","inclusion":["eligible"],"exclusion":["excluded"],"branches":[{"id":"B1","description":"eligible"}]}
                protocol = save_draft(db, project, content)
                approve_protocol(db, protocol, "synthetic")
    app = start_test_app(isolated_data_dir, available_port(), {"SLR_OLLAMA_BASE_URL":fake_services.url,"SLR_OPENALEX_BASE_URL":fake_services.url})
    try:
        yield app.url
    finally:
        app.close()


def header(page):
    return page.get_by_role("navigation", name="Quản lý dự án")


def pick_project(page, title):
    header(page).get_by_role("button", name="Dự án", exact=True).click()
    expect(header(page).get_by_text("Hãy lưu thay đổi", exact=False).first).to_be_visible()
    header(page).get_by_role("menuitemradio", name=title, exact=True).click()
    expect(header(page).get_by_role("menuitemradio", name=title, exact=True)).to_be_hidden()
    expect(header(page).locator('.current')).to_have_text(title)


def test_header_create_project_persists_once(page, app_url, isolated_data_dir):
    page.goto(app_url)
    expect(header(page)).to_be_visible(timeout=45000)
    header(page).get_by_role("button", name="Dự án", exact=True).click()
    header(page).get_by_role("menuitem", name="Tạo dự án…", exact=True).click()
    page.get_by_role("dialog").get_by_label("Tên dự án", exact=True).fill("Nghiên cứu Đặng")
    page.get_by_role("dialog").get_by_role("button",name="Tạo dự án",exact=True).click()
    expect(header(page).locator('.current')).to_have_text("Nghiên cứu Đặng", timeout=30000)
    page.reload()
    expect(header(page).locator('.current')).to_have_text("Nghiên cứu Đặng", timeout=30000)
    with open_store(isolated_data_dir) as db:
        assert [p.title for p in list_projects(db)] == ["Nghiên cứu Đặng"]


def test_header_switches_project_and_protocol(page, two_projects):
    page.goto(two_projects)
    expect(header(page)).to_be_visible(timeout=45000)
    pick_project(page, "Dự án A")
    header(page).get_by_role('button',name='Protocol:',exact=False).click()
    expect(header(page).get_by_role('menuitemradio',name='Dự án A RQ một',exact=False)).to_be_visible()
    assert header(page).get_by_role('menuitemradio',name='Dự án B RQ một',exact=False).count()==0
    header(page).get_by_role('menuitemradio',name='Dự án A RQ hai',exact=False).click()
    expect(header(page).get_by_role('button',name='Protocol:',exact=False)).to_contain_text('RQ hai')
    pick_project(page, "Dự án B")
    expect(header(page).get_by_role('button',name='Protocol:',exact=False)).to_contain_text('Dự án B')
    pick_project(page, "Chưa duyệt")
    page.get_by_role('navigation',name='Giai đoạn nghiên cứu').get_by_role('button',name='Xuất hồ sơ',exact=True).click()
    expect(page.get_by_text('Hãy duyệt protocol trước khi tiếp tục.',exact=True)).to_be_visible()
    assert page.get_by_role('button',name='Tải hồ sơ',exact=True).count()==0


def test_header_keyboard_navigation(page, two_projects):
    page.goto(two_projects)
    trigger=header(page).get_by_role('button',name='Dự án',exact=True)
    expect(trigger).to_be_visible(timeout=45000)
    trigger.focus();page.keyboard.press('ArrowDown')
    expect(header(page).get_by_role('menuitem',name='Tạo dự án…')).to_be_focused()
    page.keyboard.press('ArrowDown')
    expect(header(page).get_by_role('menuitemradio').first).to_be_focused()
    page.keyboard.press('Escape')
    expect(trigger).to_be_focused()
    expect(trigger).to_have_attribute('aria-expanded','false')


def test_context_switch_does_not_reuse_other_project_inputs(page, two_projects):
    page.goto(two_projects)
    expect(header(page)).to_be_visible(timeout=45000)
    pick_project(page,'Dự án A')
    nav=page.get_by_role('navigation',name='Giai đoạn nghiên cứu')
    nav.get_by_role('button',name='Protocol',exact=True).click()
    question=page.get_by_label('Câu hỏi nghiên cứu',exact=True)
    expect(question).to_be_visible(timeout=30000)
    question.fill('Nội dung chỉ thuộc dự án A')
    pick_project(page,'Dự án B')
    expect(question).not_to_have_value('Nội dung chỉ thuộc dự án A')
    expect(nav.get_by_role('button',name='Protocol',exact=True)).to_have_attribute('aria-current','page')
