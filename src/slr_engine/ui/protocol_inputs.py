"""Parse protocol form fields from the Classic interface."""

import re

_SIMPLE_FIELD_TYPES = ("text", "number", "url", "boolean", "integer", "date")
_CHOICE_FIELD_TYPES = ("select_one", "select_many")
_FIELD_PREFIX_RE = re.compile(r'^[A-Za-z][A-Za-z0-9_-]*:(?:"[^"]+"|[^\s()"]+)$')


def lines(value: str) -> list[str]:
    return [line.strip() for line in value.splitlines() if line.strip()]


def parse_fields(value: str) -> list[dict]:
    result = []
    for line in lines(value):
        head, pipe, raw_options = line.partition("|")
        if pipe:
            name, separator, kind = head.rpartition(":")
            kind_clean = kind.strip()
            if not separator or not name.strip() or kind_clean not in _CHOICE_FIELD_TYPES:
                raise ValueError(
                    "Trường lựa chọn có dạng Tên:select_one|opt1;opt2 hoặc Tên:select_many|opt1;opt2."
                )
            parts = [opt.strip() for opt in raw_options.split(";")]
            if not raw_options.strip() or not parts or any(not opt for opt in parts):
                raise ValueError("Danh sách lựa chọn không được rỗng hoặc chứa mục trống.")
            if len(set(parts)) != len(parts):
                raise ValueError("Các lựa chọn trong cùng một trường không được trùng lặp.")
            result.append({"name": name.strip(), "type": kind_clean, "options": parts})
        else:
            name, separator, kind = line.rpartition(":")
            kind_clean = kind.strip()
            if not separator or not name.strip() or kind_clean not in _SIMPLE_FIELD_TYPES:
                raise ValueError(
                    "Mỗi trường có dạng Tên:text/number/url/boolean/integer/date hoặc Tên:select_one|opt1;opt2."
                )
            result.append({"name": name.strip(), "type": kind_clean})
    return result


def format_fields(fields: list[dict]) -> str:
    rendered = []
    for field in fields:
        kind = field.get("type", "text")
        options = field.get("options") or []
        if kind in _CHOICE_FIELD_TYPES and options:
            rendered.append(f"{field['name']}:{kind}|{';'.join(options)}")
        else:
            rendered.append(f"{field['name']}:{kind}")
    return "\n".join(rendered)


def parse_source_queries(value: str) -> dict[str, str]:
    queries = {}
    for line in lines(value):
        source, separator, query = line.partition("|")
        source, query = source.strip(), query.strip()
        if not separator or not source or not query or source in queries:
            raise ValueError("Mỗi truy vấn riêng có dạng Nguồn | Truy vấn, không lặp tên nguồn.")
        queries[source] = query
    return queries


def _split_picoc_terms(raw: object) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, (list, tuple)):
        items: list[str] = []
        for entry in raw:
            if isinstance(entry, str):
                items.extend(_split_picoc_terms(entry))
        return items
    if not isinstance(raw, str):
        return []
    return [part.strip() for part in re.split(r"[;\n,]+", raw) if part.strip()]


def _format_picoc_term(term: str) -> str:
    cleaned = term.strip()
    if len(cleaned) >= 2 and cleaned.startswith('"') and cleaned.endswith('"'):
        cleaned = cleaned[1:-1].strip()
    if not cleaned:
        return ""
    if _FIELD_PREFIX_RE.fullmatch(cleaned):
        return cleaned
    if (
        any(ch.isspace() for ch in cleaned)
        or any(ch in cleaned for ch in ('(', ')', '"', ':'))
        or cleaned.upper() in ("AND", "OR", "NOT")
        or cleaned.upper().startswith("NEAR/")
    ):
        escaped = cleaned.replace('"', '\\"')
        return f'"{escaped}"'
    return cleaned


def build_picoc_boolean_query(rows: list[dict]) -> str:
    """Build a canonical Boolean query from Parsifal-style P/I/C/O/C keyword-synonym rows."""
    if not isinstance(rows, list):
        return ""
    groups: list[str] = []
    for row in rows:
        if not isinstance(row, dict) or row.get("enabled", True) is False:
            continue
        raw_terms: list[str] = []
        for key in ("terms", "keywords", "keyword", "term", "synonyms"):
            if key in row:
                raw_terms.extend(_split_picoc_terms(row.get(key)))
        formatted_terms: list[str] = []
        seen: set[str] = set()
        for raw_term in raw_terms:
            formatted = _format_picoc_term(raw_term)
            if not formatted:
                continue
            marker = formatted.casefold()
            if marker not in seen:
                seen.add(marker)
                formatted_terms.append(formatted)
        if not formatted_terms:
            continue
        if len(formatted_terms) == 1:
            groups.append(formatted_terms[0])
        else:
            groups.append("(" + " OR ".join(formatted_terms) + ")")
    return " AND ".join(groups)
