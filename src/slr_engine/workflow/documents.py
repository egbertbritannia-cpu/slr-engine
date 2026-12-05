"""Store PDFs and their extracted page text."""

import hashlib
import ipaddress
import json
import os
import socket
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse, quote
from uuid import uuid4

import httpx
import pymupdf

from slr_engine.core.endpoints import offline_testing, unpaywall_base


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


def _validate_downloaded_pdf(data: bytes) -> None:
    if not data.startswith(b"%PDF-"):
        raise ValueError("Nguồn không trả về tệp PDF.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if not document.page_count:
                raise ValueError("PDF không có trang.")
            for page in document:
                page.get_text()
    except Exception as exc:
        raise ValueError("PDF không thể đọc được, thử nguồn tiếp theo.") from exc


def resolve_oa_candidates(db, project_id: str, paper_id: str, *, email: str = "") -> list[dict]:
    paper = db.connection.execute(
        "SELECT doi,metadata FROM papers WHERE id=? AND project_id=?", (paper_id, project_id)
    ).fetchone()
    if not paper:
        raise ValueError("Không tìm thấy bài.")
    candidates = []
    source_records = db.connection.execute(
        "SELECT raw FROM source_records WHERE paper_id=? ORDER BY rowid", (paper_id,)
    ).fetchall()
    for raw, in [(paper[1],), *source_records]:
        try:
            data = json.loads(raw)
            location = data.get("best_oa_location") or {}
            access = data.get("open_access") or {}
            if access.get("is_oa") and location.get("pdf_url"):
                candidates.append({"url": location["pdf_url"], "source": "metadata"})
        except (ValueError, AttributeError, TypeError):
            continue
    email = email.strip() or os.environ.get("UNPAYWALL_EMAIL", "").strip()
    if paper[0] and email:
        lookup_url = ""
        try:
            lookup_url = unpaywall_base() + "/v2/" + quote(paper[0], safe="/")
            response = httpx.get(lookup_url, params={"email": email}, timeout=30)
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            with db.connection:
                db.connection.execute(
                    "INSERT INTO ai_pdf_attempts VALUES (?,?,?,?,?,?,?,?)",
                    (str(uuid4()), project_id, paper_id, "unpaywall", lookup_url,
                     "failed", type(exc).__name__, datetime.now(timezone.utc).isoformat()),
                )
            if not candidates:
                raise
            payload = {}
        locations = [payload.get("best_oa_location")] + (payload.get("oa_locations") or [])
        for location in locations:
            if isinstance(location, dict) and location.get("url_for_pdf"):
                candidates.append({"url": location["url_for_pdf"], "source": "unpaywall"})
    unique = {}
    for candidate in candidates:
        unique.setdefault(candidate["url"], candidate)
    return list(unique.values())


def fetch_oa_with_fallback(db, project_id: str, paper_id: str, *, email: str = "") -> str:
    candidates = resolve_oa_candidates(db, project_id, paper_id, email=email)
    errors = []
    for candidate in candidates:
        url = candidate["url"]
        try:
            for _ in range(6):
                parsed = urlparse(url)
                if offline_testing():
                    allowed_urls = [os.environ.get(name, "") for name in (
                        "SLR_OPENALEX_BASE_URL", "SLR_SEMANTIC_SCHOLAR_BASE_URL", "SLR_UNPAYWALL_BASE_URL"
                    )]
                    allowed = {(urlparse(value).hostname, urlparse(value).port) for value in allowed_urls if value}
                    if (parsed.scheme != "http" or parsed.hostname != "127.0.0.1"
                            or parsed.username or parsed.password or parsed.port == 11434
                            or (parsed.hostname, parsed.port) not in allowed):
                        raise ValueError("PDF offline phải nằm trên dịch vụ giả lập đã cấu hình.")
                else:
                    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                        raise ValueError("Liên kết PDF phải là HTTPS công khai.")
                    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
                    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
                        raise ValueError("Địa chỉ PDF không phải máy chủ công khai.")
                with httpx.stream("GET", url, timeout=60, follow_redirects=False) as response:
                    if response.is_redirect:
                        location = response.headers.get("location")
                        if not location:
                            raise ValueError("Chuyển hướng PDF thiếu địa chỉ.")
                        url = urljoin(url, location)
                        continue
                    response.raise_for_status()
                    data = bytearray()
                    for chunk in response.iter_bytes():
                        data.extend(chunk)
                        if len(data) > 50 * 1024 * 1024:
                            raise ValueError("PDF vượt giới hạn 50 MB.")
                    _validate_downloaded_pdf(bytes(data))
                    document_id = attach_pdf(db, project_id, paper_id, bytes(data), source=candidate["source"],
                                             url=url, access_basis="open_access_metadata")
                    with db.connection:
                        db.connection.execute(
                            "INSERT INTO ai_pdf_attempts VALUES (?,?,?,?,?,?,?,?)",
                            (str(uuid4()), project_id, paper_id, candidate["source"], url,
                             "complete", None, datetime.now(timezone.utc).isoformat()),
                        )
                    return document_id
            raise ValueError("Quá nhiều chuyển hướng PDF.")
        except (httpx.HTTPError, OSError, ValueError) as exc:
            errors.append(f"{candidate['source']}: {exc}")
            with db.connection:
                db.connection.execute(
                    "INSERT INTO ai_pdf_attempts VALUES (?,?,?,?,?,?,?,?)",
                    (str(uuid4()), project_id, paper_id, candidate["source"], url,
                     "failed", str(exc), datetime.now(timezone.utc).isoformat()),
                )
    raise ValueError("Không tải được PDF mở. " + "; ".join(errors))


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


def render_evidence_page(db, project_id: str, document_id: str, page: int, quote: str) -> bytes:
    row = db.connection.execute(
        """SELECT d.path,d.sha256 FROM documents d JOIN papers p ON p.id=d.paper_id
           WHERE d.id=? AND p.project_id=?""", (document_id, project_id)
    ).fetchone()
    if not row or document_integrity(row[0], row[1]) != "verified":
        raise ValueError("Không thể mở phiên bản PDF hoặc hash không khớp.")
    with pymupdf.open(row[0]) as document:
        if not 1 <= page <= len(document):
            raise ValueError("Số trang nằm ngoài PDF.")
        pdf_page = document[page - 1]
        if quote.strip():
            for rectangle in pdf_page.search_for(quote):
                pdf_page.add_highlight_annot(rectangle)
        return pdf_page.get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3), alpha=False, annots=True).tobytes("png")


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
