"""Recovery after terminating only a test-owned worker process."""

import os
from pathlib import Path
import subprocess
import sys
import time

from slr_engine.core.jobs import enqueue, job_status
from slr_engine.core.store import open_store
from slr_engine.core.worker import reclaim_dead_workers, run_next
from tests.support.crash_worker import persist

ROOT = Path(__file__).resolve().parents[2]


def test_worker_resume_after_persisted_result_without_duplicate(isolated_data_dir):
    with open_store(isolated_data_dir) as db:
        with db.connection:
            db.connection.execute("CREATE TABLE recovery_results (id TEXT PRIMARY KEY, value TEXT)")
        job = enqueue(db, "recovery_probe", {"key": "record-one", "value": "saved"})
    env = os.environ.copy()
    env["SLR_ENGINE_DATA"] = str(isolated_data_dir)
    env["SLR_OFFLINE_TEST"] = "1"
    env["SLR_TEST_PAUSE_AFTER_RESULT"] = "1"
    env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + str(ROOT)
    process = subprocess.Popen([sys.executable, "-m", "tests.support.crash_worker"], cwd=ROOT, env=env)
    marker = isolated_data_dir / "worker-result-paused"
    try:
        deadline = time.monotonic() + 15
        while not marker.exists() and time.monotonic() < deadline and process.poll() is None:
            time.sleep(0.05)
        assert marker.exists(), "Worker did not reach the post-persist pause."
        process.terminate()
        process.wait(timeout=10)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait(timeout=10)
    with open_store(isolated_data_dir) as db:
        assert db.connection.execute("SELECT COUNT(*) FROM recovery_results").fetchone()[0] == 1
        reclaim_dead_workers(db)
        assert job_status(db, job)["status"] == "pending"
        assert run_next(db, {"recovery_probe": persist})
        assert job_status(db, job)["status"] == "done"
        assert db.connection.execute("SELECT COUNT(*) FROM recovery_results").fetchone()[0] == 1
