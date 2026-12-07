"""Integration tests for P0-1 per-passage RCS distillation and <think>-resilient JSON repair."""

from __future__ import annotations

import json
import httpx
import pymupdf
import pytest

from slr_engine.ai import evidence_graph, rag, reranking, retrieval
from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.extraction.documents import attach_pdf
from slr_engine.workflows.extraction.evidence import save_evidence
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import list_papers
from tests.integration.test_acceptance_core import QUOTE, study, included_paper


def test_distill_passages_think_tags_caching_and_quote_verification(
    isolated_data_dir, fake_services, monkeypatch
) -> None:
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Distillation test")
        p1_text = "Header line.\nRecall   was\n  0.80 on synthetic benchmark."
        p2_text = "Unrelated background paragraph about irrigation."
        p3_text = "Another synthetic passage with precision 0.90."
        # Insert stub rows in ai_passages so FK constraint on ai_passage_distillations is satisfied.
        with db.connection:
            db.connection.execute(
                "INSERT INTO papers(id,project_id,title,abstract,doi,year,authors,metadata) VALUES (?,?,?,?,?,?,?,?)",
                ("paper1", project, "Paper 1", "Abs", None, 2025, "[]", "{}"),
            )
            db.connection.execute(
                "INSERT INTO documents(id,paper_id,path,sha256,status,pages,created_at) VALUES (?,?,?,?,?,?,?)",
                ("doc1", "paper1", "stub.pdf", "sha", "parsed", json.dumps([p1_text]), "2025-01-01T00:00:00Z"),
            )
            for pid, txt in (("p1", p1_text), ("p2", p2_text), ("p3", p3_text)):
                db.connection.execute(
                    "INSERT INTO ai_passages(id,project_id,paper_id,document_id,text_hash,page,start_offset,end_offset,text) VALUES (?,?,?,?,?,?,?,?,?)",
                    (pid, project, "paper1", "doc1", f"h-{pid}", 1, 0, len(txt), txt),
                )

        tags = {"json": {"models": [{"name": "qwen3.5:4b", "digest": "qwen-digest"}]}}
        fake_services.enqueue("GET", "/api/tags", *([tags] * 10))
        fake_services.enqueue(
            "POST",
            "/api/generate",
            # p1: <think> + code fence + whitespace-collapsed quote that must map back to exact slice
            {
                "json": {
                    "response": (
                        "<think>Analyzing p1</think>\n```json\n"
                        '{"score": 3, "fact": "Recall reached 0.80.", "quote": "Recall was 0.80"}'
                        "\n```"
                    )
                }
            },
            # p2: score=0 noise
            {"json": {"response": '<think>noise</think>{"score": 0, "fact": "Unrelated", "quote": ""}'}},
            # p3: score>0 with invented quote not in p3_text -> rejected / excluded
            {"json": {"response": '{"score": 2, "fact": "Invented fact", "quote": "nonexistent invented quote"}'}},
        )

        distilled = reranking.distill_passages(db, project, "What recall?", ["p1", "p2", "p3"], "qwen3.5:4b")
        assert set(distilled.keys()) == {"p1", "p2"}
        assert distilled["p1"]["score"] == 3
        assert distilled["p1"]["fact"] == "Recall reached 0.80."
        assert distilled["p1"]["quote"] == "Recall   was\n  0.80"
        assert distilled["p1"]["quote"] in p1_text
        assert distilled["p1"]["cached"] is False
        assert distilled["p2"]["score"] == 0
        assert distilled["p2"]["quote"] == ""
        assert "p3" not in distilled

        # Cache rows persisted only for valid p1 and p2
        cached_count = db.connection.execute(
            "SELECT COUNT(*) FROM ai_passage_distillations WHERE project_id=?", (project,)
        ).fetchone()[0]
        assert cached_count == 2

        # Second call for p1, p2 must hit SQLite cache with zero /api/generate calls
        gen_before = sum(1 for r in fake_services.requests if r["path"] == "/api/generate")
        cached_distilled = reranking.distill_passages(db, project, "What recall?", ["p1", "p2"], "qwen3.5:4b")
        gen_after = sum(1 for r in fake_services.requests if r["path"] == "/api/generate")
        assert gen_before == gen_after
        assert cached_distilled["p1"]["cached"] is True
        assert cached_distilled["p1"]["quote"] == "Recall   was\n  0.80"
        assert cached_distilled["p2"]["cached"] is True

        # Strict rejection on invalid JSON in distill_passages and rerank
        fake_services.enqueue("POST", "/api/generate", {"json": {"response": "<think>oops</think>not valid json"}})
        with pytest.raises(ValueError):
            reranking.distill_passages(db, project, "What recall?", ["p3"], "qwen3.5:4b")

        fake_services.enqueue(
            "POST",
            "/api/generate",
            {"json": {"response": "<think>thinking</think>\n```json\n{\"score\": 3}\n```"}},
            {"json": {"response": "not valid json"}},
        )
        rerank_res = reranking.rerank(db, project, "What recall?", ["p1", "p2"], "qwen3.5:4b", include_details=True)
        assert rerank_res["fallback_reason"] is not None
        assert rerank_res["passage_ids"] == ["p1", "p2"]


def test_draft_answer_with_distill_drops_noise_preserves_dual_containment(
    study, fake_services, monkeypatch
) -> None:
    db, project, revision, _ = study
    paper1, doc1 = included_paper(study)
    paper2 = next(row["id"] for row in list_papers(db, project, revision) if row["id"] != paper1)
    title2 = next(row["title"] for row in list_papers(db, project, revision) if row["id"] == paper2)
    decide(db, project, revision, paper2, "V1", "INCLUDE", "Synthetic", title2, "researcher")
    noise_quote = "Background irrigation scheduling details for unrelated domain."
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((40, 60), noise_quote)
        doc2 = attach_pdf(db, project, paper2, pdf.tobytes())
    decide(db, project, revision, paper2, "V2", "INCLUDE", "Synthetic", noise_quote, "researcher", page=1)

    ev1 = save_evidence(db, project, revision, paper1, "Metric", "Recall", doc1, 1, QUOTE, "researcher")
    ev2 = save_evidence(db, project, revision, paper2, "Metric", "Irrigation", doc2, 1, noise_quote, "researcher")

    monkeypatch.setattr(retrieval, "model_identity", lambda model: "embed-digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, doc1, "embedding")
    retrieval.index_document(db, project, doc2, "embedding")
    snapshot = create_snapshot(db, revision)

    eligible = evidence_graph._eligible(db, snapshot, include_overlaps=True)[2]
    p_rel = next(pid for eid, pid, _ in eligible if eid == ev1)
    p_noise = next(pid for eid, pid, _ in eligible if eid == ev2)

    tags = {"json": {"models": [{"name": "qwen3.5:4b", "digest": "qwen-digest"},
                                {"name": "embedding", "digest": "embed-digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 20))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 20))
    fake_services.enqueue("POST", "/api/embed", {"json": {"embeddings": [[1.0]]}})

    # Capture synthesis prompt payload to verify compact distilled_evidence + noise drop
    captured_prompts: list[str] = []
    real_post = httpx.post

    def spy_post(url, *args, **kwargs):
        if url.endswith("/api/generate"):
            captured_prompts.append(kwargs["json"]["prompt"])
        return real_post(url, *args, **kwargs)

    monkeypatch.setattr(rag.httpx, "post", spy_post)
    monkeypatch.setattr(reranking, "rerank", reranking.rerank)

    # Order from retrieval/rerank: p_rel and p_noise
    monkeypatch.setattr(
        rag,
        "rerank",
        lambda db, proj, rq, ids, model, **kw: {"passage_ids": [p_rel, p_noise], "original_order": ids},
    )

    synth_payload = {
        "claims": [
            {
                "text": "Benchmark recall was 0.8.",
                "citations": [{"passage_id": p_rel, "evidence_id": ev1, "quote": QUOTE}],
            },
            {
                "text": "Invented citation should fail dual containment.",
                "citations": [{"passage_id": p_rel, "evidence_id": ev1, "quote": "Invented quote not in passage"}],
            },
        ]
    }
    fake_services.enqueue(
        "POST",
        "/api/generate",
        # Distillation for p_rel
        {"json": {"response": f'<think>relevant</think>{{"score": 3, "fact": "Recall is 0.8", "quote": "{QUOTE}"}}'}},
        # Distillation for p_noise
        {"json": {"response": '{"score": 0, "fact": "Unrelated noise", "quote": ""}'}},
        # Synthesis response wrapped in <think> + code fence
        {"json": {"response": f"<think>synth</think>\n```json\n{json.dumps(synth_payload)}\n```"}},
    )

    res = rag.draft_answer(db, snapshot, "Recall benchmark", "qwen3.5:4b", 5, distill=True)
    assert res["status"] == "reviewing"
    assert res["reranked_order"] == [p_rel]
    assert len(res["claims"]) == 1
    assert res["invalid_claims"] == 1
    assert res["claims"][0]["citations"][0] == {"passage_id": p_rel, "evidence_id": ev1, "quote": QUOTE}
    assert set(res["distillations"].keys()) == {p_rel, p_noise}
    assert res["distillations"][p_rel]["score"] == 3
    assert res["distillations"][p_noise]["score"] == 0

    # Verify ai_rag_runs persisted distillations JSON
    saved = json.loads(
        db.connection.execute("SELECT result FROM ai_rag_runs WHERE id=?", (res["trace_id"],)).fetchone()[0]
    )
    assert saved["distillations"][p_rel]["fact"] == "Recall is 0.8"

    # Verify synthesis prompt packed distilled_evidence alongside text and dropped p_noise
    assert len(captured_prompts) == 3
    prompt_body = json.loads(captured_prompts[-1].split("\n", 1)[1])
    assert [p["id"] for p in prompt_body["passages"]] == [p_rel]
    packed = prompt_body["passages"][0]
    assert packed["text"]
    assert packed["distilled_evidence"]["score"] == 3
    assert packed["distilled_evidence"]["fact"] == "Recall is 0.8"
    assert packed["distilled_evidence"]["quote"] == QUOTE
    assert packed["distilled_evidence"]["approved_evidence"] == [{"evidence_id": ev1, "quote": QUOTE}]


def test_draft_answer_all_zero_distillation_returns_insufficient(study, fake_services, monkeypatch) -> None:
    db, project, revision, _ = study
    paper, doc = included_paper(study)
    save_evidence(db, project, revision, paper, "Metric", "Recall", doc, 1, QUOTE, "researcher")
    monkeypatch.setattr(retrieval, "model_identity", lambda model: "embed-digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, doc, "embedding")
    snapshot = create_snapshot(db, revision)
    p_id = evidence_graph._eligible(db, snapshot, include_overlaps=True)[2][0][1]

    tags = {"json": {"models": [{"name": "qwen3.5:4b", "digest": "qwen-digest"},
                                {"name": "embedding", "digest": "embed-digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 10))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 10))
    fake_services.enqueue("POST", "/api/embed", {"json": {"embeddings": [[1.0]]}})
    monkeypatch.setattr(
        rag,
        "rerank",
        lambda db, proj, rq, ids, model, **kw: {"passage_ids": [p_id], "original_order": ids},
    )
    fake_services.enqueue(
        "POST",
        "/api/generate",
        {"json": {"response": '{"score": 0, "fact": "Irrelevant", "quote": ""}'}},
    )

    res = rag.draft_answer(db, snapshot, "Unrelated question", "qwen3.5:4b", 5, distill=True)
    assert res["status"] == "insufficient_evidence"
    assert res["claims"] == []
    assert res["reranked_order"] == []
    assert res["distillations"][p_id]["score"] == 0
    # Synthesis /api/generate was NOT called (only 1 generate request for distillation)
    assert sum(1 for r in fake_services.requests if r["path"] == "/api/generate") == 1


def test_draft_answer_auto_threshold_and_unpatched_ollama_guard(study, fake_services, monkeypatch) -> None:
    db, project, revision, _ = study
    paper, _ = included_paper(study)
    # Build a long multi-page PDF exceeding 3000 chars total across retrieved passages
    long_pages = []
    for idx in range(4):
        pad = f"Page {idx + 1} " + ("synthetic heritage measurement data " * 55)
        if idx == 0:
            pad = QUOTE + "\n" + pad
        long_pages.append(pad)
    with pymupdf.open() as pdf:
        for text in long_pages:
            page = pdf.new_page()
            assert page.insert_textbox(pymupdf.Rect(30, 30, 560, 800), text, fontsize=7) >= 0
        long_doc = attach_pdf(db, project, paper, pdf.tobytes())
    decide(db, project, revision, paper, "V2", "INCLUDE", "Long doc", QUOTE, "researcher", page=1)
    ev = save_evidence(db, project, revision, paper, "Metric", "Recall", long_doc, 1, QUOTE, "researcher")

    monkeypatch.setattr(retrieval, "model_identity", lambda model: "embed-digest")
    monkeypatch.setattr(retrieval, "ollama_version", lambda: "runtime")
    monkeypatch.setattr(retrieval, "_embeddings", lambda model, texts: [[1.0] for _ in texts])
    retrieval.index_document(db, project, long_doc, "embedding")
    snapshot = create_snapshot(db, revision)
    eligible_passages = [pid for eid, pid, _ in evidence_graph._eligible(db, snapshot, include_overlaps=True)[2] if eid == ev]
    assert len(eligible_passages) >= 1

    # 1) Total chars > 3000 -> auto-mode triggers distillation
    tags = {"json": {"models": [{"name": "qwen3.5:4b", "digest": "qwen-digest"},
                                {"name": "embedding", "digest": "embed-digest"}]}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 20))
    fake_services.enqueue("GET", "/api/version", *([{"json": {"version": "runtime"}}] * 20))
    fake_services.enqueue("POST", "/api/embed", {"json": {"embeddings": [[1.0]]}})
    # Restrict ranked to 3 passages whose combined text > 3000 chars
    all_pids = [
        r[0] for r in db.connection.execute(
            "SELECT id FROM ai_passages WHERE document_id=? ORDER BY page, start_offset", (long_doc,)
        ).fetchall()
    ]
    # Make sure selected passages have > 3000 chars total and include eligible_passages[0]
    p_first = eligible_passages[0]
    extra_pids = [pid for pid in all_pids if pid != p_first][:3]
    selected_pids = [p_first] + extra_pids
    # Save evidence for extra_pids across distinct schema fields so _eligible includes all of them
    extra_fields = ["Tool/LLM", "Dataset", "Đối chứng"]
    for idx_pid, pid in enumerate(extra_pids):
        pg, txt = db.connection.execute("SELECT page, text FROM ai_passages WHERE id=?", (pid,)).fetchone()
        snippet = txt[:40]
        save_evidence(db, project, revision, paper, extra_fields[idx_pid], f"Val {pg}", long_doc, pg, snippet, "researcher")
    snapshot2 = create_snapshot(db, revision)
    total_chars = sum(
        len(db.connection.execute("SELECT text FROM ai_passages WHERE id=?", (pid,)).fetchone()[0])
        for pid in selected_pids
    )
    assert total_chars > 3000

    monkeypatch.setattr(
        rag,
        "rerank",
        lambda db, proj, rq, ids, model, **kw: {"passage_ids": selected_pids, "original_order": ids},
    )
    distill_responses = [
        {"json": {"response": json.dumps({"score": 3, "fact": "Recall 0.8", "quote": QUOTE})}}
    ] + [
        {"json": {"response": json.dumps({"score": 0, "fact": "Noise", "quote": ""})}}
        for _ in extra_pids
    ]
    synth_resp = {
        "json": {
            "response": json.dumps(
                {"claims": [{"text": "Recall is 0.8.", "citations": [{"passage_id": p_first, "evidence_id": ev, "quote": QUOTE}]}]}
            )
        }
    }
    fake_services.enqueue("POST", "/api/generate", *distill_responses, synth_resp)

    res_auto = rag.draft_answer(db, snapshot2, "Recall benchmark", "qwen3.5:4b", len(selected_pids))
    assert res_auto["status"] == "reviewing"
    assert "distillations" in res_auto
    assert res_auto["reranked_order"] == [p_first]

    # 2) Auto-mode with short threshold (<3000 chars -> skipped):
    fake_services.enqueue("POST", "/api/generate", synth_resp)
    res_short = rag.draft_answer(
        db, snapshot2, "Recall benchmark", "qwen3.5:4b", 1, distill_threshold_chars=999999
    )
    assert res_short["status"] == "reviewing"
    assert "distillations" not in res_short

    # 3) Auto-mode when SLR_OLLAMA_BASE_URL is unset (RuntimeError in endpoints.ollama_base()):
    #    rag.ollama_base is patched, reranking.ollama_base is unpatched -> graceful warning + synthesis succeeds.
    monkeypatch.delenv("SLR_OLLAMA_BASE_URL", raising=False)
    monkeypatch.setattr(rag, "ollama_base", lambda: fake_services.url)
    monkeypatch.setattr(rag, "model_identity", lambda model: "qwen-digest")
    monkeypatch.setattr(rag, "ollama_version", lambda: "runtime")
    fake_services.enqueue("POST", "/api/generate", synth_resp)
    res_unpatched = rag.draft_answer(db, snapshot2, "Recall benchmark", "qwen3.5:4b", len(selected_pids))
    assert res_unpatched["status"] == "reviewing"
    assert "distillations" not in res_unpatched
    assert res_unpatched.get("warnings")
