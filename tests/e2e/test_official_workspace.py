import pytest
from playwright.sync_api import expect
from slr_engine.core.store import create_project, list_projects, open_store
from slr_engine.workflows.protocol import approve_protocol, save_draft
from tests.support.processes import available_port, start_test_app
from tests.e2e.test_acceptance_ui import seeded_app_url
from slr_engine.workflows.review.stages import record_review
from slr_engine.workflows.protocol import list_protocols
from slr_engine.workflows.search.discovery import import_records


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
    header(page).get_by_role('button',name='Protocol:',exact=False).click()
    header(page).get_by_role('menuitemradio',name='Dự án A RQ hai',exact=False).click()
    nav=page.get_by_role('navigation',name='Giai đoạn nghiên cứu')
    nav.get_by_role('button',name='Protocol',exact=True).click()
    question=page.get_by_label('Câu hỏi nghiên cứu',exact=True)
    expect(question).to_be_visible(timeout=30000)
    question.fill('Nội dung chỉ thuộc dự án A')
    pick_project(page,'Dự án A')
    expect(header(page).get_by_role('button',name='Protocol:',exact=False)).to_contain_text('RQ hai')
    expect(question).to_have_value('Nội dung chỉ thuộc dự án A')
    pick_project(page,'Dự án B')
    expect(question).to_have_count(1,timeout=30000)
    expect(question).not_to_have_value('Nội dung chỉ thuộc dự án A')
    expect(nav.get_by_role('button',name='Protocol',exact=True)).to_have_attribute('aria-current','page')


def test_protocol_switch_hides_previous_prepared_download(page,two_projects):
    page.goto(two_projects);expect(header(page)).to_be_visible(timeout=45000)
    pick_project(page,'Dự án A')
    trigger=header(page).get_by_role('button',name='Protocol:',exact=False)
    trigger.click();header(page).get_by_role('menuitemradio',name='Dự án A RQ một',exact=False).click()
    expect(trigger).to_contain_text('RQ một')
    page.get_by_role('navigation',name='Giai đoạn nghiên cứu').get_by_role('button',name='Xuất hồ sơ',exact=True).click()
    page.get_by_role('button',name='Tạo snapshot',exact=True).click()
    page.get_by_role('button',name='Chuẩn bị hồ sơ',exact=True).click()
    expect(page.get_by_role('button',name='Tải hồ sơ',exact=True)).to_be_visible(timeout=30000)
    trigger.click();header(page).get_by_role('menuitemradio',name='Dự án A RQ hai',exact=False).click()
    expect(trigger).to_contain_text('RQ hai')
    page.get_by_role('button',name='Tạo snapshot',exact=True).click()
    expect(page.get_by_role('button',name='Chuẩn bị hồ sơ',exact=True)).to_be_visible(timeout=30000)
    expect(page.get_by_role('button',name='Tải hồ sơ',exact=True)).to_have_count(0)


def test_all_official_screens_render_live_state(page, seeded_app_url):
    page.goto(seeded_app_url)
    stages=['Tổng quan','Protocol','Tìm và nhập bài','Sàng lọc V1','Toàn văn V2','Snowballing','Bằng chứng','Kiểm chéo','Đóng góp nhóm','Tổng hợp','Kiểm định','Tác vụ','Xuất hồ sơ']
    nav=page.get_by_role('navigation',name='Giai đoạn nghiên cứu')
    expect(nav).to_be_visible(timeout=45000)
    for stage in stages:
        nav.get_by_role('button',name=stage,exact=True).click()
        expect(page.get_by_role('heading',name=stage,exact=True,level=1)).to_be_visible(timeout=30000)
        expect(nav.get_by_role('button',name=stage,exact=True)).to_have_attribute('aria-current','page')
        assert page.locator('[data-testid=stException]').count()==0
        assert page.get_by_text('Nguyễn An',exact=True).count()==0
        assert page.locator('.mac-pattern').count()==1


def test_workspace_loads_without_external_assets(page, seeded_app_url):
    from urllib.parse import urlparse
    external=[]
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and urlparse(r.url).hostname not in ('127.0.0.1','localhost') else None)
    page.goto(seeded_app_url)
    expect(header(page)).to_be_visible(timeout=45000)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('''() => ['ChiKareGo2 SLR','FindersKeepers SLR'].every(name=>[...document.fonts].some(f=>f.family.replaceAll('"','')===name&&f.status==='loaded'))''')
    assert not external


def test_stale_and_readiness_notes_use_real_state(page, seeded_app_url, isolated_data_dir):
    with open_store(isolated_data_dir) as db:
        project=list_projects(db)[0].id
        revision=list_protocols(db,project)[0]['id']
        record_review(db,project,revision,'discovery','approved','synthetic','confirmed')
        import_records(db,project,revision,'synthetic',[{'title':'New input','abstract':'Synthetic evidence'}],raw=b'new input')
    page.goto(seeded_app_url)
    expect(page.locator('.mac-note.warning').get_by_text('Cần xem lại:',exact=False)).to_be_visible(timeout=45000)
    page.get_by_role('navigation',name='Giai đoạn nghiên cứu').get_by_role('button',name='Xuất hồ sơ',exact=True).click()
    page.get_by_role('button',name='Tạo snapshot',exact=True).click()
    expect(page.get_by_text('Còn nội dung cần xử lý',exact=False)).to_be_visible(timeout=30000)
    expect(page.get_by_role('button',name='Stop',exact=True)).to_be_hidden(timeout=30000)
    page.get_by_label('Loại hồ sơ',exact=True).click()
    page.get_by_role('option',name='Chính thức',exact=True).click()
    page.get_by_role('button',name='Chuẩn bị hồ sơ',exact=True).click()
    expect(page.locator('[data-testid=stAlert]')).to_be_visible(timeout=30000)
    assert page.get_by_role('button',name='Tải hồ sơ',exact=True).count()==0


@pytest.mark.parametrize('size',[(1440,1000),(1280,800),(1024,768)])
def test_long_vietnamese_untrusted_content_is_preserved(page, isolated_data_dir, fake_services, size):
    title='Nghiên cứu Đặng tiếng Việt '+('dữ liệu dài '*12)+'<script>alert(1)</script>'
    with open_store(isolated_data_dir) as db:create_project(db,title)
    app=start_test_app(isolated_data_dir,available_port(),{})
    try:
        dialogs=[];page.on('dialog',lambda d:(dialogs.append(d.message),d.dismiss()))
        page.set_viewport_size({'width':size[0],'height':size[1]})
        page.goto(app.url)
        expect(header(page).locator('.current')).to_have_text(title,timeout=45000)
        page.get_by_role('navigation',name='Giai đoạn nghiên cứu').get_by_role('button',name='Protocol',exact=True).click()
        expect(page.get_by_label('Câu hỏi nghiên cứu',exact=True)).to_be_visible(timeout=30000)
        content=page.locator('.st-key-mac-content')
        assert content.evaluate('(e)=>e.scrollHeight>e.clientHeight')
        assert content.evaluate('(e)=>getComputedStyle(e).scrollbarWidth')=='auto'
        assert content.evaluate('(e)=>getComputedStyle(e,"::-webkit-scrollbar").width')=='22px'
        # Scroll the actual native content region; no synthetic scrollbar.
        content.evaluate('(e)=>e.scrollTop=e.scrollHeight')
        expect(page.get_by_role('button',name='Lưu và duyệt protocol',exact=True)).to_be_in_viewport()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        frame=page.locator('.st-key-mac-window').bounding_box()
        assert frame['y']+frame['height']>=size[1]-29
        assert not dialogs
        assert page.locator('script').evaluate_all("nodes=>nodes.some(n=>n.textContent.includes('alert(1)'))") is False
    finally:app.close()
