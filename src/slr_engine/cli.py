"""Deterministic agent-native Click CLI for slr-engine."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import click
import yaml

from slr_engine.core.jobs import job_status, list_project_jobs, pause_job, resume_job
from slr_engine.core.store import create_project, list_projects, open_store


def default_data_dir() -> Path:
    raw = os.environ.get("SLR_ENGINE_DATA")
    return Path(raw) if raw else (Path.home() / "SLR-Engine")


@dataclass
class CliState:
    data_dir: Path
    json_output: bool = False
    warnings: list[str] = field(default_factory=list)


def _envelope(ok: bool, *, data: Any = None, warnings: list[str] | None = None, error: str | None = None) -> dict:
    if ok:
        return {"ok": True, "data": data, "warnings": list(warnings or [])}
    return {"ok": False, "error": error or "Unknown error"}


def _emit(state: CliState, data: Any, *, warnings: list[str] | None = None) -> None:
    merged = list(state.warnings) + list(warnings or [])
    if state.json_output:
        click.echo(json.dumps(_envelope(True, data=data, warnings=merged), ensure_ascii=False, default=str))
        return
    if isinstance(data, str):
        click.echo(data)
    elif isinstance(data, (dict, list)):
        click.echo(json.dumps(data, ensure_ascii=False, indent=2, default=str))
    else:
        click.echo(str(data))
    for w in merged:
        click.echo(f"Warning: {w}", err=True)


def _load_structured(file_path: Path | None, inline_json: str | None) -> Any:
    if file_path is not None and inline_json is not None:
        raise click.UsageError("Specify either --file or --content-json, not both.")
    if file_path is not None:
        raw = file_path.read_text(encoding="utf-8-sig")
        if file_path.suffix.lower() in (".yaml", ".yml"):
            return yaml.safe_load(raw)
        return json.loads(raw)
    if inline_json is not None:
        return json.loads(inline_json)
    raise click.UsageError("One of --file or --content-json is required.")


def _split_csv_arg(raw: str | None) -> list[str]:
    if not raw or not raw.strip():
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def compute_status_advice(
    db,
    project_id: str | None = None,
    revision: str | None = None,
    snapshot_id: str | None = None,
) -> dict:
    """Compute read-only project status and deterministic next recommended action."""
    from slr_engine.workflows.protocol import list_protocols
    from slr_engine.workflows.reporting.quality import readiness
    from slr_engine.workflows.reporting.snapshot import get_snapshot
    from slr_engine.workflows.review.stages import STAGES, project_overview

    projects = [{"id": p.id, "title": p.title} for p in list_projects(db)]
    if not projects:
        if project_id is not None:
            raise ValueError("Không tìm thấy dự án.")
        return {
            "projects": [],
            "project_id": None,
            "revision": None,
            "snapshot_id": None,
            "overview": None,
            "readiness": None,
            "counts": {},
            "recommended_action": "create_project",
            "recommended_command": "slr project create \"My SLR\"",
            "reason": "No projects exist in the workspace yet.",
        }

    resolved_project = project_id
    if resolved_project is None:
        if len(projects) == 1:
            resolved_project = projects[0]["id"]
        else:
            return {
                "projects": projects,
                "project_id": None,
                "revision": None,
                "snapshot_id": None,
                "overview": None,
                "readiness": None,
                "counts": {"project_count": len(projects)},
                "recommended_action": "select_project",
                "recommended_command": f"slr status --project-id {projects[0]['id']}",
                "reason": "Multiple projects exist; pass --project-id to inspect a specific project.",
            }

    if not any(p["id"] == resolved_project for p in projects):
        raise ValueError("Không tìm thấy dự án.")

    protocols = list_protocols(db, resolved_project)
    approved = [p for p in protocols if p["status"] == "approved"]
    drafts = [p for p in protocols if p["status"] == "draft"]

    resolved_revision = revision
    if resolved_revision is None and approved:
        resolved_revision = approved[0]["id"]

    if resolved_revision is None:
        if drafts:
            return {
                "projects": projects,
                "project_id": resolved_project,
                "revision": None,
                "snapshot_id": None,
                "overview": None,
                "readiness": None,
                "counts": {"draft_protocols": len(drafts), "approved_protocols": 0},
                "recommended_action": "approve_protocol",
                "recommended_command": f"slr protocol approve {drafts[0]['id']} --actor <reviewer>",
                "reason": "A draft protocol exists and must be approved (frozen) before official work.",
            }
        return {
            "projects": projects,
            "project_id": resolved_project,
            "revision": None,
            "snapshot_id": None,
            "overview": None,
            "readiness": None,
            "counts": {"draft_protocols": 0, "approved_protocols": 0},
            "recommended_action": "create_protocol",
            "recommended_command": f"slr protocol save-draft --project-id {resolved_project} --file protocol.json",
            "reason": "No protocol exists yet for this project.",
        }

    overview = project_overview(db, resolved_project, resolved_revision)
    open_dedup = db.connection.execute(
        "SELECT COUNT(*) FROM dedup_candidates WHERE project_id=? AND status='open'",
        (resolved_project,),
    ).fetchone()[0]
    pending_errors = db.connection.execute(
        """SELECT COUNT(*) FROM source_errors e JOIN source_runs r ON r.id=e.run_id
           WHERE r.project_id=? AND r.protocol_id=? AND e.status='pending' AND r.scope='official'""",
        (resolved_project, resolved_revision),
    ).fetchone()[0]
    claims_count = db.connection.execute(
        """SELECT COUNT(*) FROM claims WHERE project_id=? AND protocol_id=?
           AND id NOT IN (SELECT claim_id FROM claim_retractions)""",
        (resolved_project, resolved_revision),
    ).fetchone()[0]

    resolved_snapshot = snapshot_id
    if resolved_snapshot is None:
        snap_row = db.connection.execute(
            "SELECT id FROM snapshots WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC LIMIT 1",
            (resolved_project, resolved_revision),
        ).fetchone()
        if snap_row:
            resolved_snapshot = snap_row[0]

    readiness_info = None
    if resolved_snapshot is not None:
        snap = get_snapshot(db, resolved_snapshot)
        if (
            snap["content"]["protocol"]["project_id"] != resolved_project
            or snap["content"]["protocol"]["id"] != resolved_revision
        ):
            raise ValueError("Snapshot không thuộc dự án hoặc protocol đã chọn.")
        readiness_info = readiness(snap["content"])

    counts = {
        "draft_protocols": len(drafts),
        "approved_protocols": len(approved),
        "open_dedup_candidates": int(open_dedup),
        "pending_source_errors": int(pending_errors),
        "claims": int(claims_count),
    }

    if overview["searches_pending"] > 0 or overview["sources_pending"] > 0:
        action = "complete_search"
        cmd = f"slr search batches --project-id {resolved_project} --revision {resolved_revision}"
        reason = "Search batches or source runs are still pending/incomplete."
    elif overview["papers"] == 0:
        action = "run_search"
        cmd = f"slr search start --project-id {resolved_project} --revision {resolved_revision} --source OpenAlex --query \"<query>\""
        reason = "Approved protocol has no official papers imported yet."
    elif pending_errors > 0:
        action = "resolve_source_errors"
        cmd = f"slr status --project-id {resolved_project} --revision {resolved_revision}"
        reason = f"{pending_errors} source error record(s) require resolution."
    elif open_dedup > 0:
        action = "resolve_dedup_candidates"
        cmd = f"slr dedup list --project-id {resolved_project}"
        reason = f"{open_dedup} open duplicate candidate(s) require resolution."
    elif overview["v1_pending"] > 0:
        action = "screen_v1"
        cmd = f"slr screen decide --project-id {resolved_project} --revision {resolved_revision} --stage V1 ..."
        reason = f"{overview['v1_pending']} paper(s) are pending V1 title/abstract screening."
    elif overview["v2_pending"] > 0:
        action = "screen_v2"
        cmd = f"slr screen decide --project-id {resolved_project} --revision {resolved_revision} --stage V2 ..."
        reason = f"{overview['v2_pending']} paper(s) are pending V2 full-text screening."
    elif overview["v2_included"] > 0 and overview["papers_with_saved_evidence"] < overview["v2_included"]:
        action = "extract_evidence"
        cmd = f"slr evidence save --project-id {resolved_project} --revision {resolved_revision} ..."
        reason = "V2-included papers still need saved verbatim-backed evidence extraction."
    elif claims_count == 0:
        action = "synthesize_claims"
        cmd = f"slr synthesis save-claim --project-id {resolved_project} --revision {resolved_revision} ..."
        reason = "No approved synthesis claims have been recorded yet."
    elif any(overview["review_stale"].get(stage) for stage in STAGES) or any(
        overview["reviews"].get(stage, {}).get("status") != "approved"
        for stage in ("discovery", "v1", "v2", "evidence", "crosscheck", "synthesis")
    ):
        action = "review_stages"
        cmd = f"slr status --project-id {resolved_project} --revision {resolved_revision}"
        reason = "One or more workflow stage reviews are missing or stale after recent edits."
    elif readiness_info is None:
        action = "create_snapshot"
        cmd = f"slr export snapshot --revision {resolved_revision}"
        reason = "Core workflow records exist; create a frozen snapshot to run readiness and export."
    elif not readiness_info["ready"]:
        action = "resolve_readiness_problems"
        cmd = f"slr status --project-id {resolved_project} --revision {resolved_revision} --snapshot-id {resolved_snapshot}"
        reason = f"Snapshot readiness reported {len(readiness_info['problems'])} unresolved problem(s)."
    else:
        action = "export_official"
        cmd = f"slr export bundle --snapshot-id {resolved_snapshot} --kind official --output slr-official.zip"
        reason = "All readiness checks pass; ready for official bundle export."

    return {
        "projects": projects,
        "project_id": resolved_project,
        "revision": resolved_revision,
        "snapshot_id": resolved_snapshot,
        "overview": overview,
        "readiness": readiness_info,
        "counts": counts,
        "recommended_action": action,
        "recommended_command": cmd,
        "reason": reason,
    }


def _has_json_flag(raw_args: list[str]) -> bool:
    for arg in raw_args:
        if arg == "--":
            break
        if arg == "--json":
            return True
    return False


class _SlrCliGroup(click.Group):
    def main(self, args=None, prog_name=None, complete_var=None, standalone_mode=True, **extra):
        raw_args = list(args) if args is not None else sys.argv[1:]
        want_json = _has_json_flag(raw_args)
        if not standalone_mode:
            return super().main(
                args=raw_args,
                prog_name=prog_name,
                complete_var=complete_var,
                standalone_mode=False,
                **extra,
            )
        try:
            return super().main(
                args=raw_args,
                prog_name=prog_name,
                complete_var=complete_var,
                standalone_mode=False,
                **extra,
            )
        except click.exceptions.Exit as exc:
            sys.exit(exc.exit_code)
        except click.ClickException as exc:
            if want_json:
                click.echo(json.dumps(_envelope(False, error=exc.format_message()), ensure_ascii=False))
                sys.exit(exc.exit_code or 1)
            exc.show()
            sys.exit(exc.exit_code)
        except click.Abort:
            if want_json:
                click.echo(json.dumps(_envelope(False, error="Aborted"), ensure_ascii=False))
            else:
                click.echo("Aborted!", err=True)
            sys.exit(1)
        except Exception as exc:
            if want_json:
                click.echo(json.dumps(_envelope(False, error=str(exc)), ensure_ascii=False))
            else:
                click.echo(f"Error: {exc}", err=True)
            sys.exit(1)


@click.group(cls=_SlrCliGroup)
@click.option(
    "--data-dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Workspace data directory (defaults to SLR_ENGINE_DATA or ~/SLR-Engine).",
)
@click.option("--json", "json_output", is_flag=True, help="Emit canonical JSON response envelope.")
@click.pass_context
def cli(ctx: click.Context, data_dir: Path | None, json_output: bool) -> None:
    """Agent-native deterministic CLI for slr-engine."""
    resolved = data_dir if data_dir is not None else default_data_dir()
    ctx.obj = CliState(data_dir=resolved, json_output=json_output)


# ---------------------------------------------------------------------------
# project
# ---------------------------------------------------------------------------
@cli.group()
def project() -> None:
    """Manage SLR projects."""


@project.command("create")
@click.argument("title")
@click.pass_obj
def project_create(state: CliState, title: str) -> None:
    with open_store(state.data_dir) as db:
        project_id = create_project(db, title)
    _emit(state, {"project_id": str(project_id), "title": title.strip()})


@project.command("list")
@click.pass_obj
def project_list(state: CliState) -> None:
    with open_store(state.data_dir) as db:
        items = [{"id": str(p.id), "title": p.title} for p in list_projects(db)]
    _emit(state, items)


# ---------------------------------------------------------------------------
# protocol
# ---------------------------------------------------------------------------
@cli.group()
def protocol() -> None:
    """Manage versioned, SHA-256 frozen protocols."""


@protocol.command("list")
@click.option("--project-id", required=True)
@click.pass_obj
def protocol_list(state: CliState, project_id: str) -> None:
    from slr_engine.workflows.protocol import list_protocols

    with open_store(state.data_dir) as db:
        items = list_protocols(db, project_id)
    _emit(state, items)


@protocol.command("get")
@click.argument("revision")
@click.pass_obj
def protocol_get(state: CliState, revision: str) -> None:
    from slr_engine.workflows.protocol import get_protocol

    with open_store(state.data_dir) as db:
        item = get_protocol(db, revision)
    _emit(state, item)


@protocol.command("validate")
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--content-json", default=None)
@click.pass_obj
def protocol_validate(state: CliState, file_path: Path | None, content_json: str | None) -> None:
    from slr_engine.workflows.protocol import validate_protocol

    content = _load_structured(file_path, content_json)
    errors = validate_protocol(content)
    _emit(state, {"valid": not errors, "errors": errors})


@protocol.command("save-draft")
@click.option("--project-id", required=True)
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--content-json", default=None)
@click.option("--parent-id", default=None)
@click.option("--reason", default="")
@click.pass_obj
def protocol_save_draft(
    state: CliState,
    project_id: str,
    file_path: Path | None,
    content_json: str | None,
    parent_id: str | None,
    reason: str,
) -> None:
    from slr_engine.workflows.protocol import save_draft

    content = _load_structured(file_path, content_json)
    with open_store(state.data_dir) as db:
        revision = save_draft(db, project_id, content, parent_id=parent_id, reason=reason)
    _emit(state, {"revision": revision, "status": "draft"})


@protocol.command("approve")
@click.argument("revision")
@click.option("--actor", required=True)
@click.pass_obj
def protocol_approve(state: CliState, revision: str, actor: str) -> None:
    from slr_engine.workflows.protocol import approve_protocol

    with open_store(state.data_dir) as db:
        result = approve_protocol(db, revision, actor)
    _emit(state, result)


@protocol.command("amend")
@click.argument("revision")
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--content-json", default=None)
@click.option("--actor", required=True)
@click.option("--reason", required=True)
@click.pass_obj
def protocol_amend(
    state: CliState,
    revision: str,
    file_path: Path | None,
    content_json: str | None,
    actor: str,
    reason: str,
) -> None:
    from slr_engine.workflows.protocol import amend_protocol

    content = _load_structured(file_path, content_json)
    with open_store(state.data_dir) as db:
        new_revision = amend_protocol(db, revision, content, actor, reason)
    _emit(state, {"revision": new_revision, "parent_id": revision, "status": "draft"})


@protocol.command("export")
@click.argument("revision")
@click.option("--output", type=click.Path(dir_okay=False, path_type=Path), required=True)
@click.pass_obj
def protocol_export(state: CliState, revision: str, output: Path) -> None:
    from slr_engine.workflows.protocol import export_protocol

    with open_store(state.data_dir) as db:
        blob = export_protocol(db, revision)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(blob)
    _emit(state, {"output": str(output), "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()})


@protocol.command("import")
@click.option("--project-id", required=True)
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--actor", required=True)
@click.pass_obj
def protocol_import(state: CliState, project_id: str, file_path: Path, actor: str) -> None:
    from slr_engine.workflows.protocol import import_protocol

    blob = file_path.read_bytes()
    with open_store(state.data_dir) as db:
        revision = import_protocol(db, project_id, blob, actor)
    _emit(state, {"revision": revision, "status": "approved"})


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------
@cli.group()
def search() -> None:
    """Boolean query tools, source searches, and record imports."""


@search.command("lint")
@click.argument("query")
@click.option("--target", default=None)
@click.pass_obj
def search_lint(state: CliState, query: str, target: str | None) -> None:
    from slr_engine.workflows.search.boolean_ast import lint_boolean_query

    issues = lint_boolean_query(query, target=target)
    _emit(state, {"valid": not any(item.get("level") == "error" for item in issues), "issues": issues})


@search.command("translate")
@click.argument("query")
@click.option(
    "--target",
    type=click.Choice(["openalex", "s2", "pubmed", "scopus", "wos", "europepmc", "clinicaltrials"], case_sensitive=False),
    required=True,
)
@click.pass_obj
def search_translate(state: CliState, query: str, target: str) -> None:
    from slr_engine.workflows.search.boolean_ast import (
        parse_boolean_query,
        to_clinicaltrials,
        to_europepmc,
        to_openalex,
        to_pubmed,
        to_s2,
        to_scopus,
        to_wos,
    )

    translators = {
        "openalex": to_openalex,
        "s2": to_s2,
        "pubmed": to_pubmed,
        "scopus": to_scopus,
        "wos": to_wos,
        "europepmc": to_europepmc,
        "clinicaltrials": to_clinicaltrials,
    }
    ast = parse_boolean_query(query)
    translated = translators[target.lower()](ast)
    _emit(state, {"target": target.lower(), "translated": translated})


@search.command("start")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--source", default="OpenAlex")
@click.option("--query", required=True)
@click.option("--purpose", type=click.Choice(["main", "counter"]), default="main")
@click.option("--reviewer", default="")
@click.option("--reason", default="")
@click.option("--scope", type=click.Choice(["official", "exploratory"]), default="official")
@click.pass_obj
def search_start(
    state: CliState,
    project_id: str,
    revision: str,
    source: str,
    query: str,
    purpose: str,
    reviewer: str,
    reason: str,
    scope: str,
) -> None:
    from slr_engine.workflows.search.discovery import start_openalex_search
    from slr_engine.workflows.search.source_adapters import start_source_search

    with open_store(state.data_dir) as db:
        if source == "OpenAlex":
            batch_id = start_openalex_search(
                db, project_id, revision, query,
                purpose=purpose, reviewer=reviewer, reason=reason, scope=scope,
            )
        else:
            if purpose != "main":
                raise ValueError("Mục đích counter hiện chỉ hỗ trợ trực tiếp qua OpenAlex.")
            batch_id = start_source_search(
                db, project_id, revision, source, query,
                reviewer=reviewer, reason=reason, scope=scope,
            )
    _emit(state, {"batch_id": batch_id, "source": source, "scope": scope, "status": "pending"})


@search.command("import-file")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--source", required=True)
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--format", "fmt", default=None, help="csv, ris, bib, enw, or nbib (inferred from suffix if omitted).")
@click.option("--query", default="")
@click.option("--scope", type=click.Choice(["official", "exploratory"]), default="official")
@click.pass_obj
def search_import_file(
    state: CliState,
    project_id: str,
    revision: str,
    source: str,
    file_path: Path,
    fmt: str | None,
    query: str,
    scope: str,
) -> None:
    from slr_engine.workflows.search.discovery import import_records, parse_import

    blob = file_path.read_bytes()
    resolved_fmt = fmt or file_path.suffix.lstrip(".").lower()
    records = parse_import(blob, resolved_fmt)
    with open_store(state.data_dir) as db:
        summary = import_records(
            db, project_id, revision, source, records,
            raw=blob, query=query, filename=file_path.name, scope=scope,
        )
    _emit(state, summary)


@search.command("papers")
@click.option("--project-id", required=True)
@click.option("--revision", default=None)
@click.option("--include-exploratory", is_flag=True)
@click.pass_obj
def search_papers(state: CliState, project_id: str, revision: str | None, include_exploratory: bool) -> None:
    from slr_engine.workflows.search.discovery import list_papers

    with open_store(state.data_dir) as db:
        items = list_papers(db, project_id, revision, include_exploratory=include_exploratory)
    _emit(state, items)


@search.command("batches")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def search_batches(state: CliState, project_id: str, revision: str) -> None:
    from slr_engine.workflows.search.discovery import list_searches

    with open_store(state.data_dir) as db:
        items = list_searches(db, project_id, revision)
    _emit(state, items)


@search.command("pause")
@click.argument("batch_id")
@click.pass_obj
def search_pause(state: CliState, batch_id: str) -> None:
    from slr_engine.workflows.search.discovery import pause_search

    with open_store(state.data_dir) as db:
        pause_search(db, batch_id)
    _emit(state, {"batch_id": batch_id, "status": "paused"})


@search.command("resume")
@click.argument("batch_id")
@click.pass_obj
def search_resume(state: CliState, batch_id: str) -> None:
    from slr_engine.workflows.search.discovery import resume_search

    with open_store(state.data_dir) as db:
        resume_search(db, batch_id)
    _emit(state, {"batch_id": batch_id, "status": "pending"})


@search.command("resolve-error")
@click.option("--project-id", required=True)
@click.argument("error_id")
@click.option("--reviewer", required=True)
@click.option("--reason", required=True)
@click.pass_obj
def search_resolve_error(state: CliState, project_id: str, error_id: str, reviewer: str, reason: str) -> None:
    from slr_engine.workflows.search.discovery import resolve_source_error

    with open_store(state.data_dir) as db:
        resolve_source_error(db, project_id, error_id, reviewer, reason)
    _emit(state, {"error_id": error_id, "status": "unusable"})


# ---------------------------------------------------------------------------
# dedup
# ---------------------------------------------------------------------------
@cli.group()
def dedup() -> None:
    """Inspect and resolve duplicate paper candidates."""


@dedup.command("list")
@click.option("--project-id", required=True)
@click.pass_obj
def dedup_list(state: CliState, project_id: str) -> None:
    from slr_engine.workflows.search.dedup import list_candidates

    with open_store(state.data_dir) as db:
        items = list_candidates(db, project_id)
    _emit(state, items)


@dedup.command("resolve")
@click.argument("candidate_id")
@click.option("--project-id", required=True)
@click.option("--action", type=click.Choice(["keep_both", "keep_a", "keep_b"]), required=True)
@click.option("--reviewer", required=True)
@click.pass_obj
def dedup_resolve(state: CliState, candidate_id: str, project_id: str, action: str, reviewer: str) -> None:
    from slr_engine.workflows.search.dedup import resolve_candidate

    with open_store(state.data_dir) as db:
        resolve_candidate(db, project_id, candidate_id, action, reviewer)
    _emit(state, {"candidate_id": candidate_id, "action": action, "status": "resolved"})


@dedup.command("confirm-high")
@click.option("--project-id", required=True)
@click.option("--reviewer", required=True)
@click.option("--min-confidence", type=float, default=0.95)
@click.pass_obj
def dedup_confirm_high(state: CliState, project_id: str, reviewer: str, min_confidence: float) -> None:
    from slr_engine.workflows.search.dedup import confirm_very_high_candidates

    with open_store(state.data_dir) as db:
        result = confirm_very_high_candidates(db, project_id, reviewer, min_confidence=min_confidence)
    _emit(state, result)


# ---------------------------------------------------------------------------
# screen
# ---------------------------------------------------------------------------
@cli.group()
def screen() -> None:
    """Human-gated V1/V2 screening and AI proposal prioritization."""


@screen.command("decide")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--paper-id", required=True)
@click.option("--stage", type=click.Choice(["V1", "V2"]), required=True)
@click.option("--label", type=click.Choice(["INCLUDE", "EXCLUDE", "Unsure", "UNAVAILABLE"]), required=True)
@click.option("--reason", required=True)
@click.option("--reviewer", required=True)
@click.option("--quote", default="")
@click.option("--near-rq", default=None, help="Comma-separated P,I,C,O factors for V2.")
@click.option("--page", type=int, default=None)
@click.pass_obj
def screen_decide(
    state: CliState,
    project_id: str,
    revision: str,
    paper_id: str,
    stage: str,
    label: str,
    reason: str,
    reviewer: str,
    quote: str,
    near_rq: str | None,
    page: int | None,
) -> None:
    from slr_engine.workflows.screening.screening import decide

    factors = _split_csv_arg(near_rq) if near_rq is not None else None
    with open_store(state.data_dir) as db:
        decision_id = decide(
            db, project_id, revision, paper_id, stage, label, reason, quote, reviewer,
            near_rq=factors, page=page,
        )
    _emit(state, {"decision_id": decision_id, "paper_id": paper_id, "stage": stage, "label": label})


@screen.command("history")
@click.option("--paper-id", required=True)
@click.option("--revision", required=True)
@click.option("--stage", type=click.Choice(["V1", "V2"]), required=True)
@click.pass_obj
def screen_history(state: CliState, paper_id: str, revision: str, stage: str) -> None:
    from slr_engine.workflows.screening.screening import decision_history

    with open_store(state.data_dir) as db:
        items = decision_history(db, paper_id, revision, stage)
    _emit(state, items)


@screen.command("freeze-input")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--exploratory", is_flag=True)
@click.pass_obj
def screen_freeze_input(state: CliState, project_id: str, revision: str, exploratory: bool) -> None:
    from slr_engine.workflows.screening.automation import freeze_screening_input

    with open_store(state.data_dir) as db:
        input_id = freeze_screening_input(db, project_id, revision, exploratory=exploratory)
    _emit(state, {"input_id": input_id, "exploratory": exploratory})


@screen.command("start-run")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--mode", type=click.Choice(["pilot", "full"]), required=True)
@click.option("--model", required=True)
@click.option("--input-id", required=True)
@click.option("--paper-ids", default=None, help="Comma-separated paper IDs (defaults to all in input_id for full).")
@click.option("--seed", type=int, default=None)
@click.pass_obj
def screen_start_run(
    state: CliState,
    project_id: str,
    revision: str,
    mode: str,
    model: str,
    input_id: str,
    paper_ids: str | None,
    seed: int | None,
) -> None:
    from slr_engine.workflows.screening.automation import create_screening_run

    with open_store(state.data_dir) as db:
        pids = _split_csv_arg(paper_ids)
        if not pids:
            row = db.connection.execute(
                "SELECT paper_ids FROM screening_inputs WHERE id=? AND project_id=? AND protocol_id=?",
                (input_id, project_id, revision),
            ).fetchone()
            if not row:
                raise ValueError("Cần chốt tập đầu vào V1.")
            pids = json.loads(row[0])
        run_id = create_screening_run(db, project_id, revision, mode, model, pids, input_id, sampling_seed=seed)
    _emit(state, {"run_id": run_id, "mode": mode, "paper_count": len(pids)})


@screen.command("prioritize")
@click.argument("run_id")
@click.option("--algorithm", default=None)
@click.pass_obj
def screen_prioritize(state: CliState, run_id: str, algorithm: str | None) -> None:
    from slr_engine.ai.active_learning import prioritize_v1

    with open_store(state.data_dir) as db:
        ordered = prioritize_v1(db, run_id, algorithm=algorithm)
    _emit(state, {"run_id": run_id, "ordered_paper_ids": ordered})


@screen.command("telemetry")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def screen_telemetry(state: CliState, project_id: str, revision: str) -> None:
    from slr_engine.ai.active_learning import stopping_telemetry

    with open_store(state.data_dir) as db:
        data = stopping_telemetry(db, project_id, revision)
    _emit(state, data)


@screen.command("approve-proposals")
@click.argument("run_id")
@click.option("--paper-ids", required=True, help="Comma-separated paper IDs.")
@click.option("--reviewer", required=True)
@click.pass_obj
def screen_approve_proposals(state: CliState, run_id: str, paper_ids: str, reviewer: str) -> None:
    from slr_engine.workflows.screening.automation import approve_proposals

    with open_store(state.data_dir) as db:
        ids = approve_proposals(db, run_id, _split_csv_arg(paper_ids), reviewer)
    _emit(state, {"decision_ids": ids})


@screen.command("v2-start")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--paper-id", required=True)
@click.option("--model", required=True)
@click.pass_obj
def screen_v2_start(state: CliState, project_id: str, revision: str, paper_id: str, model: str) -> None:
    from slr_engine.workflows.screening.v2 import start_v2

    with open_store(state.data_dir) as db:
        run_id = start_v2(db, project_id, revision, paper_id, model)
    _emit(state, {"run_id": run_id, "paper_id": paper_id})


@screen.command("v2-summary")
@click.argument("run_id")
@click.pass_obj
def screen_v2_summary(state: CliState, run_id: str) -> None:
    from slr_engine.workflows.screening.v2 import v2_summary

    with open_store(state.data_dir) as db:
        summary = v2_summary(db, run_id)
    _emit(state, summary)


# ---------------------------------------------------------------------------
# documents
# ---------------------------------------------------------------------------
@cli.group()
def documents() -> None:
    """Attach, inspect, and index full-text PDFs."""


@documents.command("attach")
@click.option("--project-id", required=True)
@click.option("--paper-id", required=True)
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--source", default="manual")
@click.pass_obj
def documents_attach(state: CliState, project_id: str, paper_id: str, file_path: Path, source: str) -> None:
    from slr_engine.workflows.extraction.documents import attach_pdf, latest_document

    data = file_path.read_bytes()
    with open_store(state.data_dir) as db:
        doc_id = attach_pdf(db, project_id, paper_id, data, source=source)
        doc = latest_document(db, paper_id)
    _emit(state, {
        "document_id": doc_id,
        "paper_id": paper_id,
        "status": doc["status"] if doc else None,
        "page_count": len(doc["pages"]) if doc else 0,
    })


@documents.command("latest")
@click.option("--paper-id", required=True)
@click.pass_obj
def documents_latest(state: CliState, paper_id: str) -> None:
    from slr_engine.workflows.extraction.documents import latest_document

    with open_store(state.data_dir) as db:
        doc = latest_document(db, paper_id)
    if doc is None:
        _emit(state, None)
        return
    summary = {k: v for k, v in doc.items() if k != "pages"}
    summary["page_count"] = len(doc["pages"])
    _emit(state, summary)


@documents.command("sanity-check")
@click.option("--paper-id", required=True)
@click.option("--document-id", required=True)
@click.pass_obj
def documents_sanity_check(state: CliState, paper_id: str, document_id: str) -> None:
    from slr_engine.workflows.extraction.documents import pdf_sanity_checks

    with open_store(state.data_dir) as db:
        warnings = pdf_sanity_checks(db, paper_id, document_id)
    _emit(state, {"paper_id": paper_id, "document_id": document_id, "warnings": warnings}, warnings=warnings)


@documents.command("index")
@click.option("--project-id", required=True)
@click.option("--document-id", required=True)
@click.option("--embed-model", required=True)
@click.pass_obj
def documents_index(state: CliState, project_id: str, document_id: str, embed_model: str) -> None:
    from slr_engine.ai.retrieval import queue_document_index

    with open_store(state.data_dir) as db:
        job_id = queue_document_index(db, project_id, document_id, embed_model)
    _emit(state, {"job_id": job_id, "document_id": document_id})


# ---------------------------------------------------------------------------
# evidence
# ---------------------------------------------------------------------------
@cli.group()
def evidence() -> None:
    """Verbatim-backed evidence extraction and workbook export."""


@evidence.command("save")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--paper-id", required=True)
@click.option("--field", "field_name", required=True)
@click.option("--value", required=True)
@click.option("--reviewer", required=True)
@click.option("--document-id", default=None)
@click.option("--page", type=int, default=None)
@click.option("--quote", default="")
@click.option("--numeric-verified", is_flag=True)
@click.option("--metric-verified", is_flag=True)
@click.option("--bbox-json", default=None)
@click.pass_obj
def evidence_save(
    state: CliState,
    project_id: str,
    revision: str,
    paper_id: str,
    field_name: str,
    value: str,
    reviewer: str,
    document_id: str | None,
    page: int | None,
    quote: str,
    numeric_verified: bool,
    metric_verified: bool,
    bbox_json: str | None,
) -> None:
    from slr_engine.workflows.extraction.evidence import save_evidence

    with open_store(state.data_dir) as db:
        ev_id = save_evidence(
            db, project_id, revision, paper_id, field_name, value,
            document_id, page, quote, reviewer,
            numeric_result_verified=numeric_verified,
            specific_metric_verified=metric_verified,
            bbox_json=bbox_json,
        )
    _emit(state, {"evidence_id": ev_id, "paper_id": paper_id, "field": field_name})


@evidence.command("list")
@click.option("--paper-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def evidence_list(state: CliState, paper_id: str, revision: str) -> None:
    from slr_engine.workflows.extraction.evidence import evidence_for

    with open_store(state.data_dir) as db:
        items = evidence_for(db, paper_id, revision)
    _emit(state, items)


@evidence.command("start-extract")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--paper-id", required=True)
@click.option("--model", required=True)
@click.pass_obj
def evidence_start_extract(state: CliState, project_id: str, revision: str, paper_id: str, model: str) -> None:
    from slr_engine.workflows.extraction.extraction import start_extraction

    with open_store(state.data_dir) as db:
        run_id = start_extraction(db, project_id, revision, paper_id, model)
    _emit(state, {"run_id": run_id, "paper_id": paper_id})


@evidence.command("approve-proposal")
@click.argument("proposal_id")
@click.option("--reviewer", required=True)
@click.option("--numeric-verified", is_flag=True)
@click.option("--metric-verified", is_flag=True)
@click.pass_obj
def evidence_approve_proposal(
    state: CliState,
    proposal_id: str,
    reviewer: str,
    numeric_verified: bool,
    metric_verified: bool,
) -> None:
    from slr_engine.workflows.extraction.extraction import approve_evidence_proposal

    with open_store(state.data_dir) as db:
        ev_id = approve_evidence_proposal(
            db, proposal_id, reviewer,
            numeric_result_verified=numeric_verified,
            specific_metric_verified=metric_verified,
        )
    _emit(state, {"evidence_id": ev_id, "proposal_id": proposal_id})


@evidence.command("telemetry")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def evidence_telemetry(state: CliState, project_id: str, revision: str) -> None:
    from slr_engine.workflows.extraction.extraction import field_acceptance_telemetry

    with open_store(state.data_dir) as db:
        items = field_acceptance_telemetry(db, project_id, revision)
    _emit(state, items)


@evidence.command("export-xlsx")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--output", type=click.Path(dir_okay=False, path_type=Path), required=True)
@click.pass_obj
def evidence_export_xlsx(state: CliState, project_id: str, revision: str, output: Path) -> None:
    from slr_engine.workflows.extraction.xlsx_io import export_extraction_workbook

    with open_store(state.data_dir) as db:
        blob = export_extraction_workbook(db, project_id, revision)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(blob)
    _emit(state, {"output": str(output), "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()})


# ---------------------------------------------------------------------------
# crosscheck
# ---------------------------------------------------------------------------
@cli.group()
def crosscheck() -> None:
    """Blind cross-check packets and conflict resolutions."""


@crosscheck.command("create-v1-packet")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--seed", type=int, default=42)
@click.option("--ratio", type=float, default=0.2)
@click.option("--output", type=click.Path(dir_okay=False, path_type=Path), default=None)
@click.pass_obj
def crosscheck_create_v1(
    state: CliState, project_id: str, revision: str, seed: int, ratio: float, output: Path | None
) -> None:
    from slr_engine.workflows.screening.crosscheck import create_v1_packet

    with open_store(state.data_dir) as db:
        packet_id, blob = create_v1_packet(db, project_id, revision, seed, ratio=ratio)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(blob)
    _emit(state, {"packet_id": packet_id, "bytes": len(blob), "output": str(output) if output else None})


@crosscheck.command("import-v1-reviews")
@click.argument("packet_id")
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.pass_obj
def crosscheck_import_v1(state: CliState, packet_id: str, file_path: Path) -> None:
    from slr_engine.workflows.screening.crosscheck import import_v1_reviews

    with open_store(state.data_dir) as db:
        count = import_v1_reviews(db, packet_id, file_path.read_bytes())
    _emit(state, {"packet_id": packet_id, "imported": count})


@crosscheck.command("create-evidence-packet")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--seed", type=int, default=42)
@click.option("--ratio", type=float, default=0.2)
@click.option("--output", type=click.Path(dir_okay=False, path_type=Path), default=None)
@click.pass_obj
def crosscheck_create_evidence(
    state: CliState, project_id: str, revision: str, seed: int, ratio: float, output: Path | None
) -> None:
    from slr_engine.workflows.screening.crosscheck import create_evidence_packet

    with open_store(state.data_dir) as db:
        packet_id, blob = create_evidence_packet(db, project_id, revision, seed, ratio=ratio)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(blob)
    _emit(state, {"packet_id": packet_id, "bytes": len(blob), "output": str(output) if output else None})


@crosscheck.command("import-evidence-packet")
@click.argument("packet_id")
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.pass_obj
def crosscheck_import_evidence(state: CliState, packet_id: str, file_path: Path) -> None:
    from slr_engine.workflows.screening.crosscheck import import_evidence_packet

    with open_store(state.data_dir) as db:
        count = import_evidence_packet(db, packet_id, file_path.read_bytes())
    _emit(state, {"packet_id": packet_id, "imported": count})


@crosscheck.command("resolve")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--kind", type=click.Choice(["v1", "evidence"]), required=True)
@click.option("--review-id", required=True)
@click.option("--decision", required=True)
@click.option("--reason", required=True)
@click.option("--reviewer", required=True)
@click.pass_obj
def crosscheck_resolve(
    state: CliState,
    project_id: str,
    revision: str,
    kind: str,
    review_id: str,
    decision: str,
    reason: str,
    reviewer: str,
) -> None:
    from slr_engine.workflows.screening.crosscheck import resolve_conflict

    with open_store(state.data_dir) as db:
        res_id = resolve_conflict(db, project_id, revision, kind, review_id, decision, reason, reviewer)
    _emit(state, {"resolution_id": res_id, "kind": kind})


# ---------------------------------------------------------------------------
# synthesis
# ---------------------------------------------------------------------------
@cli.group()
def synthesis() -> None:
    """Claims, research gaps, risk-of-bias rubrics, hybrid search, and RAG queueing."""


@synthesis.command("save-claim")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--rq", required=True)
@click.option("--claim", required=True)
@click.option("--evidence-ids", required=True, help="Comma-separated evidence IDs.")
@click.option("--reviewer", required=True)
@click.option("--counter-ids", default="")
@click.pass_obj
def synthesis_save_claim(
    state: CliState,
    project_id: str,
    revision: str,
    rq: str,
    claim: str,
    evidence_ids: str,
    reviewer: str,
    counter_ids: str,
) -> None:
    from slr_engine.workflows.synthesis.synthesis import save_claim

    with open_store(state.data_dir) as db:
        claim_id = save_claim(
            db, project_id, revision, rq, claim,
            _split_csv_arg(evidence_ids), reviewer,
            counter_ids=_split_csv_arg(counter_ids),
        )
    _emit(state, {"claim_id": claim_id})


@synthesis.command("list-claims")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def synthesis_list_claims(state: CliState, project_id: str, revision: str) -> None:
    from slr_engine.workflows.synthesis.synthesis import list_claims

    with open_store(state.data_dir) as db:
        items = list_claims(db, project_id, revision)
    _emit(state, items)


@synthesis.command("retract-claim")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--claim-id", required=True)
@click.option("--reviewer", required=True)
@click.option("--reason", required=True)
@click.pass_obj
def synthesis_retract_claim(
    state: CliState, project_id: str, revision: str, claim_id: str, reviewer: str, reason: str
) -> None:
    from slr_engine.workflows.synthesis.synthesis import retract_claim

    with open_store(state.data_dir) as db:
        retraction_id = retract_claim(db, project_id, revision, claim_id, reviewer, reason)
    _emit(state, {"retraction_id": retraction_id, "claim_id": claim_id})


@synthesis.command("save-gap")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--rq", required=True)
@click.option("--statement", required=True)
@click.option("--gap-type", type=click.Choice(["GAP-T", "GAP-M", "GAP-D", "GAP-C"]), required=True)
@click.option("--supporting", required=True, help="Comma-separated evidence IDs.")
@click.option("--feasibility", required=True)
@click.option("--reviewer", required=True)
@click.option("--counter", default="")
@click.option("--solved", default="")
@click.pass_obj
def synthesis_save_gap(
    state: CliState,
    project_id: str,
    revision: str,
    rq: str,
    statement: str,
    gap_type: str,
    supporting: str,
    feasibility: str,
    reviewer: str,
    counter: str,
    solved: str,
) -> None:
    from slr_engine.workflows.synthesis.synthesis import save_gap

    with open_store(state.data_dir) as db:
        gap_id = save_gap(
            db, project_id, revision, rq, statement, gap_type,
            _split_csv_arg(supporting), _split_csv_arg(counter), _split_csv_arg(solved),
            feasibility, reviewer,
        )
    _emit(state, {"gap_id": gap_id})


@synthesis.command("list-gaps")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def synthesis_list_gaps(state: CliState, project_id: str, revision: str) -> None:
    from slr_engine.workflows.synthesis.synthesis import list_gaps

    with open_store(state.data_dir) as db:
        items = list_gaps(db, project_id, revision)
    _emit(state, items)


@synthesis.command("save-rubric")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--paper-id", required=True)
@click.option("--reviewer", required=True)
@click.option("--evidence-id", default=None)
@click.option("--framework", default="SWT302_4ITEM")
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--content-json", default=None)
@click.pass_obj
def synthesis_save_rubric(
    state: CliState,
    project_id: str,
    revision: str,
    paper_id: str,
    reviewer: str,
    evidence_id: str | None,
    framework: str,
    file_path: Path | None,
    content_json: str | None,
) -> None:
    from slr_engine.workflows.synthesis.rubric import save_rubric

    payload = _load_structured(file_path, content_json)
    with open_store(state.data_dir) as db:
        rubric_id = save_rubric(
            db, project_id, revision, paper_id, evidence_id, payload, reviewer,
            framework=framework,
            domain_judgments=None if framework == "SWT302_4ITEM" else payload,
        )
    _emit(state, {"rubric_id": rubric_id, "framework": framework})


@synthesis.command("rob-summary")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.pass_obj
def synthesis_rob_summary(state: CliState, project_id: str, revision: str) -> None:
    from slr_engine.workflows.synthesis.rubric import rob_stoplight_summary

    with open_store(state.data_dir) as db:
        summary = rob_stoplight_summary(db, project_id, revision)
    _emit(state, summary)


@synthesis.command("hybrid-search")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--rq", required=True)
@click.option("--k", type=int, default=5)
@click.pass_obj
def synthesis_hybrid_search(state: CliState, project_id: str, revision: str, rq: str, k: int) -> None:
    from slr_engine.ai.retrieval import hybrid_search_details

    with open_store(state.data_dir) as db:
        details = hybrid_search_details(db, project_id, revision, rq, k)
    _emit(state, details, warnings=details.get("warnings"))


@synthesis.command("queue-rag")
@click.option("--snapshot-id", required=True)
@click.option("--rq", required=True)
@click.option("--model", required=True)
@click.option("--k", type=int, default=5)
@click.pass_obj
def synthesis_queue_rag(state: CliState, snapshot_id: str, rq: str, model: str, k: int) -> None:
    from slr_engine.ai.rag import queue_rag

    with open_store(state.data_dir) as db:
        job_id = queue_rag(db, snapshot_id, rq, model, k)
    _emit(state, {"job_id": job_id, "snapshot_id": snapshot_id, "status": "pending"})


# ---------------------------------------------------------------------------
# eval
# ---------------------------------------------------------------------------
@cli.group("eval")
def eval_group() -> None:
    """Pre-locked AI evaluation sets and reports."""


@eval_group.command("save-draft")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--content-json", default=None)
@click.pass_obj
def eval_save_draft(
    state: CliState, project_id: str, revision: str, file_path: Path | None, content_json: str | None
) -> None:
    from slr_engine.ai.evaluation.evaluation_sets import save_eval_draft

    manifest = _load_structured(file_path, content_json)
    with open_store(state.data_dir) as db:
        save_eval_draft(db, project_id, revision, manifest)
    _emit(state, {"project_id": project_id, "revision": revision, "saved": True})


@eval_group.command("freeze")
@click.option("--project-id", required=True)
@click.option("--revision", required=True)
@click.option("--file", "file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--content-json", default=None)
@click.pass_obj
def eval_freeze(
    state: CliState, project_id: str, revision: str, file_path: Path | None, content_json: str | None
) -> None:
    from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set

    manifest = _load_structured(file_path, content_json)
    with open_store(state.data_dir) as db:
        eval_set_id = freeze_eval_set(db, project_id, revision, manifest)
    _emit(state, {"eval_set_id": eval_set_id})


@eval_group.command("run")
@click.option("--snapshot-id", required=True)
@click.option("--eval-set-id", required=True)
@click.pass_obj
def eval_run(state: CliState, snapshot_id: str, eval_set_id: str) -> None:
    from slr_engine.ai.evaluation.ai_evaluation import evaluate_ai

    with open_store(state.data_dir) as db:
        report = evaluate_ai(db, snapshot_id, eval_set_id)
    _emit(state, report)


@eval_group.command("queue-retrieval")
@click.option("--snapshot-id", required=True)
@click.option("--eval-set-id", required=True)
@click.option("--model", required=True)
@click.pass_obj
def eval_queue_retrieval(state: CliState, snapshot_id: str, eval_set_id: str, model: str) -> None:
    from slr_engine.ai.evaluation.retrieval_evaluation import queue_retrieval_evaluation

    with open_store(state.data_dir) as db:
        count = queue_retrieval_evaluation(db, snapshot_id, eval_set_id, model)
    _emit(state, {"queued": count, "snapshot_id": snapshot_id, "eval_set_id": eval_set_id})


# ---------------------------------------------------------------------------
# jobs
# ---------------------------------------------------------------------------
@cli.group()
def jobs() -> None:
    """Inspect and control background worker jobs."""


@jobs.command("list")
@click.option("--project-id", required=True)
@click.option("--limit", type=int, default=None)
@click.pass_obj
def jobs_list(state: CliState, project_id: str, limit: int | None) -> None:
    with open_store(state.data_dir) as db:
        items = list_project_jobs(db, project_id, limit=limit)
    _emit(state, items)


@jobs.command("status")
@click.argument("job_id")
@click.pass_obj
def jobs_status(state: CliState, job_id: str) -> None:
    with open_store(state.data_dir) as db:
        item = job_status(db, job_id)
    _emit(state, item)


@jobs.command("pause")
@click.argument("job_id")
@click.pass_obj
def jobs_pause(state: CliState, job_id: str) -> None:
    with open_store(state.data_dir) as db:
        pause_job(db, job_id)
    _emit(state, {"job_id": job_id, "status": "paused"})


@jobs.command("resume")
@click.argument("job_id")
@click.pass_obj
def jobs_resume(state: CliState, job_id: str) -> None:
    with open_store(state.data_dir) as db:
        resume_job(db, job_id)
    _emit(state, {"job_id": job_id, "status": "pending"})


# ---------------------------------------------------------------------------
# export
# ---------------------------------------------------------------------------
@cli.group()
def export() -> None:
    """Create snapshots, PRISMA SVG diagrams, and deterministic export bundles."""


@export.command("snapshot")
@click.option("--revision", required=True)
@click.pass_obj
def export_create_snapshot(state: CliState, revision: str) -> None:
    from slr_engine.workflows.reporting.snapshot import create_snapshot

    with open_store(state.data_dir) as db:
        snapshot_id = create_snapshot(db, revision)
    _emit(state, {"snapshot_id": snapshot_id, "revision": revision})


@export.command("bundle")
@click.option("--snapshot-id", required=True)
@click.option("--kind", type=click.Choice(["draft", "official"]), default="draft")
@click.option("--output", type=click.Path(dir_okay=False, path_type=Path), required=True)
@click.pass_obj
def export_bundle(state: CliState, snapshot_id: str, kind: str, output: Path) -> None:
    from slr_engine.workflows.reporting.exporting import export_snapshot

    with open_store(state.data_dir) as db:
        blob = export_snapshot(db, snapshot_id, kind)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(blob)
    _emit(state, {
        "snapshot_id": snapshot_id,
        "kind": kind,
        "output": str(output),
        "bytes": len(blob),
        "sha256": hashlib.sha256(blob).hexdigest(),
    })


@export.command("prisma-svg")
@click.option("--snapshot-id", required=True)
@click.option("--output", type=click.Path(dir_okay=False, path_type=Path), default=None)
@click.pass_obj
def export_prisma_svg(state: CliState, snapshot_id: str, output: Path | None) -> None:
    from slr_engine.workflows.reporting.prisma_svg import render_prisma_svg
    from slr_engine.workflows.reporting.quality import compute_prisma
    from slr_engine.workflows.reporting.snapshot import get_snapshot

    with open_store(state.data_dir) as db:
        snap = get_snapshot(db, snapshot_id)
    prisma = compute_prisma(snap["content"])
    svg = render_prisma_svg(prisma)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(svg, encoding="utf-8")
        _emit(state, {"snapshot_id": snapshot_id, "output": str(output), "bytes": len(svg.encode("utf-8"))})
    else:
        _emit(state, {"snapshot_id": snapshot_id, "svg": svg, "prisma": prisma})


# ---------------------------------------------------------------------------
# status advisor & repl
# ---------------------------------------------------------------------------
@cli.command("status")
@click.option("--project-id", default=None)
@click.option("--revision", default=None)
@click.option("--snapshot-id", default=None)
@click.pass_obj
def status_cmd(state: CliState, project_id: str | None, revision: str | None, snapshot_id: str | None) -> None:
    """Compute project overview, readiness, and deterministic next recommended action."""
    with open_store(state.data_dir) as db:
        advice = compute_status_advice(db, project_id=project_id, revision=revision, snapshot_id=snapshot_id)
    _emit(state, advice)


@cli.command("repl")
@click.pass_obj
def repl_cmd(state: CliState) -> None:
    """Interactive command loop using shlex.split."""
    stdin = sys.stdin
    interactive = stdin.isatty()
    while True:
        if interactive:
            click.echo("slr> ", nl=False)
        raw = stdin.readline()
        if not raw:
            break
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line in ("exit", "quit"):
            break
        try:
            tokens = shlex.split(line)
        except ValueError as exc:
            if state.json_output:
                click.echo(json.dumps(_envelope(False, error=str(exc)), ensure_ascii=False))
            else:
                click.echo(f"Error: {exc}", err=True)
            continue
        if not tokens:
            continue
        if tokens[0] in ("exit", "quit"):
            break
        if tokens[0] == "repl":
            msg = "Already inside repl."
            if state.json_output:
                click.echo(json.dumps(_envelope(False, error=msg), ensure_ascii=False))
            else:
                click.echo(f"Error: {msg}", err=True)
            continue
        prefix: list[str] = ["--data-dir", str(state.data_dir)]
        if state.json_output:
            prefix.append("--json")
        try:
            cli.main(args=prefix + tokens, prog_name="slr", standalone_mode=False)
        except click.exceptions.Exit:
            pass
        except click.ClickException as exc:
            if state.json_output:
                click.echo(json.dumps(_envelope(False, error=exc.format_message()), ensure_ascii=False))
            else:
                exc.show()
        except Exception as exc:
            if state.json_output:
                click.echo(json.dumps(_envelope(False, error=str(exc)), ensure_ascii=False))
            else:
                click.echo(f"Error: {exc}", err=True)


def main(args: list[str] | None = None) -> int:
    return cli.main(args=args, prog_name="slr")
