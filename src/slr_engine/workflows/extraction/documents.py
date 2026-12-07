"""Store PDFs and their extracted page text."""

import hashlib
import ipaddress
import json
import math
import os
import re
import socket
import unicodedata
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


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def _norm_word_token(token: str) -> str:
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFKC", token).casefold())


def _search_quote_rects(pdf_page, quote: str) -> list[pymupdf.Rect]:
    cleaned = (quote or "").strip()
    if not cleaned:
        return []
    rects = pdf_page.search_for(cleaned)
    if rects:
        return rects

    collapsed = re.sub(r"\s+", " ", cleaned)
    dehyphenated = re.sub(r"\s+", " ", re.sub(r"(\w)-\s+(\w)", r"\1\2", cleaned))
    for candidate in (collapsed, dehyphenated):
        if candidate and candidate != cleaned:
            rects = pdf_page.search_for(candidate)
            if rects:
                return rects

    q_tokens = [tok for tok in (_norm_word_token(w) for w in dehyphenated.split()) if tok]
    if q_tokens:
        raw_words = pdf_page.get_text("words")
        stream: list[tuple[str, list[tuple[int, int, pymupdf.Rect]]]] = []
        idx = 0
        while idx < len(raw_words):
            x0, y0, x1, y1, text, block_no, line_no, _ = raw_words[idx]
            rect = pymupdf.Rect(x0, y0, x1, y1)
            if (
                text.endswith("-")
                and len(text) > 1
                and idx + 1 < len(raw_words)
                and (raw_words[idx + 1][5], raw_words[idx + 1][6]) != (block_no, line_no)
            ):
                nx0, ny0, nx1, ny1, ntext, nb, nl, _ = raw_words[idx + 1]
                merged = _norm_word_token(text[:-1] + ntext)
                if merged:
                    stream.append((merged, [(block_no, line_no, rect), (nb, nl, pymupdf.Rect(nx0, ny0, nx1, ny1))]))
                idx += 2
                continue
            tok = _norm_word_token(text)
            if tok:
                stream.append((tok, [(block_no, line_no, rect)]))
            idx += 1

        stream_tokens = [item[0] for item in stream]
        n = len(q_tokens)
        for start in range(len(stream_tokens) - n + 1):
            if stream_tokens[start : start + n] == q_tokens:
                by_line: dict[tuple[int, int], pymupdf.Rect] = {}
                for _, pieces in stream[start : start + n]:
                    for b_no, l_no, piece_rect in pieces:
                        key = (b_no, l_no)
                        by_line[key] = by_line[key] | piece_rect if key in by_line else pymupdf.Rect(piece_rect)
                return list(by_line.values())

    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    chunk_rects: list[pymupdf.Rect] = []
    if len(lines) > 1:
        for ln in lines:
            if len(ln.split()) >= 2 or len(ln) >= 8:
                chunk_rects.extend(pdf_page.search_for(ln))
        if chunk_rects:
            return chunk_rects

    words = collapsed.split()
    if len(words) >= 4:
        for start in range(0, len(words), 4):
            chunk = " ".join(words[start : start + 4])
            if len(chunk.split()) >= 2:
                chunk_rects.extend(pdf_page.search_for(chunk))
    return chunk_rects


def _verified_document_path(db, project_id: str, document_id: str) -> str:
    row = db.connection.execute(
        """SELECT d.path,d.sha256 FROM documents d JOIN papers p ON p.id=d.paper_id
           WHERE d.id=? AND p.project_id=?""", (document_id, project_id)
    ).fetchone()
    if not row or document_integrity(row[0], row[1]) != "verified":
        raise ValueError("Không thể mở phiên bản PDF hoặc hash không khớp.")
    return row[0]


def render_page_with_highlight(db, project_id: str, document_id: str, page: int, quote: str = "") -> dict:
    if not isinstance(page, int) or isinstance(page, bool):
        raise ValueError("Số trang nằm ngoài PDF.")
    path = _verified_document_path(db, project_id, document_id)
    with pymupdf.open(path) as document:
        if not 1 <= page <= len(document):
            raise ValueError("Số trang nằm ngoài PDF.")
        pdf_page = document[page - 1]
        page_rect = pdf_page.rect
        w = float(page_rect.width)
        h = float(page_rect.height)
        bboxes: list[list[float]] = []
        for rectangle in _search_quote_rects(pdf_page, quote):
            pdf_page.add_highlight_annot(rectangle)
            if w > 0 and h > 0:
                x0 = _clamp01((float(rectangle.x0) - float(page_rect.x0)) / w)
                y0 = _clamp01((float(rectangle.y0) - float(page_rect.y0)) / h)
                x1 = _clamp01((float(rectangle.x1) - float(page_rect.x0)) / w)
                y1 = _clamp01((float(rectangle.y1) - float(page_rect.y0)) / h)
                if x1 > x0 and y1 > y0:
                    bboxes.append([x0, y0, x1, y1])
        png = pdf_page.get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3), alpha=False, annots=True).tobytes("png")
        return {
            "png": png,
            "page": page,
            "page_count": len(document),
            "width": w,
            "height": h,
            "bboxes": bboxes,
        }


def crop_pdf_region(db, project_id: str, document_id: str, page: int, norm_bbox: tuple[float, float, float, float]) -> bytes:
    if not isinstance(page, int) or isinstance(page, bool):
        raise ValueError("Số trang nằm ngoài PDF.")
    if not isinstance(norm_bbox, (tuple, list)) or len(norm_bbox) != 4:
        raise ValueError("Vùng cắt PDF phải gồm 4 tọa độ chuẩn hóa.")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)) for v in norm_bbox):
        raise ValueError("Tọa độ vùng cắt PDF không hợp lệ.")
    x0, y0, x1, y1 = (float(v) for v in norm_bbox)
    if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
        raise ValueError("Tọa độ vùng cắt PDF phải nằm trong [0, 1] và có diện tích dương.")
    path = _verified_document_path(db, project_id, document_id)
    with pymupdf.open(path) as document:
        if not 1 <= page <= len(document):
            raise ValueError("Số trang nằm ngoài PDF.")
        pdf_page = document[page - 1]
        page_rect = pdf_page.rect
        w = float(page_rect.width)
        h = float(page_rect.height)
        clip = pymupdf.Rect(
            float(page_rect.x0) + x0 * w,
            float(page_rect.y0) + y0 * h,
            float(page_rect.x0) + x1 * w,
            float(page_rect.y0) + y1 * h,
        )
        return pdf_page.get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3), clip=clip, alpha=False).tobytes("png")


def _strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return stripped.replace("đ", "d").replace("Đ", "D")


def _normalize_sanity_text(text: str, *, fold_accents: bool = False) -> str:
    value = unicodedata.normalize("NFKC", text)
    if fold_accents:
        value = _strip_accents(value)
    value = re.sub(r"(\w)-\s+(\w)", r"\1\2", value).casefold()
    return " ".join(re.sub(r"[^\w\s]", " ", value).split())


def _author_surnames(authors: str) -> list[str]:
    surnames: list[str] = []
    seen: set[str] = set()
    ignored = {"et", "al", "jr", "sr", "ii", "iii", "iv", "dr", "prof"}

    def _add(token: str) -> None:
        if token and token not in ignored and token not in seen:
            seen.add(token)
            surnames.append(token)

    def _letters_only(part: str) -> list[str]:
        cleaned = unicodedata.normalize("NFKC", part).casefold()
        return [tok for tok in re.findall(r"[^\W\d_]+", cleaned) if len(tok) >= 2 and tok not in ignored]

    def _is_initials(part: str) -> bool:
        tokens = [t.strip(".") for t in part.split() if t.strip(".")]
        return bool(tokens) and all(len(t) <= 2 for t in tokens)

    for segment in re.split(r"[;\n]+|\s+and\s+", authors, flags=re.I):
        segment = segment.strip()
        if not segment:
            continue
        if "," in segment:
            subparts = [p.strip() for p in segment.split(",") if p.strip()]
            if len(subparts) == 2 and (len(subparts[0].split()) == 1 or _is_initials(subparts[1])):
                toks = _letters_only(subparts[0])
                if toks:
                    _add(toks[-1])
                continue
            idx = 0
            while idx < len(subparts):
                part = subparts[idx]
                if idx + 1 < len(subparts) and len(part.split()) == 1 and _is_initials(subparts[idx + 1]):
                    toks = _letters_only(part)
                    if toks:
                        _add(toks[-1])
                    idx += 2
                    continue
                toks = _letters_only(part)
                if toks:
                    _add(toks[-1])
                idx += 1
        else:
            toks = _letters_only(segment)
            if toks:
                _add(toks[-1])
    return surnames


def pdf_sanity_checks(db, paper_id: str, document_id: str) -> list[str]:
    paper = db.connection.execute("SELECT title,authors FROM papers WHERE id=?", (paper_id,)).fetchone()
    if not paper:
        raise ValueError("Không tìm thấy bài.")
    doc_row = db.connection.execute(
        "SELECT pages FROM documents WHERE id=? AND paper_id=?", (document_id, paper_id)
    ).fetchone()
    if not doc_row:
        raise ValueError("Không tìm thấy tài liệu.")

    pages = json.loads(doc_row[0] or "[]")
    first_pages = "\n".join(str(p or "") for p in pages[:2])
    norm_pages = _normalize_sanity_text(first_pages)
    norm_pages_ascii = _normalize_sanity_text(first_pages, fold_accents=True)
    compact_pages = norm_pages.replace(" ", "")
    compact_pages_ascii = norm_pages_ascii.replace(" ", "")

    warnings: list[str] = []
    title = (paper[0] or "").strip()
    if title:
        norm_title = _normalize_sanity_text(title)
        norm_title_ascii = _normalize_sanity_text(title, fold_accents=True)
        compact_title = norm_title.replace(" ", "")
        compact_title_ascii = norm_title_ascii.replace(" ", "")
        title_found = (
            (norm_title and norm_title in norm_pages)
            or (norm_title_ascii and norm_title_ascii in norm_pages_ascii)
            or (len(compact_title) >= 12 and compact_title in compact_pages)
            or (len(compact_title_ascii) >= 12 and compact_title_ascii in compact_pages_ascii)
        )
        if not title_found:
            warnings.append("title_not_in_pdf")

    authors = (paper[1] or "").strip()
    surnames = _author_surnames(authors) if authors else []
    if surnames:
        page_words = set(norm_pages.split())
        page_words_ascii = set(norm_pages_ascii.split())
        if not any(name in page_words or _strip_accents(name) in page_words_ascii for name in surnames):
            warnings.append("author_not_in_pdf")

    return warnings


def render_evidence_page(db, project_id: str, document_id: str, page: int, quote: str) -> bytes:
    return render_page_with_highlight(db, project_id, document_id, page, quote)["png"]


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
    path = Path(original["path"])
    now = datetime.now(timezone.utc).isoformat()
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


def _extract_tables_from_pdf_page(pdf_page) -> list[dict]:
    finder = pdf_page.find_tables()
    tables = getattr(finder, "tables", None) or []
    results: list[dict] = []
    for table in tables:
        raw_rows = table.extract() or []
        rows = [
            [(str(cell).strip() if cell is not None else "") for cell in row]
            for row in raw_rows
        ]
        bbox = [float(coord) for coord in table.bbox]
        markdown = ""
        if hasattr(table, "to_markdown"):
            markdown = (table.to_markdown() or "").strip()
        if not markdown and rows:
            header = rows[0]
            lines = [
                "| " + " | ".join(header) + " |",
                "| " + " | ".join("---" for _ in header) + " |",
            ]
            for row in rows[1:]:
                padded = list(row) + [""] * max(0, len(header) - len(row))
                lines.append("| " + " | ".join(padded[: len(header)]) + " |")
            markdown = "\n".join(lines)
        results.append({"bbox": bbox, "rows": rows, "markdown": markdown})
    return results


def extract_page_tables(pdf_path: str | Path, page: int) -> list[dict]:
    if not isinstance(page, int) or isinstance(page, bool) or page < 1:
        raise ValueError("Số trang nằm ngoài PDF.")
    path = Path(pdf_path)
    with pymupdf.open(str(path)) as document:
        if not 1 <= page <= len(document):
            raise ValueError("Số trang nằm ngoài PDF.")
        return _extract_tables_from_pdf_page(document[page - 1])


def extract_all_tables(db, project_id: str, document_id: str) -> dict[int, list[dict]]:
    path = _verified_document_path(db, project_id, document_id)
    tables_by_page: dict[int, list[dict]] = {}
    with pymupdf.open(path) as document:
        for page_num in range(1, len(document) + 1):
            extracted = _extract_tables_from_pdf_page(document[page_num - 1])
            if extracted:
                tables_by_page[page_num] = extracted
    return tables_by_page


_REF_HEADING_RE = re.compile(
    r"^\s*(?:(?:\d+(?:\.\d+)*|[IVXLC]+)\.?\s+)?(?:references|bibliography|works\s+cited|literature\s+cited)\s*:?\s*$",
    re.I,
)
_REF_STOP_HEADING_RE = re.compile(
    r"^\s*(?:(?:\d+(?:\.\d+)*|[IVXLC]+)\.?\s+)?(?:appendix(?:\s+[a-z0-9]+)?|appendices|supplementary\s+material(?:s)?|about\s+the\s+authors)\s*:?\s*$",
    re.I,
)
_NUMBERED_REF_RE = re.compile(
    r"^\s*(?:\[(\d{1,3})\]|\((\d{1,3})\)|(\d{1,3})[.)])\s+(\S.*)$"
)
_BULLET_REF_RE = re.compile(r"^\s*(?:[•\-\*]|\u2022)\s+(\S.*)$")
_AUTHOR_START_RE = re.compile(
    r"^(?:[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’-]+,\s*(?:[A-Z]\.|[A-Z][a-z]+)|[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’-]+\s+[A-Z]{1,3}[.,\s])"
)
_DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
_YEAR_RE = re.compile(r"(?<!\d)((?:19|20)\d{2})(?!\d)")


def _clean_doi(raw_doi: str) -> str:
    doi = raw_doi.strip()
    while doi and doi[-1] in ".,;:>'\"":
        doi = doi[:-1]
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1]
    while doi.endswith("]") and doi.count("]") > doi.count("["):
        doi = doi[:-1]
    while doi and doi[-1] in ".,;:>'\"":
        doi = doi[:-1]
    return doi.lower()


def _extract_ref_title(entry_text: str) -> str:
    stripped = re.sub(
        r"^\s*(?:\[\d{1,3}\]|\(\d{1,3}\)|\d{1,3}[.)]|[•\-\*]|\u2022)\s+",
        "",
        entry_text.strip(),
    )
    cleaned = re.sub(r"\b(?:https?://\S+|doi:\s*\S+)", "", stripped, flags=re.I)
    cleaned = _DOI_RE.sub("", cleaned)
    cleaned = " ".join(cleaned.split()).strip(" .;,")
    if not cleaned:
        return ""

    quoted = re.search(r'["“]([^"”]{6,})["”]', cleaned)
    if quoted:
        return quoted.group(1).strip().rstrip(".,;:")

    apa_match = re.search(r"\((?:19|20)\d{2}[a-z]?\)\s*\.?\s*(.+)", cleaned)
    if apa_match:
        after_year = apa_match.group(1).strip()
        parts = re.split(r"(?<=[a-z0-9\)\]\"])\.\s+|[?!]\s+", after_year, maxsplit=1)
        if parts and parts[0].strip(" .;,"):
            return parts[0].strip(" .;,")

    segments = [seg.strip(" .;,") for seg in re.split(r"\.\s+|[?!]\s+", cleaned) if seg.strip(" .;,")]
    if len(segments) >= 2:
        for seg in segments[1:]:
            if re.match(r"^(?:19|20)\d{2}[a-z]?(?:[:;,]|$)", seg):
                continue
            if re.match(r"^(?:[A-Z]\.|&|and\b)", seg) and len(seg.split()) <= 5:
                continue
            if len(seg.split()) >= 2 or len(seg) >= 12:
                return seg
        return segments[1]
    return segments[0] if segments else ""


def _parse_reference_entry(lines: list[str]) -> dict | None:
    joined = "\n".join(line.strip() for line in lines if line.strip())
    if not joined:
        return None
    dehyphenated = re.sub(r"(?<![/\d])([A-Za-z]{2,})-\s*\r?\n\s*([a-z]{2,})", r"\1\2", joined)
    raw = " ".join(dehyphenated.split())
    if len(raw) < 10:
        return None

    doi_match = _DOI_RE.search(raw)
    doi = _clean_doi(doi_match.group(0)) if doi_match else None

    text_no_doi = re.sub(r"\b(?:https?://\S+|doi:\s*\S+)", "", raw, flags=re.I)
    text_no_doi = _DOI_RE.sub("", text_no_doi)
    paren_year = re.search(r"\(((?:19|20)\d{2})[a-z]?\)", text_no_doi)
    if paren_year:
        year = paren_year.group(1)
    else:
        years = _YEAR_RE.findall(text_no_doi)
        year = years[-1] if years else ""

    title = _extract_ref_title(raw)
    return {"raw": raw, "title": title, "year": year, "doi": doi}


def mine_pdf_references(pages: list[str]) -> list[dict]:
    if not pages:
        return []

    page_lines = [str(page or "").splitlines() for page in pages]
    matches: list[tuple[int, int]] = []
    for p_idx, lines in enumerate(page_lines):
        for l_idx, line in enumerate(lines):
            if _REF_HEADING_RE.match(line):
                matches.append((p_idx, l_idx))
    if not matches:
        return []

    start_page, start_line = matches[0]
    if len(matches) > 1:
        later_half = [m for m in matches if m[0] >= len(pages) // 2]
        if later_half and start_page == 0:
            start_page, start_line = later_half[0]
        elif len(pages) >= 4:
            non_first = [m for m in matches if m[0] >= 1]
            if non_first and start_page == 0:
                start_page, start_line = non_first[0]

    collected_lines: list[str] = []
    stopped = False
    for p_idx in range(start_page, len(page_lines)):
        lines = page_lines[p_idx]
        begin = start_line + 1 if p_idx == start_page else 0
        for line in lines[begin:]:
            stripped = line.strip()
            if _REF_HEADING_RE.match(stripped):
                # Skip repeated running page header like "References" on continuation pages.
                continue
            if collected_lines and _REF_STOP_HEADING_RE.match(stripped):
                stopped = True
                break
            collected_lines.append(stripped)
        if stopped:
            break

    entries: list[list[str]] = []
    current: list[str] = []

    def _flush() -> None:
        if current:
            entries.append(list(current))
            current.clear()

    def _looks_complete(buf: list[str]) -> bool:
        if not buf:
            return False
        tail = buf[-1].strip()
        joined = " ".join(buf)
        return (
            tail.endswith((".", ")", "]"))
            or bool(_DOI_RE.search(tail))
            or bool(_YEAR_RE.search(joined))
        )

    for line in collected_lines:
        if not line:
            _flush()
            continue
        if _NUMBERED_REF_RE.match(line) or _BULLET_REF_RE.match(line):
            _flush()
            current.append(line)
            continue
        if current and _AUTHOR_START_RE.match(line) and _looks_complete(current):
            _flush()
            current.append(line)
            continue
        current.append(line)
    _flush()

    results: list[dict] = []
    for buf in entries:
        parsed = _parse_reference_entry(buf)
        if parsed:
            results.append(parsed)
    return results
