"""Worker process used only by the recovery acceptance case."""

import os
from pathlib import Path

from slr_engine.core.store import open_store
from slr_engine.core.worker import run_next


def persist(db, payload):
    with db.connection:
        db.connection.execute("INSERT OR IGNORE INTO recovery_results VALUES (?,?)", (payload["key"], payload["value"]))
    return {"saved": True}


if __name__ == "__main__":
    with open_store(Path(os.environ["SLR_ENGINE_DATA"])) as db:
        run_next(db, {"recovery_probe": persist})
