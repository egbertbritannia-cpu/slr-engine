"""Backup and restore a local SLR data directory."""

import argparse
from contextlib import closing
import shutil
import sqlite3
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from uuid import UUID
from slr_engine.core.paths import storage_path


def backup(source: Path, destination: Path) -> None:
    source, destination = storage_path(source), storage_path(destination)
    if not (source / "slr.sqlite3").is_file():
        raise ValueError("Không tìm thấy cơ sở dữ liệu SLR.")
    if destination.is_relative_to(source):
        raise ValueError("Tệp sao lưu phải nằm ngoài thư mục dữ liệu.")
    if destination.exists():
        raise ValueError("Tệp sao lưu đã tồn tại.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        snapshot = Path(tmp) / "slr.sqlite3"
        created = False
        # Lock writers while copying the database and its artifact files.
        with closing(sqlite3.connect(source / "slr.sqlite3", timeout=30)) as lock:
            lock.execute("BEGIN IMMEDIATE")
            try:
                with closing(sqlite3.connect(source / "slr.sqlite3")) as live, closing(sqlite3.connect(snapshot)) as copy:
                    live.backup(copy)
                try:
                    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
                        created = True
                        archive.write(snapshot, "slr.sqlite3")
                        projects = source / "projects"
                        if projects.is_dir():
                            for path in projects.rglob("*"):
                                if path.is_symlink():
                                    raise ValueError("Không sao lưu liên kết tượng trưng.")
                                if path.is_file():
                                    archive.write(path, path.relative_to(source).as_posix())
                except Exception:
                    if created:
                        destination.unlink(missing_ok=True)
                    raise
            finally:
                lock.rollback()


def restore(archive_path: Path, destination: Path) -> None:
    archive_path, destination = storage_path(archive_path), storage_path(destination)
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Thư mục khôi phục phải trống.")
    destination.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            names = [item.filename for item in archive.infolist()]
            if len(names) != len(set(names)) or "slr.sqlite3" not in names:
                raise ValueError("Gói sao lưu thiếu cơ sở dữ liệu hoặc có đường dẫn trùng.")
            for item in archive.infolist():
                path = PurePosixPath(item.filename)
                if path.is_absolute() or ".." in path.parts or "\\" in item.filename or ":" in item.filename:
                    raise ValueError("Đường dẫn trong gói sao lưu không hợp lệ.")
                target = (destination / Path(*path.parts)).resolve()
                if not target.is_relative_to(destination):
                    raise ValueError("Đường dẫn vượt khỏi thư mục khôi phục.")
                if item.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(item) as src, target.open("xb") as dest:
                        shutil.copyfileobj(src, dest)
        # Artifact paths are absolute in the live store; remap them when restoring elsewhere.
        with closing(sqlite3.connect(destination / "slr.sqlite3")) as connection, connection:
            trans_map = dict(connection.execute(
                "SELECT document_id, source_document_id FROM document_transcriptions"
            ).fetchall())
            documents = connection.execute("""
                SELECT d.id,p.project_id FROM documents d JOIN papers p ON p.id=d.paper_id
            """).fetchall()
            for document_id, project_id in documents:
                document_id, project_id = str(UUID(document_id)), str(UUID(project_id))
                path = destination / "projects" / project_id / "documents" / f"{document_id}.pdf"
                root_id, seen = document_id, set()
                while not path.is_file() and root_id in trans_map and root_id not in seen:
                    seen.add(root_id)
                    root_id = str(UUID(trans_map[root_id]))
                    path = destination / "projects" / project_id / "documents" / f"{root_id}.pdf"
                if not path.is_file():
                    raise ValueError(f"Gói thiếu PDF {document_id}.")
                connection.execute("UPDATE documents SET path=? WHERE id=?", (str(path), document_id))
            runs = connection.execute("SELECT id,project_id,raw_path FROM source_runs").fetchall()
            for run_id, project_id, raw_path in runs:
                if not raw_path:
                    continue
                run_id, project_id = str(UUID(run_id)), str(UUID(project_id))
                path = destination / "projects" / project_id / "sources" / f"{run_id}.raw"
                if not path.is_file():
                    raise ValueError(f"Gói thiếu dữ liệu nguồn {run_id}.")
                connection.execute("UPDATE source_runs SET raw_path=? WHERE id=?", (str(path), run_id))
    except Exception:
        shutil.rmtree(destination, ignore_errors=True)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description="Sao lưu hoặc khôi phục SLR Engine")
    parser.add_argument("action", choices=("backup", "restore"))
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    (backup if args.action == "backup" else restore)(args.source, args.destination)


if __name__ == "__main__":
    main()
