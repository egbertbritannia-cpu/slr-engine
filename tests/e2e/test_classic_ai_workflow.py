"""Queue and review a grounded RAG answer through the Classic UI."""

import json
import time

from playwright.sync_api import expect
from slr_engine.core.store import open_store
from slr_engine.ai import evidence_graph, retrieval
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.reporting.snapshot import create_snapshot
from tests.integration.test_acceptance_core import study, included_paper, QUOTE
from tests.support.processes import available_port, start_test_app


def test_classic_rag_worker_returns_reviewable_citations(page, study, fake_services, monkeypatch, isolated_data_dir):
    external=[]
    page.route('https://example.invalid/**',lambda route:(external.append(route.request.url),route.abort()))
    claim_text='**Synthetic benchmark recall is 0.8.** ![external](https://example.invalid/rag.png)'
    db, project, revision, _ = study
    paper, document = included_paper(study)
    evidence = save_evidence(db, project, revision, paper, "Metric", "Recall",
                             document, 1, QUOTE, "fixture-primary")
    with monkeypatch.context() as setup:
        setup.setattr(retrieval, "model_identity", lambda model: "digest")
        setup.setattr(retrieval, "ollama_version", lambda: "runtime")
        setup.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
        retrieval.index_document(db, project, document, "embedding")
    snapshot = create_snapshot(db, revision)
    passage = evidence_graph._eligible(db, snapshot)[2][0][1]
    tags = {"json": {"models": [{"name": "qwen3.5:4b", "digest": "digest"},
                                {"name": "embedding", "digest": "digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 20))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 20))
    fake_services.enqueue("POST", "/api/embed", {"json": {"embeddings": [[1.0]]}})
    answer = {"claims": [{"text": claim_text, "citations": [
        {"passage_id": passage, "evidence_id": evidence, "quote": QUOTE}]}]}
    fake_services.enqueue("POST", "/api/generate",
        {"json": {"response": '{"score":3}'}}, {"json": {"response": json.dumps(answer)}})
    app = start_test_app(isolated_data_dir, available_port(), {
        "SLR_OLLAMA_BASE_URL": fake_services.url, "SLR_OPENALEX_BASE_URL": fake_services.url})
    try:
        page.goto(app.url)
        expect(page.get_by_role("heading", name="Quy trình nghiên cứu")).to_be_visible(timeout=45000)
        page.get_by_role("navigation", name="Giai đoạn nghiên cứu").get_by_role("button", name="Tổng hợp", exact=True).click()
        page.get_by_text("Gợi ý tổng hợp và truy vấn phản chứng", exact=True).click()
        page.get_by_text("Quan hệ bằng chứng và câu trả lời AI", exact=True).click()
        page.get_by_label("Câu hỏi tổng hợp có dẫn nguồn", exact=True).fill("Recall benchmark")
        page.get_by_role("button", name="Tạo câu trả lời có dẫn nguồn", exact=True).click()
        expect(page.get_by_text("Đã đưa lượt tổng hợp vào hàng đợi.", exact=False)).to_be_visible(timeout=30000)
        result = None
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as check:
                row = check.connection.execute("SELECT result FROM ai_rag_runs ORDER BY rowid DESC LIMIT 1").fetchone()
            if row:
                result = json.loads(row[0])
                break
            time.sleep(.1)
        assert result and result["status"] == "reviewing", result
        trace_id = result["trace_id"]
        with open_store(isolated_data_dir) as check:
            assert check.connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 0
        app.close()
        app = start_test_app(isolated_data_dir, available_port(), {
            "SLR_OLLAMA_BASE_URL": fake_services.url, "SLR_OPENALEX_BASE_URL": fake_services.url})
        page.goto(app.url)
        with open_store(isolated_data_dir) as check:
            assert check.connection.execute("SELECT COUNT(*) FROM ai_rag_runs WHERE id=?", (trace_id,)).fetchone()[0] == 1
            assert check.connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 0
        page.get_by_role("navigation", name="Giai đoạn nghiên cứu").get_by_role("button", name="Tổng hợp", exact=True).click()
        page.get_by_text("Gợi ý tổng hợp và truy vấn phản chứng", exact=True).click()
        page.get_by_text("Quan hệ bằng chứng và câu trả lời AI", exact=True).click()
        expect(page.get_by_role("button", name="Mở PDF nguồn", exact=True)).to_be_visible(timeout=30000)
        expect(page.get_by_text(claim_text,exact=True)).to_be_visible()
        assert not external
        page.get_by_role("button", name="Xem trang dẫn chứng", exact=True).click()
        assert page.locator("[data-testid=stException]").count() == 0
        expect(page.get_by_text("Trang 1", exact=True)).to_be_visible(timeout=30000)
        page.get_by_label("Người duyệt nhận định có dẫn nguồn", exact=True).fill("fixture-primary")
        page.get_by_role("button", name="Duyệt nhận định có dẫn nguồn", exact=True).click()
        expect(page.get_by_text("Đã lưu nhận định và đường dẫn bằng chứng.", exact=True)).to_be_visible(timeout=30000)
        page.get_by_label("Người đánh giá căn cứ", exact=True).fill("fixture-independent")
        support = page.get_by_label("Bằng chứng hỗ trợ đầy đủ nhận định", exact=True)
        page.get_by_text("Bằng chứng hỗ trợ đầy đủ nhận định", exact=True).click()
        expect(support).to_be_checked()
        page.get_by_role("button", name="Lưu đánh giá căn cứ", exact=True).click()
        expect(page.get_by_text("Đã lưu đánh giá. Tạo snapshot mới để chốt kết quả.", exact=True)).to_be_visible(timeout=30000)
        with open_store(isolated_data_dir) as check:
            assert check.connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 1
            assert check.connection.execute("SELECT supported FROM ai_claim_assessments WHERE rag_run_id=?", (trace_id,)).fetchone()[0] == 1
    finally:
        app.close()


def test_classic_graph_propose_approve_revoke(page, study, fake_services, monkeypatch, isolated_data_dir):
    external=[]
    page.route('https://example.invalid/**',lambda route:(external.append(route.request.url),route.abort()))
    explanation='**Synthetic recall measurements** ![external](https://example.invalid/leak.png)'
    db, project, revision, _ = study
    paper, document = included_paper(study)
    save_evidence(db, project, revision, paper, "Metric", "Recall",
                  document, 1, QUOTE, "fixture-primary")
    counter = "Counter-evidence: recall fell to 0.4 on a second synthetic dataset."
    save_evidence(db, project, revision, paper, "Kết quả", "0.4",
                  document, 3, counter, "fixture-primary")
    with monkeypatch.context() as setup:
        setup.setattr(retrieval, "model_identity", lambda model: "digest")
        setup.setattr(retrieval, "ollama_version", lambda: "runtime")
        setup.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
        retrieval.index_document(db, project, document, "embedding")
    create_snapshot(db, revision)
    tags = {"json": {"models": [{"name": "qwen3.5:4b", "digest": "digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 20))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 20))
    fake_services.enqueue("POST", "/api/generate", {"json": {
        "response": json.dumps({"relation":"same_method","explanation":explanation})}})
    app = start_test_app(isolated_data_dir, available_port(), {
        "SLR_OLLAMA_BASE_URL": fake_services.url, "SLR_OPENALEX_BASE_URL": fake_services.url})
    def open_graph():
        nav_btn = page.get_by_role("navigation", name="Giai đoạn nghiên cứu").get_by_role("button", name="Tổng hợp", exact=True)
        expect(nav_btn).to_be_visible(timeout=45000)
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)
        nav_btn.click()
        expect(page.get_by_role("heading", name="Nhận định theo câu hỏi nghiên cứu", exact=True)).to_be_visible(timeout=30000)
        page.get_by_text("Gợi ý tổng hợp và truy vấn phản chứng", exact=True).click()
        page.get_by_text("Quan hệ bằng chứng và câu trả lời AI", exact=True).click()
    try:
        page.goto(app.url)
        expect(page.get_by_role("heading", name="Quy trình nghiên cứu")).to_be_visible(timeout=45000)
        open_graph()
        page.get_by_role("button", name="Đề xuất quan hệ giữa các bằng chứng", exact=True).click()
        deadline = time.monotonic() + 30
        edge = None
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as check:
                edge = check.connection.execute("SELECT id FROM ai_graph_edges").fetchone()
            if edge:
                break
            time.sleep(.1)
        assert edge
        page.reload()
        open_graph()
        page.get_by_label("Người duyệt quan hệ", exact=True).fill("fixture-primary")
        page.get_by_role("button", name="Lưu quyết định quan hệ", exact=True).click()
        expect(page.get_by_text(f"same_method · {explanation} · approved", exact=True)).to_be_visible(timeout=30000)
        assert not external
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)
        expect(page.locator('[data-stale="true"]')).to_have_count(0,timeout=30000)
        decision = page.get_by_role("radiogroup",name="Quyết định quan hệ",exact=True)
        decision.scroll_into_view_if_needed()
        expect(decision).to_be_in_viewport()
        decision.get_by_text('Thu hồi',exact=True).click()
        expect(decision.get_by_role('radio',name='Thu hồi',exact=True)).to_be_checked()
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=30000)
        page.get_by_role("button", name="Lưu quyết định quan hệ", exact=True).click()
        expect(page.get_by_text(f"same_method · {explanation} · revoked", exact=True)).to_be_visible(timeout=30000)
        with open_store(isolated_data_dir) as check:
            decisions = check.connection.execute("SELECT decision FROM ai_graph_reviews WHERE edge_id=? ORDER BY rowid", edge).fetchall()
        assert decisions == [("approved",), ("revoked",)]
        page.get_by_text("Sửa loại quan hệ",exact=True).click()
        page.get_by_label("Người duyệt quan hệ",exact=True).fill("fixture-revision-reviewer")
        page.get_by_label("Lý do sửa quan hệ",exact=True).fill("Human revision with reviewed evidence")
        with open_store(isolated_data_dir) as check:
            before=check.connection.execute("SELECT COUNT(*) FROM ai_graph_reviews").fetchone()[0]
        page.get_by_label("Lý do sửa quan hệ",exact=True).press('Enter')
        page.wait_for_timeout(1000)  # negative assertion: Enter must not send either action
        with open_store(isolated_data_dir) as check:
            assert check.connection.execute("SELECT COUNT(*) FROM ai_graph_reviews").fetchone()[0]==before
        page.get_by_role("button",name="Lưu và duyệt quan hệ đã sửa",exact=True).click()
        expect(page.get_by_text("supports · Human revision with reviewed evidence · approved",exact=True)).to_be_visible(timeout=30000)
        with open_store(isolated_data_dir) as check:
            revised=check.connection.execute("SELECT id FROM ai_graph_edges WHERE parent_edge_id=?",edge).fetchone()
            assert revised
            assert check.connection.execute("SELECT reviewer FROM ai_graph_reviews WHERE edge_id=?",revised).fetchone()==("fixture-revision-reviewer",)
    finally:
        app.close()
