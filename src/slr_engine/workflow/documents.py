"""Store PDFs and their extracted page text."""

import hashlib
import ipaddress
import json
import socket
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
from uuid import uuid4

import httpx
import pymupdf


def attach_pdf(db, project_id: str, paper_id: str, data: bytes, *, source: str = "manual",
               url: str | None = None, access_basis: str = "user-supplied") -> str:
    paper = db.connection.execute("SELECT 1 FROM papers WHERE id=? AND project_id=?", (paper_id, project_id)).fetchone()
    if not paper:
        raise ValueError("Không tìm thấy bài.")
    if not data.startswith(b"%PDF-"):
        raise ValueError("Tệp không phải PDF.")
    document_id = str(uuid4())
    digest = hashlib.sha256(data).hexdigest()
    directory = db.artifact_dir(project_id) / "documents"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{document_id}.pdf"
    path.write_bytes(data)
    status = "parsed"
    pages = []
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            pages = [page.get_text() for page in doc]
        if not any(page.strip() for page in pages):
            status = "no_text"
    except Exception:
        status = "parse_failed"
    try:
        with db.connection:
            db.connection.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?)",
                (document_id, paper_id, digest, str(path), status, json.dumps(pages, ensure_ascii=False),
                 datetime.now(timezone.utc).isoformat()))
            db.connection.execute("INSERT INTO document_origins VALUES (?,?,?,?,?)",
                (document_id, source, url, access_basis, datetime.now(timezone.utc).isoformat()))
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return document_id


def resolve_open_pdf(db, project_id: str, paper_id: str) -> str | None:
    row = db.connection.execute("SELECT metadata FROM papers WHERE id=? AND project_id=?", (paper_id, project_id)).fetchone()
    if not row:
        raise ValueError("Không tìm thấy paper.")
    metadata = json.loads(row[0])
    access = metadata.get("open_access") or {}
    location = metadata.get("best_oa_location") or {}
    if not isinstance(access, dict) or not access.get("is_oa") or not isinstance(location, dict):
        return None
    return location.get("pdf_url") or None


def fetch_open_pdf(db, project_id: str, paper_id: str) -> str:
    url = resolve_open_pdf(db, project_id, paper_id)
    if not url:
        raise ValueError("Metadata chưa có liên kết PDF open access.")
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Liên kết PDF phải là HTTPS công khai.")
    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError("Địa chỉ PDF không phải máy chủ công khai.")
    limit = 50 * 1024 * 1024
    data = bytearray()
    with httpx.stream("GET", url, timeout=60, follow_redirects=False) as response:
        if response.is_redirect:
            raise ValueError("Nguồn chuyển hướng. Hãy kiểm tra liên kết và nhập PDF thủ công.")
        response.raise_for_status()
        for chunk in response.iter_bytes():
            data.extend(chunk)
            if len(data) > limit:
                raise ValueError("PDF vượt giới hạn 50 MB.")
    return attach_pdf(db, project_id, paper_id, bytes(data), source="openalex",
                      url=url, access_basis="openalex_is_oa")


def document_integrity(path: str, expected_sha256: str) -> str:
    """Check the stored PDF against its immutable source hash."""
    try:
        digest = hashlib.sha256()
        with Path(path).open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError:
        return "missing"
    return "verified" if digest.hexdigest() == expected_sha256 else "changed"


def transcribe_page(db, project_id: str, paper_id: str, page: int, text: str, reviewer: str) -> str:
    """Create a new document version with a researcher-supplied page transcription."""
    if not db.connection.execute("SELECT 1 FROM papers WHERE id=? AND project_id=?", (paper_id, project_id)).fetchone():
        raise ValueError("Không tìm thấy paper trong dự án.")
    if not isinstance(page, int) or isinstance(page, bool) or not 1 <= page <= 10000:
        raise ValueError("Số trang phải từ 1 đến 10000.")
    if not text.strip() or not reviewer.strip():
        raise ValueError("Cần văn bản trang và người xác nhận.")
    original = latest_document(db, paper_id)
    if not original or original["integrity"] != "verified":
        raise ValueError("Cần PDF gốc còn nguyên vẹn để nhập nội dung trang.")
    data = Path(original["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != original["sha256"]:
        raise ValueError("PDF đã thay đổi trong lúc đọc; hãy nhập lại PDF.")
    page_count = None
    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if not document.needs_pass:
                page_count = document.page_count
    except Exception:
        pass
    if page_count is not None and page > page_count:
        raise ValueError("Số trang vượt quá số trang của PDF.")
    pages = list(original["pages"])
    required_pages = max(page, page_count or 0)
    if len(pages) < required_pages:
        pages.extend([""] * (required_pages - len(pages)))
    pages[page - 1] = text
    document_id = str(uuid4())
    directory = db.artifact_dir(project_id) / "documents"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{document_id}.pdf"
    path.write_bytes(data)
    now = datetime.now(timezone.utc).isoformat()
    try:
        with db.connection:
            current = db.connection.execute(
                "SELECT id FROM documents WHERE paper_id=? ORDER BY rowid DESC LIMIT 1", (paper_id,)
            ).fetchone()
            if not current or current[0] != original["id"]:
                raise ValueError("PDF đã thay đổi; hãy tải lại trước khi nhập nội dung.")
            db.connection.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?)",
                (document_id, paper_id, original["sha256"], str(path), "parsed",
                 json.dumps(pages, ensure_ascii=False), now))
            db.connection.execute("INSERT INTO document_origins VALUES (?,?,?,?,?)",
                (document_id, "manual_transcription", None, "researcher-supplied-page-text", now))
            db.connection.execute("INSERT INTO document_transcriptions VALUES (?,?,?,?,?,?,?)",
                (document_id, original["id"], page, reviewer.strip(),
                 hashlib.sha256(text.encode("utf-8")).hexdigest(), int(page_count is not None), now))
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return document_id


def latest_document(db, paper_id: str) -> dict | None:
    row = db.connection.execute(
        "SELECT id,sha256,path,status,pages,created_at FROM documents WHERE paper_id=? ORDER BY rowid DESC LIMIT 1",
        (paper_id,),
    ).fetchone()
    if not row:
        return None
    integrity = document_integrity(row[2], row[1])
    status = row[3] if integrity == "verified" else "file_" + integrity
    transcription = db.connection.execute(
        "SELECT source_document_id,page,reviewer,page_count_verified FROM document_transcriptions WHERE document_id=?",
        (row[0],),
    ).fetchone()
    return {"id": row[0], "sha256": row[1], "path": row[2], "status": status,
            "integrity": integrity, "pages": json.loads(row[4] or "[]"), "created_at": row[5],
            "transcription": dict(zip(("source_document_id", "page", "reviewer", "page_count_verified"), transcription)) if transcription else None}
