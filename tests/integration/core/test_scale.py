"""Controlled 17k-record management benchmark (no model inference)."""

import json
import time

from slr_engine.core.jobs import enqueue_many
from slr_engine.core.store import create_project, open_store
from slr_engine.workflows.search.discovery import import_records
from slr_engine.workflows.protocol import approve_protocol, save_draft


def test_import_and_queue_17000_synthetic_records(isolated_data_dir, record_property):
    records = [{"title": f"Unique{i:05d} heritage study", "abstract": "Synthetic abstract",
                "doi": f"10.5555/scale.{i:05d}", "year": "2024"} for i in range(17000)]
    raw = json.dumps(records).encode("utf-8")
    content = {"profile": "Tùy chỉnh", "rq": "Synthetic RQ", "sources": ["synthetic"],
               "search_string": "synthetic", "inclusion": ["eligible"], "exclusion": ["excluded"],
               "branches": [{"id": "B1", "description": "eligible"}]}
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Scale test")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "synthetic")
        started = time.perf_counter()
        result = import_records(db, project, revision, "synthetic", records, raw=raw)
        imported = time.perf_counter() - started
        assert result["received"] == result["created"] == 17000
        started = time.perf_counter()
        with db.connection:
            enqueue_many(db, "synthetic", [{"project_id": project, "index": i} for i in range(17000)])
        queued = time.perf_counter() - started
        assert db.connection.execute("SELECT COUNT(*) FROM jobs WHERE kind='synthetic'").fetchone()[0] == 17000
        record_property("records", 17000)
        record_property("import_seconds", round(imported, 3))
        record_property("queue_seconds", round(queued, 3))
