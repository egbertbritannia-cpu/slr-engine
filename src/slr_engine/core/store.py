import sqlite3
from pathlib import Path
from uuid import UUID, uuid4

from slr_engine.core.types import ProjectId, ProjectSummary


class Store:
    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.root / "slr.sqlite3")
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, title TEXT NOT NULL)"
        )
        self.connection.execute("PRAGMA user_version = 1")
        self.connection.commit()

    def artifact_dir(self, project_id: ProjectId) -> Path:
        safe_id = str(UUID(str(project_id)))
        return self.root / "projects" / safe_id

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.connection.close()


def open_store(root: Path) -> Store:
    return Store(root)


def create_project(db: Store, title: str) -> ProjectId:
    title = title.strip()
    if not title:
        raise ValueError("Tên dự án không được để trống")
    project_id = ProjectId(str(uuid4()))
    artifact_dir = db.artifact_dir(project_id)
    artifact_dir.mkdir(parents=True)
    try:
        with db.connection:
            db.connection.execute(
                "INSERT INTO projects (id, title) VALUES (?, ?)", (project_id, title)
            )
    except Exception:
        artifact_dir.rmdir()
        raise
    return project_id


def list_projects(db: Store) -> list[ProjectSummary]:
    rows = db.connection.execute(
        "SELECT id, title FROM projects ORDER BY rowid"
    ).fetchall()
    return [ProjectSummary(ProjectId(row[0]), row[1]) for row in rows]
