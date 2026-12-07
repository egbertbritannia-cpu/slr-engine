"""Unit tests for schema v21 migration, Ollama JSON repair, and search endpoints."""

from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path

import pytest

from slr_engine.core.backup import restore
from slr_engine.core.endpoints import clinicaltrials_base, europepmc_base, pubmed_base
from slr_engine.core.ollama import parse_json_response, strip_think_tags
from slr_engine.core.schema import initialize_schema
from slr_engine.core.store import open_store

ROOT = Path(__file__).resolve().parents[3]


def test_strip_think_tags_and_parse_json_response() -> None:
    raw = (
        "<THINK>\ninternal reasoning with {broken: json}\n</think>\n"
        "```json\n"
        '{"score": 2, "fact": "Observed 10% gain", "quote": "10% gain"}\n'
        "```"
    )
    cleaned = strip_think_tags(raw)
    assert "<think" not in cleaned.lower()
    assert "```" not in cleaned
    assert parse_json_response(raw) == {
        "score": 2,
        "fact": "Observed 10% gain",
        "quote": "10% gain",
    }

    assert parse_json_response('{"ok": true}') == {"ok": True}
    assert parse_json_response("[1, 2, 3]") == [1, 2, 3]

    prose_wrapped = (
        "<think>step 1</think> Here is the extracted payload:\n"
        '[{"field": "Metric", "value": "F1"}]\n'
        "Hope this helps! Note: {ignore}"
    )
    assert parse_json_response(prose_wrapped) == [{"field": "Metric", "value": "F1"}]

    # Regression 1: Nested <think> tags must not leak inner segments
    nested_think = '<think>outer <think>inner</think> {"leaked": true}</think> {"real": 42}'
    assert strip_think_tags(nested_think) == '{"real": 42}'
    assert parse_json_response(nested_think) == {"real": 42}
    assert parse_json_response('{"real": 7}\n<think>unclosed trailing reasoning') == {"real": 7}

    # Regression 2: Fenced JSON containing triple-backticks inside string literal
    fenced_inner_ticks = '```json\n{"code": "use ``` here", "ok": true}\n```'
    assert strip_think_tags(fenced_inner_ticks) == '{"code": "use ``` here", "ok": true}'
    assert parse_json_response(fenced_inner_ticks) == {"code": "use ``` here", "ok": True}
    single_line_fenced = '```json {"code": "use ``` here", "ok": true} ```'
    assert parse_json_response(single_line_fenced) == {"code": "use ``` here", "ok": True}

    # Regression 3: Leading prose containing [1] or {broken} before valid JSON
    assert parse_json_response('See note [1] below:\n{"score": 2}') == {"score": 2}
    assert parse_json_response('Check {this} next:\n{"score": 3}') == {"score": 3}
    assert parse_json_response('{"score": 4}\nReference [1]') == {"score": 4}
    assert parse_json_response('See [1] and [2]:\n[{"score": 5}]') == [{"score": 5}]


@pytest.mark.parametrize(
    "bad_input",
    [
        "",
        "   \n  ",
        "<think>only reasoning</think>",
        "<think>unclosed reasoning only",
        "<think>outer <think>inner</think> unclosed",
        "not json at all",
        '{"a": [1, 2]',
        '{"a": [1, 2], "b": bad}',
        '{"a": {"x": 1}, "b": bad}',
        '{"a": 1,}',
        '"just a scalar string"',
        "42",
        "true",
        "null",
    ],
)
def test_parse_json_response_rejects_invalid_json(bad_input: str) -> None:
    with pytest.raises(ValueError):
        parse_json_response(bad_input)


@pytest.mark.parametrize(
    ("fn", "env_var", "official_url"),
    [
        (pubmed_base, "SLR_PUBMED_BASE_URL", "https://eutils.ncbi.nlm.nih.gov"),
        (europepmc_base, "SLR_EUROPEPMC_BASE_URL", "https://www.ebi.ac.uk"),
        (clinicaltrials_base, "SLR_CLINICALTRIALS_BASE_URL", "https://clinicaltrials.gov"),
    ],
)
def test_new_endpoints_online_and_offline_guards(
    monkeypatch: pytest.MonkeyPatch, fn, env_var: str, official_url: str
) -> None:
    monkeypatch.delenv("SLR_OFFLINE_TEST", raising=False)
    monkeypatch.delenv(env_var, raising=False)
    assert fn() == official_url

    monkeypatch.setenv(env_var, official_url + "/")
    assert fn() == official_url

    monkeypatch.setenv(env_var, "https://example.invalid")
    with pytest.raises(ValueError):
        fn()

    monkeypatch.setenv(env_var, "http://127.0.0.1:9999")
    with pytest.raises(ValueError):
        fn()

    monkeypatch.setenv("SLR_OFFLINE_TEST", "1")
    monkeypatch.delenv(env_var, raising=False)
    with pytest.raises(RuntimeError):
        fn()

    monkeypatch.setenv(env_var, official_url)
    with pytest.raises(ValueError):
        fn()

    monkeypatch.setenv(env_var, "http://127.0.0.1:18080/")
    assert fn() == "http://127.0.0.1:18080"


def test_initialize_schema_idempotent_on_fresh_and_ai17_fixture(tmp_path: Path) -> None:
    conn = sqlite3.connect(":memory:")
    initialize_schema(conn)
    first_mem = [
        list(row)
        for row in conn.execute("SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name")
    ]
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 21
    initialize_schema(conn)
    second_mem = [
        list(row)
        for row in conn.execute("SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name")
    ]
    assert first_mem == second_mem
    conn.close()

    archive = ROOT / "tests/fixtures/slr/compatibility/ai17-workspace.zip"
    restored = tmp_path / "ai17"
    restore(archive, restored)
    (restored / ".slr-test-isolated").write_text("synthetic test data", encoding="utf-8")

    with open_store(restored) as db1:
        schema1 = [
            list(row)
            for row in db1.connection.execute(
                "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
            )
        ]
        version1 = db1.connection.execute("PRAGMA user_version").fetchone()[0]
    with open_store(restored) as db2:
        schema2 = [
            list(row)
            for row in db2.connection.execute(
                "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
            )
        ]
        version2 = db2.connection.execute("PRAGMA user_version").fetchone()[0]
        table_cols = {
            tbl: {row[1] for row in db2.connection.execute(f"PRAGMA table_info({tbl})")}
            for tbl in ("papers", "dedup_candidates", "evidence_values", "evidence_proposals", "rubric_assessments")
        }

    assert version1 == 21
    assert version2 == 21
    assert schema1 == schema2
    assert {"retraction_status", "retraction_source"} <= table_cols["papers"]
    assert {"confidence_score", "confidence_tier"} <= table_cols["dedup_candidates"]
    assert {"bbox_json", "study_id", "parent_row_id", "arm_label", "timepoint_label", "repeat_index"} <= table_cols["evidence_values"]
    assert "bbox_json" in table_cols["evidence_proposals"]
    assert {"framework", "domain_judgments"} <= table_cols["rubric_assessments"]


def _is_append_only_table_ddl(old_sql: str, new_sql: str) -> bool:
    if old_sql == new_sql:
        return True
    if not (old_sql.endswith(")") and new_sql.endswith(")")):
        return False
    if new_sql.startswith(old_sql[:-1]):
        added = new_sql[len(old_sql) - 1 : -1].lstrip()
        return added.startswith(",")
    # SQLite inserts ALTER TABLE ADD COLUMN before a trailing table constraint (e.g. UNIQUE(...)).
    idx = old_sql.rfind(", UNIQUE(")
    if idx != -1 and new_sql.startswith(old_sql[:idx]) and new_sql.endswith(old_sql[idx:]):
        added = new_sql[idx : len(new_sql) - len(old_sql[idx:])].lstrip()
        return added.startswith(",")
    return False


def test_expected_schema_is_append_only_superset_of_head(tmp_path: Path) -> None:
    head_proc = subprocess.run(
        ["git", "show", "HEAD:tests/fixtures/slr/compatibility/expected.json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    old_expected = json.loads(head_proc.stdout)
    cur_expected = json.loads(
        (ROOT / "tests/fixtures/slr/compatibility/expected.json").read_text(encoding="utf-8")
    )

    for key, old_val in old_expected.items():
        if key != "schema":
            assert cur_expected[key] == old_val

    archive = ROOT / "tests/fixtures/slr/compatibility/ai17-workspace.zip"
    restored = tmp_path / "ai17-superset"
    restore(archive, restored)
    (restored / ".slr-test-isolated").write_text("synthetic test data", encoding="utf-8")
    with open_store(restored) as db:
        migrated = [
            list(row)
            for row in db.connection.execute(
                "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
            )
        ]

    assert migrated == cur_expected["schema"]

    old_map = {(t, n, tbl): sql for t, n, tbl, sql in old_expected["schema"]}
    new_map = {(t, n, tbl): sql for t, n, tbl, sql in migrated}

    assert set(old_map).issubset(set(new_map))
    for key, old_sql in old_map.items():
        new_sql = new_map[key]
        if key[0] == "table":
            assert _is_append_only_table_ddl(old_sql, new_sql), f"Non-additive DDL change on {key}"
        else:
            assert new_sql == old_sql, f"Changed index {key}"

    added_keys = set(new_map) - set(old_map)
    assert added_keys == {
        ("table", "ai_passage_distillations", "ai_passage_distillations"),
        ("table", "studies", "studies"),
        ("table", "study_papers", "study_papers"),
        ("table", "source_usage_policies", "source_usage_policies"),
        ("index", "ai_distillations_lookup", "ai_passage_distillations"),
        ("index", "studies_project_protocol", "studies"),
        ("index", "evidence_study_lookup", "evidence_values"),
        ("index", "sqlite_autoindex_ai_passage_distillations_1", "ai_passage_distillations"),
        ("index", "sqlite_autoindex_ai_passage_distillations_2", "ai_passage_distillations"),
        ("index", "sqlite_autoindex_studies_1", "studies"),
        ("index", "sqlite_autoindex_study_papers_1", "study_papers"),
        ("index", "sqlite_autoindex_source_usage_policies_1", "source_usage_policies"),
        ("index", "sqlite_autoindex_source_usage_policies_2", "source_usage_policies"),
    }
