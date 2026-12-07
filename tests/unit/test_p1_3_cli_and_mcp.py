"""Unit tests for P1-3 deterministic Click CLI and local-only stdio MCP server."""

from __future__ import annotations

import io
import json
import socket
import tomllib
import zipfile
from pathlib import Path

from click.testing import CliRunner
import pymupdf
import pytest

from slr_engine import cli as cli_mod
from slr_engine import mcp_server
from slr_engine.core.store import open_store


def _build_pdf_bytes(pages_text: list[str]) -> bytes:
    with pymupdf.open() as doc:
        for text in pages_text:
            page = doc.new_page(width=595.0, height=842.0)
            page.insert_text((72, 72), text, fontsize=11)
        return doc.tobytes()


def _invoke_json(runner: CliRunner, data_dir: Path, args: list[str], *, input_text: str | None = None, expect_ok: bool = True):
    res = runner.invoke(
        cli_mod.cli,
        ["--data-dir", str(data_dir), "--json", *args],
        input=input_text,
    )
    if expect_ok:
        assert res.exit_code == 0, f"Unexpected exit {res.exit_code}: {res.output}"
    else:
        assert res.exit_code != 0, f"Expected non-zero exit: {res.output}"
    payload = json.loads(res.output)
    assert payload["ok"] is expect_ok
    if expect_ok:
        assert "warnings" in payload
    else:
        assert isinstance(payload.get("error"), str) and payload["error"]
    return payload


def _valid_protocol(rq: str = "How does local SLR CLI behave?") -> dict:
    return {
        "profile": "Tùy chỉnh",
        "rq": rq,
        "pico": {"P": "Software engineering studies", "I": "Deterministic CLI", "C": "Manual UI", "O": "Reproducibility"},
        "sources": ["OpenAlex"],
        "search_string": '("systematic review" AND reproducibility)',
        "inclusion": ["Peer-reviewed empirical study"],
        "exclusion": ["Non-English opinion piece"],
        "branches": [{"id": "B1", "description": "Empirical SLR tooling"}],
        "snowballing": {"enabled": False},
        "synthesis": {"require_counter_search": False},
        "crosscheck": {"v1_ratio": 0.0, "evidence_ratio": 0.0, "evidence_min_papers": 0},
        "quality_gates": {"min_papers": 1, "tool_ratio": 0.0, "numeric_ratio": 0.0, "limitations_ratio": 0.0, "require_metric": False},
        "evidence_fields": [
            {"name": "Tool/LLM", "type": "text"},
            {"name": "Metric", "type": "text"},
        ],
    }


def test_pyproject_scripts_and_no_forbidden_deps():
    pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
    parsed = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    scripts = parsed["project"]["scripts"]
    assert scripts["slr"] == "slr_engine.cli:main"
    assert scripts["slr-mcp"] == "slr_engine.mcp_server:main"
    deps = " ".join(parsed["project"]["dependencies"]).lower()
    for forbidden in ("typer", "mcp", "openpyxl", "ftfy"):
        assert forbidden not in deps


def test_cli_end_to_end_json_envelope_and_gates(isolated_data_dir: Path, tmp_path: Path):
    runner = CliRunner()
    data_dir = isolated_data_dir

    # 1. Status on empty workspace -> create_project
    st0 = _invoke_json(runner, data_dir, ["status"])
    assert st0["data"]["recommended_action"] == "create_project"

    # 2. Project create & list
    proj = _invoke_json(runner, data_dir, ["project", "create", "CLI Review"])
    project_id = proj["data"]["project_id"]
    plist = _invoke_json(runner, data_dir, ["project", "list"])
    assert len(plist["data"]) == 1
    assert plist["data"][0]["id"] == project_id

    st1 = _invoke_json(runner, data_dir, ["status", "--project-id", project_id])
    assert st1["data"]["recommended_action"] == "create_protocol"

    # 3. Protocol validate, save-draft, require_frozen check, approve
    proto_file = tmp_path / "protocol.json"
    proto_file.write_text(json.dumps(_valid_protocol()), encoding="utf-8")
    val = _invoke_json(runner, data_dir, ["protocol", "validate", "--file", str(proto_file)])
    assert val["data"]["valid"] is True

    draft = _invoke_json(runner, data_dir, ["protocol", "save-draft", "--project-id", project_id, "--file", str(proto_file)])
    revision = draft["data"]["revision"]

    st2 = _invoke_json(runner, data_dir, ["status", "--project-id", project_id])
    assert st2["data"]["recommended_action"] == "approve_protocol"

    # Importing records against an unapproved draft must fail with JSON error envelope (require_frozen gate)
    csv_file = tmp_path / "records.csv"
    csv_file.write_text(
        "title,abstract,doi,year,authors\n"
        "Deterministic CLI for SLR,We evaluate a deterministic CLI achieving 95% repeatability.,10.1000/cli1,2025,Alice Smith\n",
        encoding="utf-8",
    )
    unfrozen_err = _invoke_json(
        runner,
        data_dir,
        [
            "search", "import-file",
            "--project-id", project_id,
            "--revision", revision,
            "--source", "OpenAlex",
            "--file", str(csv_file),
            "--format", "csv",
        ],
        expect_ok=False,
    )
    assert "protocol" in unfrozen_err["error"].lower()

    # Approve protocol
    approved = _invoke_json(runner, data_dir, ["protocol", "approve", revision, "--actor", "Alice"])
    assert approved["data"]["status"] == "approved"

    # 4. Search lint, translate, import-file, papers
    lint = _invoke_json(runner, data_dir, ["search", "lint", '("systematic review" AND reproducibility)'])
    assert lint["data"]["valid"] is True
    trans = _invoke_json(runner, data_dir, ["search", "translate", '("systematic review" AND reproducibility)', "--target", "pubmed"])
    assert "AND" in trans["data"]["translated"]

    imported = _invoke_json(
        runner,
        data_dir,
        [
            "search", "import-file",
            "--project-id", project_id,
            "--revision", revision,
            "--source", "OpenAlex",
            "--file", str(csv_file),
        ],
    )
    assert imported["data"]["created"] == 1

    papers = _invoke_json(runner, data_dir, ["search", "papers", "--project-id", project_id, "--revision", revision])
    assert len(papers["data"]) == 1
    paper_id = papers["data"][0]["id"]

    # 5. Screen V1 + attach PDF + Screen V2
    st3 = _invoke_json(runner, data_dir, ["status", "--project-id", project_id, "--revision", revision])
    assert st3["data"]["recommended_action"] == "screen_v1"

    v1 = _invoke_json(
        runner,
        data_dir,
        [
            "screen", "decide",
            "--project-id", project_id,
            "--revision", revision,
            "--paper-id", paper_id,
            "--stage", "V1",
            "--label", "INCLUDE",
            "--reason", "Matches B1",
            "--quote", "deterministic CLI achieving 95% repeatability",
            "--reviewer", "Alice",
        ],
    )
    assert v1["data"]["label"] == "INCLUDE"

    pdf_file = tmp_path / "paper.pdf"
    pdf_file.write_bytes(_build_pdf_bytes(["Deterministic CLI for SLR\nAlice Smith\nTool slr-cli achieved 95% repeatability."]))
    attached = _invoke_json(
        runner,
        data_dir,
        ["documents", "attach", "--project-id", project_id, "--paper-id", paper_id, "--file", str(pdf_file)],
    )
    doc_id = attached["data"]["document_id"]
    assert attached["data"]["status"] == "parsed"

    sanity = _invoke_json(
        runner,
        data_dir,
        ["documents", "sanity-check", "--paper-id", paper_id, "--document-id", doc_id],
    )
    assert sanity["data"]["warnings"] == []

    v2 = _invoke_json(
        runner,
        data_dir,
        [
            "screen", "decide",
            "--project-id", project_id,
            "--revision", revision,
            "--paper-id", paper_id,
            "--stage", "V2",
            "--label", "INCLUDE",
            "--reason", "Full text verified",
            "--quote", "Tool slr-cli achieved 95% repeatability.",
            "--near-rq", "P,I,O",
            "--page", "1",
            "--reviewer", "Alice",
        ],
    )
    assert v2["data"]["label"] == "INCLUDE"

    # 6. Evidence save enforces verbatim quote gate
    bad_ev = _invoke_json(
        runner,
        data_dir,
        [
            "evidence", "save",
            "--project-id", project_id,
            "--revision", revision,
            "--paper-id", paper_id,
            "--field", "Tool/LLM",
            "--value", "slr-cli",
            "--document-id", doc_id,
            "--page", "1",
            "--quote", "THIS QUOTE DOES NOT EXIST IN PDF",
            "--reviewer", "Alice",
        ],
        expect_ok=False,
    )
    assert "nguyên văn" in bad_ev["error"].lower() or "quote" in bad_ev["error"].lower()

    ev1 = _invoke_json(
        runner,
        data_dir,
        [
            "evidence", "save",
            "--project-id", project_id,
            "--revision", revision,
            "--paper-id", paper_id,
            "--field", "Tool/LLM",
            "--value", "slr-cli",
            "--document-id", doc_id,
            "--page", "1",
            "--quote", "Tool slr-cli achieved 95% repeatability.",
            "--reviewer", "Alice",
        ],
    )
    ev1_id = ev1["data"]["evidence_id"]

    xlsx_out = tmp_path / "evidence.xlsx"
    _invoke_json(
        runner,
        data_dir,
        ["evidence", "export-xlsx", "--project-id", project_id, "--revision", revision, "--output", str(xlsx_out)],
    )
    assert xlsx_out.is_file() and xlsx_out.stat().st_size > 0

    # 7. Synthesis claim + RoB rubric
    claim = _invoke_json(
        runner,
        data_dir,
        [
            "synthesis", "save-claim",
            "--project-id", project_id,
            "--revision", revision,
            "--rq", "How does local SLR CLI behave?",
            "--claim", "slr-cli demonstrates repeatable execution.",
            "--evidence-ids", ev1_id,
            "--reviewer", "Alice",
        ],
    )
    assert claim["data"]["claim_id"]

    rob_payload = {
        "D1_randomization": {"judgment": "LOW", "evidence_ids": [ev1_id]},
        "D2_deviations": {"judgment": "LOW", "evidence_ids": [ev1_id]},
        "D3_missing_data": {"judgment": "LOW", "evidence_ids": [ev1_id]},
        "D4_measurement": {"judgment": "LOW", "evidence_ids": [ev1_id]},
        "D5_selection": {"judgment": "LOW", "evidence_ids": [ev1_id]},
    }
    rob = _invoke_json(
        runner,
        data_dir,
        [
            "synthesis", "save-rubric",
            "--project-id", project_id,
            "--revision", revision,
            "--paper-id", paper_id,
            "--framework", "ROB2",
            "--content-json", json.dumps(rob_payload),
            "--reviewer", "Alice",
        ],
    )
    assert rob["data"]["framework"] == "ROB2"

    # 8. Export snapshot + prisma-svg + zip bundle
    snap = _invoke_json(runner, data_dir, ["export", "snapshot", "--revision", revision])
    snapshot_id = snap["data"]["snapshot_id"]

    svg_out = tmp_path / "prisma.svg"
    _invoke_json(runner, data_dir, ["export", "prisma-svg", "--snapshot-id", snapshot_id, "--output", str(svg_out)])
    assert "<svg" in svg_out.read_text(encoding="utf-8")

    zip_out = tmp_path / "bundle.zip"
    _invoke_json(
        runner,
        data_dir,
        ["export", "bundle", "--snapshot-id", snapshot_id, "--kind", "draft", "--output", str(zip_out)],
    )
    with zipfile.ZipFile(zip_out) as zf:
        names = set(zf.namelist())
        assert "prisma-flow.svg" in names
        assert "03_final_included.ris" in names
        assert "03_final_included.bib" in names
        assert "rob-stoplight.svg" in names


def test_cli_usage_error_and_repl(isolated_data_dir: Path):
    runner = CliRunner()
    # Usage error with --json still emits JSON error envelope and non-zero exit
    err = _invoke_json(runner, isolated_data_dir, ["project", "create"], expect_ok=False)
    assert "title" in err["error"].lower() or "missing" in err["error"].lower()

    # Interactive REPL using shlex.split handles quotes, error recovery, and exit
    repl_input = (
        'project create "REPL Project"\n'
        "project unknown-subcommand\n"
        "project list\n"
        "exit\n"
    )
    res = runner.invoke(
        cli_mod.cli,
        ["--data-dir", str(isolated_data_dir), "--json", "repl"],
        input=repl_input,
    )
    assert res.exit_code == 0, res.output
    lines = [json.loads(line) for line in res.output.strip().splitlines() if line.strip()]
    assert len(lines) == 3
    assert lines[0]["ok"] is True
    assert lines[0]["data"]["title"] == "REPL Project"
    assert lines[1]["ok"] is False
    assert lines[2]["ok"] is True
    assert len(lines[2]["data"]) == 1


def _seed_workspace_for_mcp(data_dir: Path) -> dict[str, str]:
    from slr_engine.ai.retrieval import index_document
    from slr_engine.workflows.extraction.documents import attach_pdf
    from slr_engine.workflows.extraction.evidence import save_evidence
    from slr_engine.workflows.protocol import approve_protocol, save_draft
    from slr_engine.workflows.reporting.snapshot import create_snapshot
    from slr_engine.workflows.screening.screening import decide
    from slr_engine.workflows.search.discovery import import_records, list_papers
    from slr_engine.core.store import create_project

    with open_store(data_dir) as db:
        project_id = create_project(db, "MCP Project")
        revision = save_draft(db, project_id, _valid_protocol("How does MCP hybrid search work?"))
        approve_protocol(db, revision, "Alice")
        import_records(
            db,
            project_id,
            revision,
            "OpenAlex",
            [
                {
                    "title": "MCP Hybrid Retrieval Paper",
                    "abstract": "We study BM25 lexical retrieval over local SQLite passages.",
                    "doi": "10.1000/mcp1",
                    "year": "2025",
                    "authors": ["Alice Smith"],
                },
                {
                    "title": "Second Control Paper",
                    "abstract": "Control study with baseline comparison.",
                    "doi": "10.1000/mcp2",
                    "year": "2024",
                    "authors": ["Bob Jones"],
                },
            ],
            raw=b"mcp-seed",
        )
        papers = list_papers(db, project_id, revision)
        p1, p2 = papers[0]["id"], papers[1]["id"]
        decide(
            db, project_id, revision, p1, "V1", "INCLUDE",
            "Relevant retrieval paper", "BM25 lexical retrieval", "Alice",
        )
        doc_id = attach_pdf(
            db, project_id, p1,
            _build_pdf_bytes(["MCP Hybrid Retrieval Paper\nAlice Smith\nBM25 lexical retrieval achieves 0.92 recall."]),
        )
        # Index lexically (embedding fails gracefully in offline without Ollama -> lexical FTS5 works!)
        try:
            index_document(db, project_id, doc_id, "nomic-embed-text")
        except (RuntimeError, ValueError):
            pass
        decide(
            db, project_id, revision, p1, "V2", "INCLUDE",
            "Full text included", "BM25 lexical retrieval achieves 0.92 recall.", "Alice",
            near_rq=["P", "I", "O"], page=1,
        )
        save_evidence(
            db, project_id, revision, p1, "Metric", "Recall=0.92",
            doc_id, 1, "BM25 lexical retrieval achieves 0.92 recall.", "Alice",
        )
        snapshot_id = create_snapshot(db, revision)
    return {
        "project_id": project_id,
        "revision": revision,
        "paper_1": p1,
        "paper_2": p2,
        "document_id": doc_id,
        "snapshot_id": snapshot_id,
    }


def test_mcp_stdio_jsonl_and_ai_separation_and_no_sockets(isolated_data_dir: Path, monkeypatch: pytest.MonkeyPatch):
    seeded = _seed_workspace_for_mcp(isolated_data_dir)

    # Guard against any network socket creation during MCP execution
    def _forbid_socket(*args, **kwargs):
        raise AssertionError("mcp_server must never open network sockets")

    monkeypatch.setattr(socket, "socket", _forbid_socket)

    # Stub Ollama identity lookups so queue_v1 / queue_rag stay 100% socket-free
    monkeypatch.setattr("slr_engine.workflows.screening.automation.model_identity", lambda m: "sha256:fake-model")
    monkeypatch.setattr("slr_engine.workflows.screening.automation.ollama_version", lambda: "0.5.0")
    monkeypatch.setattr("slr_engine.ai.rag.model_identity", lambda m: "sha256:fake-model")
    monkeypatch.setattr("slr_engine.ai.rag.ollama_version", lambda: "0.5.0")

    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "slr_status", "arguments": {"project_id": seeded["project_id"], "revision": seeded["revision"]}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "slr_prisma", "arguments": {"snapshot_id": seeded["snapshot_id"]}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "slr_readiness", "arguments": {"snapshot_id": seeded["snapshot_id"]}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "slr_hybrid_search", "arguments": {"project_id": seeded["project_id"], "revision": seeded["revision"], "rq": "BM25 lexical retrieval", "k": 3}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "slr_queue_v1", "arguments": {"project_id": seeded["project_id"], "revision": seeded["revision"], "mode": "pilot", "model": "qwen3.5:4b"}}},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "slr_queue_rag", "arguments": {"snapshot_id": seeded["snapshot_id"], "rq": "What recall was achieved?", "model": "qwen3.5:4b", "k": 3}}},
        {"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "unknown_tool", "arguments": {}}},
    ]
    stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout_buf = io.StringIO()

    with open_store(isolated_data_dir) as db:
        before_decisions = db.connection.execute("SELECT COUNT(*) FROM screening_decisions").fetchone()[0]
        before_evidence = db.connection.execute("SELECT COUNT(*) FROM evidence_values").fetchone()[0]
        before_claims = db.connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0]

    mcp_server.serve_stdio(stdin=stdin_buf, stdout=stdout_buf, data_dir=isolated_data_dir)

    responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    # Notification id=None omitted -> 9 responses for ids 1..9
    assert [r["id"] for r in responses] == [1, 2, 3, 4, 5, 6, 7, 8, 9]

    # initialize
    assert responses[0]["result"]["serverInfo"]["name"] == "slr-engine"
    # tools/list
    tool_names = {t["name"] for t in responses[1]["result"]["tools"]}
    assert tool_names == {
        "slr_status",
        "slr_prisma",
        "slr_readiness",
        "slr_hybrid_search",
        "slr_queue_v1",
        "slr_queue_rag",
    }

    def _tool_data(resp: dict) -> dict:
        assert resp["result"]["isError"] is False, resp
        return json.loads(resp["result"]["content"][0]["text"])

    status_out = _tool_data(responses[2])
    assert status_out["project_id"] == seeded["project_id"]
    assert "recommended_action" in status_out

    prisma_out = _tool_data(responses[3])
    assert prisma_out["prisma"]["included_total"] == 1
    assert prisma_out["prisma"]["main"]["after_dedup"] == 2

    readiness_out = _tool_data(responses[4])
    assert readiness_out["ready"] is False
    assert isinstance(readiness_out["problems"], list) and readiness_out["problems"]

    search_out = _tool_data(responses[5])
    assert len(search_out["passage_ids"]) >= 1
    assert search_out["passages"][0]["paper_id"] == seeded["paper_1"]

    v1_out = _tool_data(responses[6])
    assert v1_out["proposal_only"] is True
    assert v1_out["mode"] == "pilot"

    rag_out = _tool_data(responses[7])
    assert rag_out["proposal_only"] is True
    assert rag_out["status"] == "pending"

    # Unknown tool returns JSON-RPC invalid params error
    assert responses[8]["error"]["code"] == -32602

    # Verify strict human-gated AI separation: official tables untouched, only jobs/screening_runs queued
    with open_store(isolated_data_dir) as db:
        after_decisions = db.connection.execute("SELECT COUNT(*) FROM screening_decisions").fetchone()[0]
        after_evidence = db.connection.execute("SELECT COUNT(*) FROM evidence_values").fetchone()[0]
        after_claims = db.connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0]
        rag_jobs = db.connection.execute("SELECT COUNT(*) FROM jobs WHERE kind='rag_answer'").fetchone()[0]
        v1_runs = db.connection.execute("SELECT COUNT(*) FROM screening_runs WHERE id=?", (v1_out["run_id"],)).fetchone()[0]
    assert after_decisions == before_decisions
    assert after_evidence == before_evidence
    assert after_claims == before_claims
    assert rag_jobs == 1
    assert v1_runs == 1


def test_mcp_content_length_framing(isolated_data_dir: Path):
    def _frame(obj: dict) -> bytes:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        return f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body

    raw_in = (
        _frame({"jsonrpc": "2.0", "id": 10, "method": "ping"})
        + _frame({"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {"name": "slr_status", "arguments": {}}})
    )
    in_buf = io.BytesIO(raw_in)
    out_buf = io.BytesIO()

    mcp_server.serve_stdio(stdin=in_buf, stdout=out_buf, data_dir=isolated_data_dir)

    raw_out = out_buf.getvalue()
    assert raw_out.startswith(b"Content-Length:")
    # Parse both Content-Length framed replies
    pos = 0
    decoded: list[dict] = []
    while pos < len(raw_out):
        header_end = raw_out.index(b"\r\n\r\n", pos)
        header = raw_out[pos:header_end].decode("ascii")
        length = int(header.split(":", 1)[1].strip())
        body_start = header_end + 4
        decoded.append(json.loads(raw_out[body_start : body_start + length].decode("utf-8")))
        pos = body_start + length
    assert [d["id"] for d in decoded] == [10, 11]
    assert decoded[0]["result"] == {}
    status_payload = json.loads(decoded[1]["result"]["content"][0]["text"])
    assert status_payload["recommended_action"] == "create_project"


def test_cli_dedup_crosscheck_jobs_eval_and_env_datadir(isolated_data_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    runner = CliRunner()
    monkeypatch.setenv("SLR_ENGINE_DATA", str(isolated_data_dir))
    # Omit --data-dir to verify SLR_ENGINE_DATA fallback works
    proj_res = runner.invoke(cli_mod.cli, ["--json", "project", "create", "Env DataDir Project"])
    assert proj_res.exit_code == 0, proj_res.output
    project_id = json.loads(proj_res.output)["data"]["project_id"]

    proto_file = tmp_path / "proto.json"
    proto_file.write_text(json.dumps(_valid_protocol()), encoding="utf-8")
    revision = _invoke_json(
        runner, isolated_data_dir,
        ["protocol", "save-draft", "--project-id", project_id, "--file", str(proto_file)],
    )["data"]["revision"]
    _invoke_json(runner, isolated_data_dir, ["protocol", "approve", revision, "--actor", "Alice"])

    # Import two near-duplicate records with identical DOI to trigger dedup candidate
    csv_file = tmp_path / "dups.csv"
    csv_file.write_text(
        "title,abstract,doi,year,authors\n"
        "A Study on Local SLR Tools,First abstract text,10.1000/dup1,2025,Alice Smith\n"
        "A Study on Local SLR Tool,Second abstract text,10.1000/dup1,2025,Alice Smith\n"
        "Distinct Baseline Paper,Baseline abstract text,10.1000/base1,2024,Bob Jones\n",
        encoding="utf-8",
    )
    _invoke_json(
        runner, isolated_data_dir,
        ["search", "import-file", "--project-id", project_id, "--revision", revision, "--source", "OpenAlex", "--file", str(csv_file)],
    )
    candidates = _invoke_json(runner, isolated_data_dir, ["dedup", "list", "--project-id", project_id])["data"]
    assert len(candidates) >= 1
    assert candidates[0]["status"] == "open"

    confirmed = _invoke_json(
        runner, isolated_data_dir,
        ["dedup", "confirm-high", "--project-id", project_id, "--reviewer", "Alice"],
    )["data"]
    assert len(confirmed["confirmed"]) >= 1

    papers = _invoke_json(
        runner, isolated_data_dir,
        ["search", "papers", "--project-id", project_id, "--revision", revision],
    )["data"]
    assert len(papers) == 2
    p_inc = next(p for p in papers if "SLR" in p["title"])
    p_exc = next(p for p in papers if "Baseline" in p["title"])

    _invoke_json(
        runner, isolated_data_dir,
        [
            "screen", "decide", "--project-id", project_id, "--revision", revision,
            "--paper-id", p_inc["id"], "--stage", "V1", "--label", "INCLUDE",
            "--reason", "Matches B1", "--quote", p_inc["abstract"], "--reviewer", "Alice",
        ],
    )
    _invoke_json(
        runner, isolated_data_dir,
        [
            "screen", "decide", "--project-id", project_id, "--revision", revision,
            "--paper-id", p_exc["id"], "--stage", "V1", "--label", "EXCLUDE",
            "--reason", "E1", "--quote", p_exc["abstract"], "--reviewer", "Alice",
        ],
    )

    pkt_path = tmp_path / "v1_packet.csv"
    pkt = _invoke_json(
        runner, isolated_data_dir,
        ["crosscheck", "create-v1-packet", "--project-id", project_id, "--revision", revision, "--seed", "42", "--ratio", "1.0", "--output", str(pkt_path)],
    )["data"]
    assert pkt["packet_id"] and pkt_path.is_file()

    # Eval save-draft, freeze, run
    snap_id = _invoke_json(runner, isolated_data_dir, ["export", "snapshot", "--revision", revision])["data"]["snapshot_id"]
    eval_manifest = {
        "dataset_kind": "synthetic",
        "train": [],
        "replay": [],
        "holdout": [{"paper_id": p_inc["id"], "label": "INCLUDE"}],
        "retrieval_queries": [],
        "extraction": [],
    }
    eval_file = tmp_path / "eval.json"
    eval_file.write_text(json.dumps(eval_manifest), encoding="utf-8")
    _invoke_json(runner, isolated_data_dir, ["eval", "save-draft", "--project-id", project_id, "--revision", revision, "--file", str(eval_file)])
    eval_set_id = _invoke_json(runner, isolated_data_dir, ["eval", "freeze", "--project-id", project_id, "--revision", revision, "--file", str(eval_file)])["data"]["eval_set_id"]
    snap_id2 = _invoke_json(runner, isolated_data_dir, ["export", "snapshot", "--revision", revision])["data"]["snapshot_id"]
    assert snap_id2 != snap_id
    eval_report = _invoke_json(runner, isolated_data_dir, ["eval", "run", "--snapshot-id", snap_id2, "--eval-set-id", eval_set_id])["data"]
    assert eval_report["dataset_kind"] == "synthetic"

    # Jobs list/pause/resume via queued OpenAlex search
    batch = _invoke_json(
        runner, isolated_data_dir,
        ["search", "start", "--project-id", project_id, "--revision", revision, "--source", "OpenAlex", "--query", '("systematic review" AND reproducibility)'],
    )["data"]
    assert batch["batch_id"]
    job_list = _invoke_json(runner, isolated_data_dir, ["jobs", "list", "--project-id", project_id])["data"]
    assert len(job_list) >= 1
    jid = job_list[0]["id"]
    _invoke_json(runner, isolated_data_dir, ["jobs", "pause", jid])
    assert _invoke_json(runner, isolated_data_dir, ["jobs", "status", jid])["data"]["status"] == "paused"
    _invoke_json(runner, isolated_data_dir, ["jobs", "resume", jid])
    assert _invoke_json(runner, isolated_data_dir, ["jobs", "status", jid])["data"]["status"] == "pending"


def test_cli_status_missing_project_on_empty_workspace(isolated_data_dir: Path):
    runner = CliRunner()
    err = _invoke_json(
        runner,
        isolated_data_dir,
        ["status", "--project-id", "missing-proj"],
        expect_ok=False,
    )
    assert "Không tìm thấy dự án" in err["error"]


def test_mcp_malformed_content_length_and_falsy_non_dict_params(isolated_data_dir: Path):
    # 1. Non-numeric and negative Content-Length headers must emit -32700 instead of crashing
    valid_ping = json.dumps({"jsonrpc": "2.0", "id": 99, "method": "ping"}).encode("utf-8")
    raw_in = (
        b"Content-Length: abc\r\n\r\n"
        b"Content-Length: -5\r\n\r\n"
        + f"Content-Length: {len(valid_ping)}\r\n\r\n".encode("ascii")
        + valid_ping
    )
    in_buf = io.BytesIO(raw_in)
    out_buf = io.BytesIO()
    mcp_server.serve_stdio(stdin=in_buf, stdout=out_buf, data_dir=isolated_data_dir)

    raw_out = out_buf.getvalue()
    pos = 0
    replies: list[dict] = []
    while pos < len(raw_out):
        header_end = raw_out.index(b"\r\n\r\n", pos)
        header = raw_out[pos:header_end].decode("ascii")
        length = int(header.split(":", 1)[1].strip())
        body_start = header_end + 4
        replies.append(json.loads(raw_out[body_start : body_start + length].decode("utf-8")))
        pos = body_start + length

    assert len(replies) == 3
    assert replies[0]["error"]["code"] == -32700
    assert replies[1]["error"]["code"] == -32700
    assert replies[2] == {"jsonrpc": "2.0", "id": 99, "result": {}}

    # 2. Falsy non-dict params=[] and arguments=[] must both return -32602
    bad_requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": []},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "slr_status", "arguments": []}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "slr_status", "arguments": False}},
    ]
    jsonl_in = io.StringIO("\n".join(json.dumps(r) for r in bad_requests) + "\n")
    jsonl_out = io.StringIO()
    mcp_server.serve_stdio(stdin=jsonl_in, stdout=jsonl_out, data_dir=isolated_data_dir)

    jsonl_replies = [json.loads(line) for line in jsonl_out.getvalue().splitlines() if line.strip()]
    assert [r["id"] for r in jsonl_replies] == [1, 2, 3]
    assert all(r["error"]["code"] == -32602 for r in jsonl_replies)


