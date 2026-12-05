"""Read a workspace frozen before the module reorganization with the real worker."""

import hashlib
import json
import time

from slr_engine.core.backup import restore
from slr_engine.core.store import open_store
from slr_engine.workflows.reporting.snapshot import get_snapshot
from tests.support.processes import ROOT, available_port, start_test_app


def test_ai17_pending_search_and_snapshot_survive_reorganization(isolated_data_dir, fake_services):
    fixtures = ROOT / 'tests/fixtures/slr/compatibility'
    expected = json.loads((fixtures / 'expected.json').read_text(encoding='utf-8'))
    archive = fixtures / 'ai17-workspace.zip'
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected['fixture_sha256']
    data = isolated_data_dir / 'Kho cũ có dấu'
    restore(archive, data)
    (data / '.slr-test-isolated').write_text('synthetic test data', encoding='utf-8')

    def inspect():
        with open_store(data) as db:
            schema = [list(row) for row in db.connection.execute(
                'SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name')]
            assert schema == expected['schema']
            assert get_snapshot(db, expected['snapshot_id'])['content'] == expected['snapshot_content']
            job = db.connection.execute('SELECT kind,key,payload,status,attempts FROM jobs WHERE id=?',
                                        (expected['job_id'],)).fetchone()
            assert job[:2] == (expected['job_kind'], expected['job_key'])
            assert json.loads(job[2]) == expected['payload']
            assert db.connection.execute('SELECT status FROM protocol_versions WHERE id=?',
                                         (expected['revision_id'],)).fetchone()[0] == 'approved'
            return job[3], job[4]

    assert inspect() == ('pending', 0)
    fake_services.enqueue('GET', '/rate-limit', {'json': {'rate_limit': {
        'daily_used_usd': 0, 'daily_remaining_usd': 1, 'endpoint_costs_usd': {'search': 0}}}})
    fake_services.enqueue('GET', '/works', {'json': {'meta': {'count': 1, 'next_cursor': None},
        'results': [{'id': 'W-COMPATIBILITY', 'title': 'Synthetic compatibility paper',
                     'doi': 'https://doi.org/' + expected['expected_doi'], 'publication_year': 2025}]}})
    for _ in range(2):
        app = start_test_app(data, available_port(), {
            'SLR_OPENALEX_BASE_URL': fake_services.url,
            'SLR_OLLAMA_BASE_URL': fake_services.url,
        })
        try:
            deadline = time.monotonic() + 120
            while inspect()[0] != 'done' and time.monotonic() < deadline:
                time.sleep(0.1)
            assert inspect() == ('done', 1)
            with open_store(data) as db:
                assert db.connection.execute('SELECT COUNT(*) FROM papers WHERE doi=?',
                                              (expected['expected_doi'],)).fetchone()[0] == 1
                assert db.connection.execute('SELECT COUNT(*) FROM papers').fetchone()[0] == 1
                assert db.connection.execute('SELECT COUNT(*) FROM search_pages WHERE batch_id=? AND cursor=?',
                                              (expected['batch_id'], '*')).fetchone()[0] == 1
                assert db.connection.execute('SELECT COUNT(*) FROM jobs').fetchone()[0] == 1
        finally:
            app.close()
        assert all(process.poll() is not None for process in app.processes)
        assert sum(request['method'] == 'GET' and request['path'] == '/works'
                   for request in fake_services.requests) == 1
