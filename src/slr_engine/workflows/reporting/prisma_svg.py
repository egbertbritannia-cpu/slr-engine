"""Deterministic PRISMA 2020 SVG flowchart and RIS/BibTeX reference exporters."""

from __future__ import annotations

import html
import re
import unicodedata

import bibtexparser
import rispy


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _int(mapping: dict, key: str) -> int:
    try:
        return int(mapping.get(key, 0) or 0)
    except (TypeError, ValueError):
        return 0


def _box(
    x: int,
    y: int,
    w: int,
    h: int,
    heading: str,
    lines: list[str],
    *,
    fill: str = "#ffffff",
    header_fill: str = "#efefef",
) -> str:
    parts = [
        f'<rect x="{x + 3}" y="{y + 3}" width="{w}" height="{h}" fill="#000000"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#000000" stroke-width="1.5"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="22" fill="{header_fill}" stroke="#000000" stroke-width="1.5"/>',
        (
            f'<text x="{x + w // 2}" y="{y + 15}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">'
            f"{_esc(heading)}</text>"
        ),
    ]
    start_y = y + 38
    for idx, line in enumerate(lines):
        ly = start_y + idx * 15
        parts.append(
            f'<text x="{x + w // 2}" y="{ly}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" fill="#000000">'
            f"{_esc(line)}</text>"
        )
    return "\n".join(parts)


def _arrow(x1: int, y1: int, x2: int, y2: int) -> str:
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="#000000" stroke-width="1.5" marker-end="url(#prisma-arrow)"/>'
    )


def render_prisma_svg(prisma: dict, *, title: str = "PRISMA 2020 Flow Diagram") -> str:
    """Render a deterministic, XML-escaped Classic Mac monochrome PRISMA 2020 SVG."""
    main = prisma.get("main") or {}
    snow = prisma.get("snowball") or {}
    team = prisma.get("team") or {}
    included_total = _int(prisma, "included_total")

    elements: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 640" width="960" height="640" role="img" aria-label="PRISMA 2020 Flow Diagram">',
        "<defs>",
        '<marker id="prisma-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#000000"/>',
        "</marker>",
        "</defs>",
        '<rect x="0" y="0" width="960" height="640" fill="#ffffff"/>',
        '<rect x="20" y="14" width="920" height="36" fill="#efefef" stroke="#000000" stroke-width="2"/>',
        (
            '<text x="480" y="38" text-anchor="middle" '
            'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="16" font-weight="bold" fill="#000000">'
            f"{_esc(title)}</text>"
        ),
        (
            '<text x="24" y="68" font-family="Geneva, Helvetica, Arial, sans-serif" '
            'font-size="12" font-weight="bold" fill="#000000">Identification &amp; Screening (Main Search)</text>'
        ),
        (
            '<text x="555" y="68" font-family="Geneva, Helvetica, Arial, sans-serif" '
            'font-size="12" font-weight="bold" fill="#000000">Other Methods (Snowballing)</text>'
        ),
    ]

    # Main branch boxes (left column x=24..259, exclusions x=289..514)
    elements.append(_box(24, 78, 235, 58, "Records identified", [f"n = {_int(main, 'identified')}"]))
    elements.append(_box(289, 78, 225, 58, "Removed before screening", [f"Unusable pre-V1: n = {_int(main, 'unusable_before_v1')}"]))
    elements.append(_arrow(259, 107, 287, 107))
    elements.append(_arrow(141, 136, 141, 156))

    elements.append(_box(24, 158, 235, 58, "Records screened (V1)", [f"After dedup: n = {_int(main, 'after_dedup')}"]))
    elements.append(_box(289, 158, 225, 58, "Excluded at V1", [f"n = {_int(main, 'v1_excluded')}"]))
    elements.append(_arrow(259, 187, 287, 187))
    elements.append(_arrow(141, 216, 141, 236))

    elements.append(_box(24, 238, 235, 58, "Reports sought (V2 eligible)", [f"n = {_int(main, 'v2_eligible')}"]))
    elements.append(_box(289, 238, 225, 58, "Full text unavailable", [f"n = {_int(main, 'v2_unavailable')}"]))
    elements.append(_arrow(259, 267, 287, 267))
    elements.append(_arrow(141, 296, 141, 316))

    elements.append(_box(24, 318, 235, 58, "Main full-text included", [f"V2 included: n = {_int(main, 'v2_included')}"]))
    elements.append(_box(289, 318, 225, 58, "Excluded at V2", [f"n = {_int(main, 'v2_excluded')}"]))
    elements.append(_arrow(259, 347, 287, 347))

    # Snowball branch boxes (left column x=555..745, exclusions x=765..936)
    elements.append(_box(555, 78, 190, 58, "Snowball identified", [f"n = {_int(snow, 'identified')}"]))
    elements.append(_box(765, 78, 171, 58, "Unusable pre-V1", [f"n = {_int(snow, 'unusable_before_v1')}"]))
    elements.append(_arrow(745, 107, 763, 107))
    elements.append(_arrow(650, 136, 650, 156))

    elements.append(_box(555, 158, 190, 58, "Snowball after dedup", [f"n = {_int(snow, 'after_dedup')}"]))
    elements.append(_box(765, 158, 171, 58, "Snowball V1 excluded", [f"n = {_int(snow, 'v1_excluded')}"]))
    elements.append(_arrow(745, 187, 763, 187))
    elements.append(_arrow(650, 216, 650, 236))

    elements.append(_box(555, 238, 190, 58, "Snowball V2 eligible", [f"n = {_int(snow, 'v2_eligible')}"]))
    elements.append(_box(765, 238, 171, 58, "V2 unavailable", [f"n = {_int(snow, 'v2_unavailable')}"]))
    elements.append(_arrow(745, 267, 763, 267))
    elements.append(_arrow(650, 296, 650, 316))

    elements.append(_box(555, 318, 190, 58, "Snowball included", [f"V2 included: n = {_int(snow, 'v2_included')}"]))
    elements.append(_box(765, 318, 171, 58, "Snowball V2 excluded", [f"n = {_int(snow, 'v2_excluded')}"]))
    elements.append(_arrow(745, 347, 763, 347))

    # Vertical divider between Main and Snowball branches
    elements.append('<line x1="535" y1="62" x2="535" y2="395" stroke="#000000" stroke-width="1" stroke-dasharray="4,4"/>')

    # Merge arrows into Included Total box
    elements.append(_arrow(141, 376, 141, 412))
    elements.append(_arrow(650, 376, 650, 412))
    elements.append(
        _box(
            24,
            414,
            912,
            66,
            "Studies Included in Review (Total)",
            [
                f"included_total = {included_total}",
                f"Main V2 included: {_int(main, 'v2_included')}  |  Snowball V2 included: {_int(snow, 'v2_included')}",
            ],
            header_fill="#dcdcdc",
        )
    )

    unique_team = _int(team, "unique_across_imported_members")
    if unique_team > 0:
        by_member = team.get("by_member") or {}
        member_summary = ", ".join(f"{name}: {by_member[name]}" for name in sorted(by_member))
        team_lines = [
            (
                f"Unique across imported members: {unique_team}  |  "
                f"Duplicates between members: {_int(team, 'duplicates_between_imported_members')}  |  "
                f"Sum before dedup: {_int(team, 'sum_before_team_dedup')}"
            ),
            f"Snowball before team dedup: {_int(team, 'snowball_before_team_dedup')}",
        ]
        if member_summary:
            if len(member_summary) > 120:
                member_summary = member_summary[:117] + "..."
            team_lines.append(f"By member: {member_summary}")
        elements.append(
            _box(
                24,
                500,
                912,
                104,
                "Team Deduplication Summary",
                team_lines,
                header_fill="#efefef",
            )
        )

    elements.append("</svg>")
    return "\n".join(elements) + "\n"


def _collapse_ws(value: object) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split())


def _split_authors(raw: object) -> list[str]:
    if not raw:
        return []
    if isinstance(raw, (list, tuple)):
        return [_collapse_ws(item) for item in raw if _collapse_ws(item)]
    text = _collapse_ws(raw)
    if not text:
        return []
    if ";" in text:
        return [part.strip() for part in text.split(";") if part.strip()]
    if re.search(r"\s+and\s+", text, flags=re.IGNORECASE):
        return [part.strip() for part in re.split(r"\s+and\s+", text, flags=re.IGNORECASE) if part.strip()]
    if "," in text:
        parts = [part.strip() for part in text.split(",") if part.strip()]
        # Preserve single "Surname, Given" strings when second part looks like given name / initials
        if len(parts) == 2 and (len(parts[1]) <= 6 or "." in parts[1] or " " not in parts[1]):
            return [text]
        if len(parts) > 1 and all(" " in part for part in parts):
            return parts
    return [text]


def _clean_year(value: object) -> str:
    text = _collapse_ws(value)
    match = re.search(r"(?:1|2)\d{3}", text)
    return match.group(0) if match else text


def records_to_ris(rows: list[dict]) -> bytes:
    """Serialize exported paper rows to deterministic UTF-8 RIS bytes using rispy."""
    entries: list[dict] = []
    for row in rows:
        entry: dict = {"type_of_reference": "JOUR"}
        ref_id = _collapse_ws(row.get("paper_id") or row.get("record_id"))
        if ref_id:
            entry["id"] = ref_id
        title = _collapse_ws(row.get("title"))
        if title:
            entry["title"] = title
        authors = _split_authors(row.get("authors"))
        if authors:
            entry["authors"] = authors
        year = _clean_year(row.get("year"))
        if year:
            entry["year"] = year
        doi = _collapse_ws(row.get("doi"))
        if doi:
            entry["doi"] = doi
        abstract = _collapse_ws(row.get("abstract"))
        if abstract:
            entry["abstract"] = abstract
        venue = _collapse_ws(row.get("venue") or row.get("journal"))
        if venue:
            entry["secondary_title"] = venue
        url = _collapse_ws(row.get("url"))
        if url:
            entry["urls"] = [url]
        database = _collapse_ws(row.get("database"))
        if database:
            entry["name_of_database"] = database
        entries.append(entry)
    return rispy.dumps(entries).encode("utf-8")


def _ascii_slug(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9]+", "", folded).lower()


def _make_citekey(row: dict, used: set[str]) -> str:
    authors = _split_authors(row.get("authors"))
    surname = ""
    if authors:
        first = authors[0]
        if "," in first:
            surname = first.split(",", 1)[0]
        else:
            surname = first.split()[-1] if first.split() else ""
    slug = _ascii_slug(surname)
    if not slug:
        title_words = [w for w in (_ascii_slug(word) for word in _collapse_ws(row.get("title")).split()) if w]
        slug = title_words[0] if title_words else _ascii_slug(_collapse_ws(row.get("paper_id") or row.get("record_id")))
    year = _clean_year(row.get("year"))
    base = f"{slug or 'ref'}{year}"
    key = base
    suffix = 2
    while key in used:
        key = f"{base}_{suffix}"
        suffix += 1
    used.add(key)
    return key


def _escape_bibtex_braces(text: str) -> str:
    depth = 0
    balanced = True
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                balanced = False
                break
        i += 1
    if balanced and depth == 0:
        return text
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            out.append(text[i : i + 2])
            i += 2
            continue
        if ch in ("{", "}"):
            out.append("\\" + ch)
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def records_to_bibtex(rows: list[dict]) -> bytes:
    """Serialize exported paper rows to deterministic UTF-8 BibTeX bytes using bibtexparser."""
    used_keys: set[str] = set()
    entries: list[bibtexparser.model.Entry] = []
    for row in rows:
        key = _make_citekey(row, used_keys)
        fields: list[bibtexparser.model.Field] = []
        title = _collapse_ws(row.get("title"))
        if title:
            fields.append(bibtexparser.model.Field("title", _escape_bibtex_braces(title)))
        authors = _split_authors(row.get("authors"))
        if authors:
            fields.append(bibtexparser.model.Field("author", _escape_bibtex_braces(" and ".join(authors))))
        year = _clean_year(row.get("year"))
        if year:
            fields.append(bibtexparser.model.Field("year", year))
        doi = _collapse_ws(row.get("doi"))
        if doi:
            fields.append(bibtexparser.model.Field("doi", _escape_bibtex_braces(doi)))
        abstract = _collapse_ws(row.get("abstract"))
        if abstract:
            fields.append(bibtexparser.model.Field("abstract", _escape_bibtex_braces(abstract)))
        venue = _collapse_ws(row.get("venue") or row.get("journal"))
        if venue:
            fields.append(bibtexparser.model.Field("journal", _escape_bibtex_braces(venue)))
        url = _collapse_ws(row.get("url"))
        if url:
            fields.append(bibtexparser.model.Field("url", _escape_bibtex_braces(url)))
        paper_id = _collapse_ws(row.get("paper_id") or row.get("record_id"))
        if paper_id:
            fields.append(bibtexparser.model.Field("record_id", _escape_bibtex_braces(paper_id)))
        entries.append(bibtexparser.model.Entry("article", key, fields))
    library = bibtexparser.Library(entries)
    return bibtexparser.write_string(library).encode("utf-8")
