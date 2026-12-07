"""Unit and offline Playwright E2E tests for Milestone M5 (P0-1..P0-5 UI integration)."""

from __future__ import annotations

import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

import bibtexparser
import pymupdf
import rispy
from playwright.sync_api import expect

from slr_engine.ai import evidence_graph, retrieval
from slr_engine.core.store import create_project, open_store
from slr_engine.ui.mac.components import (
    extract_protocol_highlight_terms,
    highlight_terms_html,
    retracted_badge_html,
)
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from tests.integration.test_acceptance_core import QUOTE
from tests.support.processes import available_port, start_test_app


def test_highlight_terms_html_xss_and_entity_safety() -> None:
    malicious = '<script>alert("xss")</script> & R&D \'quote\' neural network amp lt gt quot x27'
    terms = [
        ("pico", "neural"),
        ("ic", "neural network"),
        ("ec", "script"),
        ("pico", "amp"),
        ("ic", "lt"),
        ("ec", "gt"),
        ("pico", "quot"),
        ("ic", "x27"),
        ("ec", "<img onerror=alert(1)>"),
    ]
    rendered = highlight_terms_html(malicious, terms)

    assert "<script>" not in rendered
    assert "<img" not in rendered
    assert "&lt;" in rendered and "&gt;" in rendered
    assert "&amp;" in rendered and "&quot;" in rendered and "&#x27;" in rendered
    # Entities must never be split by <mark> tags
    assert "&<mark" not in rendered
    assert "&#<mark" not in rendered
    assert "<mark data-kind=\"ic\" style=\"" in rendered
    # Longer phrase 'neural network' wins cleanly with zero nested <mark>
    assert '<mark data-kind="ic" style="background:#e0f5d9;color:#000;border:1px dashed #000;padding:0 2px;">neural network</mark>' in rendered
    assert "<mark" not in rendered.split("<mark data-kind=\"ic\"", 1)[1].split("</mark>", 1)[0]
    # Word boundary & literal word 'amp' still highlighted outside entities
    assert '<mark data-kind="pico" style="background:#ffe58f;color:#000;border:1px solid #000;padding:0 2px;">amp</mark>' in rendered
    assert "http://" not in rendered and "https://" not in rendered


def test_extract_protocol_highlight_terms_filters_stopwords_and_short_tokens() -> None:
    protocol = {
        "pico": {
            "P": "the heritage museums and archives",
            "I": "retrieval augmented generation",
            "C": "bm25 baseline",
            "O": "recall F1",
        },
        "inclusion": ["benchmark evaluation with humans"],
        "exclusion": ["agricultural survey only"],
    }
    terms = extract_protocol_highlight_terms(protocol)
    tokens_by_kind = {(kind, term.lower()) for kind, term in terms}

    assert ("pico", "heritage") in tokens_by_kind
    assert ("pico", "museums") in tokens_by_kind
    assert ("pico", "retrieval") in tokens_by_kind
    assert ("pico", "baseline") in tokens_by_kind
    assert ("pico", "recall") in tokens_by_kind
    assert ("ic", "benchmark") in tokens_by_kind
    assert ("ec", "agricultural") in tokens_by_kind
    # Stopwords and <3 char tokens must be excluded
    assert all(len(term) >= 3 for _, term in terms)
    assert all(term.lower() not in {"the", "and", "with", "only"} for _, term in terms)


def test_retracted_badge_html_escapes_untrusted_text() -> None:
    badge = retracted_badge_html('<script>x</script>', label='Paper "A" & <img src=x>')
    assert "[RETRACTED]" in badge
    assert "<script>" not in badge
    assert "<img" not in badge
    assert "&lt;script&gt;x&lt;/script&gt;" in badge


def test_p0_scr04_rapid_screening_criteria_highlights_hotkeys_bulk_and_telemetry(
    page, isolated_data_dir, fake_services
) -> None:
    protocol_content = {
        "profile": "Tùy chỉnh",
        "rq": "How does retrieval augmented generation help heritage museums?",
        "pico": {
            "P": "heritage museums",
            "I": "retrieval augmented",
            "C": "baseline",
            "O": "recall",
        },
        "sources": ["synthetic"],
        "search_string": "heritage retrieval",
        "inclusion": ["benchmark evaluation"],
        "exclusion": ["agricultural survey"],
        "branches": [{"id": "B1", "description": "heritage retrieval"}],
    }
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P0-3 Rapid Screening E2E")
        revision = save_draft(db, project, protocol_content)
        approve_protocol(db, revision, "lead-reviewer")
        import_records(
            db,
            project,
            revision,
            "synthetic",
            [
                {
                    "title": "Heritage <script>alert(1)</script> QA",
                    "abstract": "We study heritage museums with retrieval augmented benchmark evaluation.",
                    "doi": "10.5555/p0.retracted",
                    "year": 2025,
                    "is_retracted": True,
                },
                {
                    "title": "Agricultural survey baseline",
                    "abstract": "An agricultural survey comparing recall against baseline methods.",
                    "doi": "10.5555/p0.agri",
                    "year": 2024,
                },
                {
                    "title": "Third museum evaluation",
                    "abstract": "Museum benchmark evaluation with high recall.",
                    "doi": "10.5555/p0.third",
                    "year": 2025,
                },
            ],
            raw=b"p0-rapid-screening",
        )
        papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}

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

        # SCR-03 displays [RETRACTED] badge
        nav.get_by_role("button", name="Tìm và nhập bài", exact=True).click()
        expect(page.get_by_role("heading", name="Tìm trên OpenAlex", exact=True)).to_be_visible(timeout=30000)
        expect(page.locator(".mac-retracted-badge")).to_contain_text("[RETRACTED]", timeout=30000)

        # SCR-04 Rapid Screening UX
        nav.get_by_role("button", name="Sàng lọc V1", exact=True).click()
        expect(page.get_by_role("heading", name="Quyết định V1", exact=True)).to_be_visible(timeout=30000)

        # Always-visible PICO & IC/EC criteria panel + highlighted marks + [RETRACTED] + telemetry
        criteria_panel = page.locator(".mac-criteria-panel")
        expect(criteria_panel).to_be_visible(timeout=30000)
        expect(criteria_panel).to_contain_text("heritage museums")
        expect(criteria_panel).to_contain_text("benchmark evaluation")
        expect(criteria_panel).to_contain_text("agricultural survey")
        expect(page.locator("mark[data-kind='pico']").first).to_be_visible()
        expect(page.locator("mark[data-kind='ic']").first).to_be_visible()
        expect(page.locator(".mac-retracted-badge").first).to_contain_text("[RETRACTED]")
        expect(page.get_by_text("0 / 3", exact=True)).to_be_visible()

        # XSS payload escaped, never executed
        assert not dialogs
        assert page.locator("script").evaluate_all(
            "nodes => nodes.some(node => node.textContent.includes('alert(1)'))"
        ) is False

        # Pressing 'i' without explicit reviewer/reason must NOT silently persist
        page.locator("body").evaluate("() => document.activeElement && document.activeElement.blur()")
        page.keyboard.press("i")
        expect(page.locator("[data-testid=stAlert]")).to_be_visible(timeout=15000)
        with open_store(isolated_data_dir) as db:
            assert db.connection.execute("SELECT COUNT(*) FROM screening_decisions").fetchone()[0] == 0

        # Typing 'i' inside an INPUT must NOT trigger hotkey
        page.get_by_label("Người duyệt phím tắt", exact=True).fill("hotkey-reviewer")
        reason_box = page.get_by_label("Lý do phím tắt", exact=True)
        reason_box.fill("Matches ")
        reason_box.focus()
        page.keyboard.press("i")
        expect(reason_box).to_have_value("Matches i")
        with open_store(isolated_data_dir) as db:
            assert db.connection.execute("SELECT COUNT(*) FROM screening_decisions").fetchone()[0] == 0

        # Enable Auto-Advance, blur input, press 'i' -> saves INCLUDE for paper 1 & advances to paper 2
        page.get_by_text("Auto-Advance (tự chuyển bài tiếp theo)", exact=True).click()
        expect(page.get_by_label("Auto-Advance (tự chuyển bài tiếp theo)", exact=True)).to_be_checked()
        page.locator("body").evaluate("() => document.activeElement && document.activeElement.blur()")
        page.keyboard.press("i")

        deadline = time.monotonic() + 15
        decided = []
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                decided = db.connection.execute(
                    "SELECT paper_id, label, reviewer FROM screening_decisions WHERE stage='V1'"
                ).fetchall()
            if len(decided) == 1:
                break
            time.sleep(0.1)
        assert decided == [(papers["Heritage <script>alert(1)</script> QA"], "INCLUDE", "hotkey-reviewer")]
        expect(page.get_by_text("1 / 3", exact=True)).to_be_visible(timeout=15000)
        expect(page.locator(".mac-criteria-panel")).to_be_visible()
        # Auto-advanced to the second paper ("Agricultural survey baseline")
        expect(page.locator("mark[data-kind='ec']").first).to_be_visible(timeout=15000)

        # J / K navigation hotkeys switch papers without writing decisions
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=15000)
        expect(page.locator('[data-stale="true"]')).to_have_count(0, timeout=15000)
        page.locator("body").evaluate("() => document.activeElement && document.activeElement.blur()")
        page.keyboard.press("j")
        expect(page.get_by_text("Third museum evaluation", exact=False).first).to_be_visible(timeout=15000)
        expect(page.get_by_role("button", name="Stop", exact=True)).to_be_hidden(timeout=15000)
        expect(page.locator('[data-stale="true"]')).to_have_count(0, timeout=15000)
        page.locator("body").evaluate("() => document.activeElement && document.activeElement.blur()")
        page.keyboard.press("k")
        expect(page.get_by_text("Agricultural survey baseline", exact=False).first).to_be_visible(timeout=15000)

        # Toggle Bulk View (10-card batch review) and save an EXCLUDE decision for paper 2
        page.get_by_text("Bulk View (xem lô 10 bài)", exact=True).click()
        expect(page.get_by_label("Người duyệt hàng loạt", exact=True)).to_be_visible(timeout=15000)
        page.get_by_label("Người duyệt hàng loạt", exact=True).fill("bulk-reviewer")
        page.get_by_label("Lý do hàng loạt", exact=True).fill("Out of scope agricultural survey")
        expect(page.locator(".mac-retracted-badge").first).to_contain_text("[RETRACTED]")
        page.get_by_role("button", name="EXCLUDE (thẻ)", exact=True).nth(1).click()

        deadline = time.monotonic() + 15
        all_rows = []
        while time.monotonic() < deadline:
            with open_store(isolated_data_dir) as db:
                all_rows = db.connection.execute(
                    "SELECT paper_id, label, reviewer FROM screening_decisions WHERE stage='V1' ORDER BY rowid"
                ).fetchall()
            if len(all_rows) == 2:
                break
            time.sleep(0.1)
        assert all_rows[1] == (papers["Agricultural survey baseline"], "EXCLUDE", "bulk-reviewer")
        expect(page.get_by_text("2 / 3", exact=True)).to_be_visible(timeout=15000)
        assert not external_requests
        assert page.locator('[data-testid="stException"]').count() == 0
    finally:
        app.close()


def test_p0_scr05_scr10_distillations_and_scr13_prisma_svg_downloads(
    page, isolated_data_dir, fake_services, monkeypatch, tmp_path
) -> None:
    content = {
        "profile": "Tùy chỉnh",
        "rq": "What recall was reported on the synthetic benchmark?",
        "pico": {"P": "heritage", "I": "retrieval", "C": "baseline", "O": "recall"},
        "sources": ["synthetic"],
        "search_string": "synthetic",
        "inclusion": ["benchmark"],
        "exclusion": ["excluded"],
        "branches": [{"id": "B1", "description": "benchmark"}],
        "synthesis": {"require_counter_search": False},
    }
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "P0 SCR-05/10/13 E2E")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "lead-reviewer")
        import_records(
            db,
            project,
            revision,
            "synthetic",
            [
                {
                    "title": "Included Heritage Paper",
                    "abstract": "Recall benchmark study.",
                    "doi": "10.5555/inc.1",
                    "year": 2025,
                    "authors": "Jane Doe",
                },
                {
                    "title": "Retracted Companion Paper",
                    "abstract": "Retracted study.",
                    "doi": "10.5555/ret.2",
                    "year": 2024,
                    "authors": "John Roe",
                    "is_retracted": True,
                },
            ],
            raw=b"p0-export-seed",
        )
        papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
        inc_id = papers["Included Heritage Paper"]
        ret_id = papers["Retracted Companion Paper"]

        with pymupdf.open() as pdf:
            pdf.new_page().insert_text((40, 60), QUOTE)
            pdf_bytes = pdf.tobytes()

        decide(db, project, revision, inc_id, "V1", "INCLUDE", "Relevant", "Recall benchmark", "lead-reviewer")
        doc_inc = attach_pdf(db, project, inc_id, pdf_bytes)
        decide(db, project, revision, inc_id, "V2", "INCLUDE", "Verified", QUOTE, "lead-reviewer", page=1)
        ev_id = save_evidence(db, project, revision, inc_id, "Metric", "Recall", doc_inc, 1, QUOTE, "lead-reviewer")

        decide(db, project, revision, ret_id, "V1", "INCLUDE", "Check fulltext", "Retracted study", "lead-reviewer")
        attach_pdf(db, project, ret_id, pdf_bytes)
        decide(db, project, revision, ret_id, "V2", "EXCLUDE", "Retracted paper excluded", QUOTE, "lead-reviewer", page=1)

        with monkeypatch.context() as setup:
            setup.setattr(retrieval, "model_identity", lambda model: "embed-digest")
            setup.setattr(retrieval, "ollama_version", lambda: "runtime")
            setup.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
            retrieval.index_document(db, project, doc_inc, "nomic-embed-text")

        snapshot_id = create_snapshot(db, revision)
        passage_id = evidence_graph._eligible(db, snapshot_id, include_overlaps=True)[2][0][1]
        rag_result = {
            "status": "reviewing",
            "trace_id": "trace-distill-1",
            "claims": [
                {
                    "text": "Benchmark recall reached 0.8.",
                    "citations": [{"passage_id": passage_id, "evidence_id": ev_id, "quote": QUOTE}],
                }
            ],
            "edge_ids": [],
            "distillations": {
                passage_id: {
                    "score": 3,
                    "fact": "Distilled benchmark recall 0.8",
                    "quote": QUOTE,
                    "cached": False,
                }
            },
        }
        with db.connection:
            db.connection.execute(
                """INSERT INTO ai_rag_runs
                   (id,snapshot_id,question,model,model_digest,prompt_hash,passage_ids,result,created_at,runtime)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (
                    "trace-distill-1",
                    snapshot_id,
                    "What recall?",
                    "qwen3.5:4b",
                    "qwen-digest",
                    "prompt-hash",
                    json.dumps([passage_id]),
                    json.dumps(rag_result, ensure_ascii=False),
                    "2026-12-07T00:00:00Z",
                    "runtime",
                ),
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

        # SCR-05 shows [RETRACTED] badge for retracted paper
        nav.get_by_role("button", name="Toàn văn V2", exact=True).click()
        expect(page.get_by_role("heading", name="Toàn văn", exact=True)).to_be_visible(timeout=30000)
        page.get_by_label("Paper", exact=True).click()
        page.get_by_role("option", name="Retracted Companion Paper", exact=True).click()
        expect(page.locator(".mac-retracted-badge")).to_contain_text("[RETRACTED]", timeout=15000)

        # SCR-10 shows [RETRACTED] badge and RCS distillations
        nav.get_by_role("button", name="Tổng hợp", exact=True).click()
        expect(page.get_by_role("heading", name="Nhận định theo câu hỏi nghiên cứu", exact=True)).to_be_visible(timeout=30000)
        expect(page.locator(".mac-retracted-badge")).to_contain_text("[RETRACTED]")
        page.get_by_text("Gợi ý tổng hợp và truy vấn phản chứng", exact=True).click()
        page.get_by_text("Quan hệ bằng chứng và câu trả lời AI", exact=True).click()
        expect(page.get_by_role("heading", name="Chưng cất bằng chứng (RCS)", exact=True)).to_be_visible(timeout=30000)
        expect(page.get_by_text("Điểm: 3/3 — Distilled benchmark recall 0.8", exact=False)).to_be_visible()
        expect(page.get_by_text("> " + QUOTE, exact=True).first).to_be_visible()

        # SCR-13 shows [RETRACTED], stopping_telemetry, inline PRISMA SVG, and 1-click downloads
        nav.get_by_role("button", name="Xuất hồ sơ", exact=True).click()
        expect(page.get_by_role("heading", name="Hồ sơ nghiên cứu", exact=True)).to_be_visible(timeout=30000)
        expect(page.locator(".mac-retracted-badge")).to_contain_text("[RETRACTED]")
        expect(page.get_by_text("2 / 2", exact=True)).to_be_visible()

        prisma_img = page.locator('img[src^="data:image/svg+xml;base64,"]')
        expect(prisma_img).to_be_visible(timeout=30000)
        assert prisma_img.evaluate("img => img.complete && img.naturalWidth > 0")

        with page.expect_download(timeout=30000) as svg_dl:
            page.get_by_role("button", name="Tải sơ đồ PRISMA (.svg)", exact=True).click()
        svg_path = tmp_path / "prisma-flow.svg"
        svg_dl.value.save_as(svg_path)
        svg_root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
        assert svg_root.tag == "{http://www.w3.org/2000/svg}svg"

        with page.expect_download(timeout=30000) as ris_dl:
            page.get_by_role("button", name="Tải danh sách nhận (.ris)", exact=True).click()
        ris_path = tmp_path / "03_final_included.ris"
        ris_dl.value.save_as(ris_path)
        ris_entries = rispy.loads(ris_path.read_text(encoding="utf-8"))
        assert len(ris_entries) == 1
        assert ris_entries[0]["title"] == "Included Heritage Paper"

        with page.expect_download(timeout=30000) as bib_dl:
            page.get_by_role("button", name="Tải danh sách nhận (.bib)", exact=True).click()
        bib_path = tmp_path / "03_final_included.bib"
        bib_dl.value.save_as(bib_path)
        bib_lib = bibtexparser.parse_string(bib_path.read_text(encoding="utf-8"))
        assert not bib_lib.failed_blocks
        assert len(bib_lib.entries) == 1
        assert bib_lib.entries[0].fields_dict["title"].value == "Included Heritage Paper"

        assert not external_requests
        assert page.locator('[data-testid="stException"]').count() == 0
    finally:
        app.close()
