"""Local-only stdlib JSON-RPC 2.0 MCP server over stdio (zero network sockets)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

from slr_engine.cli import compute_status_advice, default_data_dir
from slr_engine.core.store import open_store

MCP_PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "slr-engine", "version": "0.1.0"}


def _resolve_snapshot_id(db, snapshot_id: str | None, project_id: str | None, revision: str | None) -> str:
    if snapshot_id:
        return snapshot_id
    if not project_id:
        raise ValueError("Cần snapshot_id hoặc project_id.")
    if revision:
        row = db.connection.execute(
            "SELECT id FROM snapshots WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC LIMIT 1",
            (project_id, revision),
        ).fetchone()
    else:
        row = db.connection.execute(
            "SELECT id FROM snapshots WHERE project_id=? ORDER BY rowid DESC LIMIT 1",
            (project_id,),
        ).fetchone()
    if not row:
        raise ValueError("Chưa có snapshot cho dự án hoặc protocol đã chọn.")
    return row[0]


def _tool_slr_status(db, args: dict[str, Any]) -> dict:
    return compute_status_advice(
        db,
        project_id=args.get("project_id"),
        revision=args.get("revision"),
        snapshot_id=args.get("snapshot_id"),
    )


def _tool_slr_prisma(db, args: dict[str, Any]) -> dict:
    from slr_engine.workflows.reporting.quality import compute_prisma
    from slr_engine.workflows.reporting.snapshot import get_snapshot

    sid = _resolve_snapshot_id(db, args.get("snapshot_id"), args.get("project_id"), args.get("revision"))
    snapshot = get_snapshot(db, sid)
    prisma = compute_prisma(snapshot["content"])
    return {"snapshot_id": sid, "prisma": prisma}


def _tool_slr_readiness(db, args: dict[str, Any]) -> dict:
    from slr_engine.workflows.reporting.quality import readiness
    from slr_engine.workflows.reporting.snapshot import get_snapshot

    sid = _resolve_snapshot_id(db, args.get("snapshot_id"), args.get("project_id"), args.get("revision"))
    snapshot = get_snapshot(db, sid)
    state = readiness(snapshot["content"])
    return {"snapshot_id": sid, **state}


def _tool_slr_hybrid_search(db, args: dict[str, Any]) -> dict:
    from slr_engine.ai.retrieval import hybrid_search_details, read_passage

    project_id = str(args.get("project_id") or "").strip()
    revision = str(args.get("revision") or "").strip()
    rq = str(args.get("rq") or "").strip()
    k = int(args.get("k", 5))
    if not project_id or not revision or not rq:
        raise ValueError("Cần project_id, revision và rq.")
    details = hybrid_search_details(db, project_id, revision, rq, k)
    passages = [read_passage(db, project_id, pid) for pid in details["passage_ids"]]
    return {**details, "passages": passages}


def _tool_slr_queue_v1(db, args: dict[str, Any]) -> dict:
    from slr_engine.workflows.screening.automation import create_screening_run, freeze_screening_input

    project_id = str(args.get("project_id") or "").strip()
    revision = str(args.get("revision") or "").strip()
    mode = str(args.get("mode") or "").strip()
    model = str(args.get("model") or "").strip()
    if not project_id or not revision or not mode or not model:
        raise ValueError("Cần project_id, revision, mode và model.")
    input_id = args.get("input_id")
    if not input_id:
        input_id = freeze_screening_input(db, project_id, revision)
    paper_ids = args.get("paper_ids")
    if paper_ids is None:
        row = db.connection.execute(
            "SELECT paper_ids FROM screening_inputs WHERE id=? AND project_id=? AND protocol_id=?",
            (input_id, project_id, revision),
        ).fetchone()
        if not row:
            raise ValueError("Không tìm thấy tập đầu vào V1.")
        paper_ids = json.loads(row[0])
    if not isinstance(paper_ids, list):
        raise ValueError("paper_ids phải là danh sách chuỗi.")
    sampling_seed = args.get("sampling_seed")
    run_id = create_screening_run(
        db, project_id, revision, mode, model, paper_ids, input_id,
        sampling_seed=sampling_seed,
    )
    return {
        "run_id": run_id,
        "input_id": input_id,
        "mode": mode,
        "paper_count": len(paper_ids),
        "proposal_only": True,
    }


def _tool_slr_queue_rag(db, args: dict[str, Any]) -> dict:
    from slr_engine.ai.rag import queue_rag

    snapshot_id = str(args.get("snapshot_id") or "").strip()
    rq = str(args.get("rq") or "").strip()
    model = str(args.get("model") or "").strip()
    k = int(args.get("k", 5))
    if not snapshot_id or not rq or not model:
        raise ValueError("Cần snapshot_id, rq và model.")
    job_id = queue_rag(db, snapshot_id, rq, model, k)
    return {
        "job_id": job_id,
        "snapshot_id": snapshot_id,
        "k": k,
        "status": "pending",
        "proposal_only": True,
    }


TOOLS: list[dict[str, Any]] = [
    {
        "name": "slr_status",
        "description": "Read-only advisor returning project overview, readiness, and next recommended action.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "revision": {"type": "string"},
                "snapshot_id": {"type": "string"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "slr_prisma",
        "description": "Read-only PRISMA 2020 flow accounting computed from a frozen snapshot.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "snapshot_id": {"type": "string"},
                "project_id": {"type": "string"},
                "revision": {"type": "string"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "slr_readiness",
        "description": "Read-only snapshot readiness, quality gates, and cross-check summary.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "snapshot_id": {"type": "string"},
                "project_id": {"type": "string"},
                "revision": {"type": "string"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "slr_hybrid_search",
        "description": "Read-only hybrid BM25 + semantic cosine RRF passage search for a frozen protocol.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "revision": {"type": "string"},
                "rq": {"type": "string"},
                "k": {"type": "integer", "minimum": 1, "default": 5},
            },
            "required": ["project_id", "revision", "rq"],
            "additionalProperties": False,
        },
    },
    {
        "name": "slr_queue_v1",
        "description": "Queue a human-gated V1 AI screening proposal run (never writes official screening_decisions).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "revision": {"type": "string"},
                "mode": {"type": "string", "enum": ["pilot", "full"]},
                "model": {"type": "string"},
                "input_id": {"type": "string"},
                "paper_ids": {"type": "array", "items": {"type": "string"}},
                "sampling_seed": {"type": "integer"},
            },
            "required": ["project_id", "revision", "mode", "model"],
            "additionalProperties": False,
        },
    },
    {
        "name": "slr_queue_rag",
        "description": "Queue a human-gated GraphRAG synthesis job on a snapshot (never writes official claims).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "snapshot_id": {"type": "string"},
                "rq": {"type": "string"},
                "model": {"type": "string"},
                "k": {"type": "integer", "minimum": 1, "default": 5},
            },
            "required": ["snapshot_id", "rq", "model"],
            "additionalProperties": False,
        },
    },
]

_TOOL_HANDLERS: dict[str, Callable[[Any, dict[str, Any]], dict]] = {
    "slr_status": _tool_slr_status,
    "slr_prisma": _tool_slr_prisma,
    "slr_readiness": _tool_slr_readiness,
    "slr_hybrid_search": _tool_slr_hybrid_search,
    "slr_queue_v1": _tool_slr_queue_v1,
    "slr_queue_rag": _tool_slr_queue_rag,
}


def handle_rpc_request(request: Any, *, data_dir: Path) -> dict | None:
    """Process one JSON-RPC 2.0 request dict; returns None for notifications."""
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or "method" not in request:
        req_id = request.get("id") if isinstance(request, dict) else None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32600, "message": "Invalid Request"},
        }

    method = request.get("method")
    has_id = "id" in request
    req_id = request.get("id")
    params = {} if request.get("params") is None else request.get("params")
    if not isinstance(params, dict):
        return (
            {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid params"}}
            if has_id
            else None
        )

    if method == "notifications/initialized" or (not has_id and str(method).startswith("notifications/")):
        return None

    if method == "initialize":
        result = {
            "protocolVersion": MCP_PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO,
        }
        return {"jsonrpc": "2.0", "id": req_id, "result": result} if has_id else None

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}} if has_id else None

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}} if has_id else None

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = {} if params.get("arguments") is None else params.get("arguments")
        if not isinstance(tool_name, str) or tool_name not in _TOOL_HANDLERS:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Unknown tool: {tool_name}"},
            }
        if not isinstance(arguments, dict):
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": "Tool arguments must be an object."},
            }
        try:
            with open_store(data_dir) as db:
                output = _TOOL_HANDLERS[tool_name](db, arguments)
            result = {
                "content": [{"type": "text", "text": json.dumps(output, ensure_ascii=False, default=str)}],
                "isError": False,
            }
        except Exception as exc:
            result = {
                "content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)}],
                "isError": True,
            }
        return {"jsonrpc": "2.0", "id": req_id, "result": result} if has_id else None

    if not has_id:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _read_exact_text_bytes(stream, byte_count: int) -> str:
    buf: list[str] = []
    seen = 0
    while seen < byte_count:
        ch = stream.read(1)
        if not ch:
            break
        buf.append(ch)
        seen += len(ch.encode("utf-8"))
    return "".join(buf)


def _read_message(stdin) -> tuple[str | None, str]:
    """Read either Content-Length framed or newline-delimited JSON-RPC message."""
    while True:
        raw_line = stdin.readline()
        if not raw_line:
            return None, "jsonl"
        line = raw_line.decode("utf-8") if isinstance(raw_line, (bytes, bytearray)) else raw_line
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower().startswith("content-length:"):
            raw_len = stripped.split(":", 1)[1].strip()
            while True:
                hdr = stdin.readline()
                if not hdr:
                    break
                hdr_str = hdr.decode("utf-8") if isinstance(hdr, (bytes, bytearray)) else hdr
                if hdr_str in ("\r\n", "\n", ""):
                    break
            try:
                length = int(raw_len)
            except ValueError as exc:
                raise ValueError(f"Invalid Content-Length: {raw_len}") from exc
            if length < 0:
                raise ValueError(f"Negative Content-Length: {length}")
            if isinstance(raw_line, (bytes, bytearray)):
                body = stdin.read(length).decode("utf-8")
            else:
                body = _read_exact_text_bytes(stdin, length)
            return body, "lsp"
        return stripped, "jsonl"


def _write_message(stdout, payload: dict, framing: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False)
    is_binary = hasattr(stdout, "write") and "b" in getattr(stdout, "mode", "")
    # Test streams like io.BytesIO don't carry `.mode`, so probe via type/attribute.
    if not is_binary and type(stdout).__name__ == "BytesIO":
        is_binary = True
    if framing == "lsp":
        body_bytes = encoded.encode("utf-8")
        header = f"Content-Length: {len(body_bytes)}\r\n\r\n"
        if is_binary:
            stdout.write(header.encode("ascii") + body_bytes)
        else:
            stdout.write(header + encoded)
    else:
        line = encoded + "\n"
        if is_binary:
            stdout.write(line.encode("utf-8"))
        else:
            stdout.write(line)
    stdout.flush()


def serve_stdio(
    *,
    stdin=None,
    stdout=None,
    data_dir: Path | None = None,
) -> None:
    """Serve MCP JSON-RPC 2.0 requests sequentially over stdio until EOF."""
    resolved_dir = data_dir if data_dir is not None else default_data_dir()
    in_stream = stdin if stdin is not None else getattr(sys.stdin, "buffer", sys.stdin)
    out_stream = stdout if stdout is not None else getattr(sys.stdout, "buffer", sys.stdout)

    while True:
        try:
            raw_body, framing = _read_message(in_stream)
        except ValueError as exc:
            _write_message(
                out_stream,
                {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}},
                "lsp",
            )
            continue
        if raw_body is None:
            break
        try:
            message = json.loads(raw_body)
        except ValueError:
            _write_message(
                out_stream,
                {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}},
                framing,
            )
            continue
        response = handle_rpc_request(message, data_dir=resolved_dir)
        if response is not None:
            _write_message(out_stream, response, framing)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local-only stdio MCP server for slr-engine.")
    parser.add_argument("--data-dir", type=Path, default=None, help="Workspace data directory.")
    parsed = parser.parse_args(argv)
    serve_stdio(data_dir=parsed.data_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
