"""Pure-stdlib OOXML (.xlsx) workbook export and parser for evidence extraction."""

import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile

from slr_engine.workflows.extraction.documents import latest_document
from slr_engine.workflows.extraction.evidence import FIELDS, evidence_for
from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.screening.screening import current_v2

_MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
_CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
_XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
_INVALID_XML_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_FIXED_ZIP_DT = (1980, 1, 1, 0, 0, 0)
_MAX_XLSX_COLS = 16_384
_MAX_XLSX_ROWS = 1_048_576
_MAX_XML_BYTES = 50 * 1024 * 1024


def _xml_safe(text: str) -> str:
    return _INVALID_XML_RE.sub("", text)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _index_to_col(idx: int) -> str:
    n = idx + 1
    chars = []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(ord("A") + rem))
    return "".join(reversed(chars))


def _col_to_index(ref: str) -> int:
    letters = "".join(ch for ch in ref if ch.isalpha()).upper()
    if not letters:
        return 0
    if len(letters) > 3:
        raise ValueError("Tham chiếu cột vượt quá giới hạn OOXML (XFD / 16.384).")
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    if idx > _MAX_XLSX_COLS:
        raise ValueError("Tham chiếu cột vượt quá giới hạn OOXML (XFD / 16.384).")
    return idx - 1


def _row_number(ref: str, default: int) -> int:
    digits = "".join(ch for ch in ref if ch.isdigit())
    num = int(digits) if digits else default
    if num < 1 or num > _MAX_XLSX_ROWS:
        raise ValueError("Tham chiếu dòng vượt quá giới hạn OOXML (1.048.576).")
    return num


def _read_zip_member(zf: zipfile.ZipFile, name: str, max_bytes: int | None = None) -> bytes:
    limit = _MAX_XML_BYTES if max_bytes is None else max_bytes
    info = zf.getinfo(name)
    if info.file_size > limit:
        raise ValueError(f"Thành phần {name} vượt quá giới hạn {limit // (1024 * 1024)} MiB.")
    chunks = []
    total = 0
    with zf.open(info, "r") as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > limit:
                raise ValueError(f"Thành phần {name} vượt quá giới hạn {limit // (1024 * 1024)} MiB.")
            chunks.append(chunk)
    return b"".join(chunks)


class _SharedStrings:
    def __init__(self) -> None:
        self.items: list[str] = []
        self._index: dict[str, int] = {}

    def add(self, text: str) -> int:
        safe = _xml_safe(text)
        idx = self._index.get(safe)
        if idx is None:
            idx = len(self.items)
            self.items.append(safe)
            self._index[safe] = idx
        return idx

    def to_xml(self) -> bytes:
        root = ET.Element(f"{{{_MAIN_NS}}}sst", {
            "count": str(len(self.items)),
            "uniqueCount": str(len(self.items)),
        })
        for text in self.items:
            si = ET.SubElement(root, f"{{{_MAIN_NS}}}si")
            t = ET.SubElement(si, f"{{{_MAIN_NS}}}t")
            if text != text.strip():
                t.set(_XML_SPACE, "preserve")
            t.text = text
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _worksheet_xml(rows: list[list], strings: _SharedStrings) -> bytes:
    root = ET.Element(f"{{{_MAIN_NS}}}worksheet")
    sheet_data = ET.SubElement(root, f"{{{_MAIN_NS}}}sheetData")
    for r_idx, row in enumerate(rows, 1):
        row_el = ET.SubElement(sheet_data, f"{{{_MAIN_NS}}}row", {"r": str(r_idx)})
        for c_idx, value in enumerate(row):
            if value is None or value == "":
                continue
            coord = f"{_index_to_col(c_idx)}{r_idx}"
            if isinstance(value, bool):
                cell = ET.SubElement(row_el, f"{{{_MAIN_NS}}}c", {"r": coord, "t": "b"})
                v = ET.SubElement(cell, f"{{{_MAIN_NS}}}v")
                v.text = "1" if value else "0"
            elif isinstance(value, (int, float)):
                cell = ET.SubElement(row_el, f"{{{_MAIN_NS}}}c", {"r": coord, "t": "n"})
                v = ET.SubElement(cell, f"{{{_MAIN_NS}}}v")
                v.text = str(value)
            else:
                idx = strings.add(str(value))
                cell = ET.SubElement(row_el, f"{{{_MAIN_NS}}}c", {"r": coord, "t": "s"})
                v = ET.SubElement(cell, f"{{{_MAIN_NS}}}v")
                v.text = str(idx)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _build_xlsx(sheets: list[tuple[str, list[list]]]) -> bytes:
    ET.register_namespace("", _MAIN_NS)
    ET.register_namespace("r", _REL_NS)
    strings = _SharedStrings()
    sheet_xmls = [(_name, _worksheet_xml(rows, strings)) for _name, rows in sheets]

    ct_root = ET.Element(f"{{{_CT_NS}}}Types")
    ET.SubElement(ct_root, f"{{{_CT_NS}}}Default", {
        "Extension": "rels",
        "ContentType": "application/vnd.openxmlformats-package.relationships+xml",
    })
    ET.SubElement(ct_root, f"{{{_CT_NS}}}Default", {
        "Extension": "xml",
        "ContentType": "application/xml",
    })
    ET.SubElement(ct_root, f"{{{_CT_NS}}}Override", {
        "PartName": "/xl/workbook.xml",
        "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml",
    })
    for idx in range(1, len(sheet_xmls) + 1):
        ET.SubElement(ct_root, f"{{{_CT_NS}}}Override", {
            "PartName": f"/xl/worksheets/sheet{idx}.xml",
            "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml",
        })
    ET.SubElement(ct_root, f"{{{_CT_NS}}}Override", {
        "PartName": "/xl/sharedStrings.xml",
        "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml",
    })
    ET.SubElement(ct_root, f"{{{_CT_NS}}}Override", {
        "PartName": "/xl/styles.xml",
        "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml",
    })

    pkg_rels = ET.Element(f"{{{_PKG_REL_NS}}}Relationships")
    ET.SubElement(pkg_rels, f"{{{_PKG_REL_NS}}}Relationship", {
        "Id": "rId1",
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument",
        "Target": "xl/workbook.xml",
    })

    wb = ET.Element(f"{{{_MAIN_NS}}}workbook", {f"{{{_REL_NS}}}r": ""})
    wb.attrib.pop(f"{{{_REL_NS}}}r", None)
    sheets_el = ET.SubElement(wb, f"{{{_MAIN_NS}}}sheets")
    wb_rels = ET.Element(f"{{{_PKG_REL_NS}}}Relationships")
    for idx, (name, _) in enumerate(sheet_xmls, 1):
        rid = f"rId{idx}"
        ET.SubElement(sheets_el, f"{{{_MAIN_NS}}}sheet", {
            "name": name,
            "sheetId": str(idx),
            f"{{{_REL_NS}}}id": rid,
        })
        ET.SubElement(wb_rels, f"{{{_PKG_REL_NS}}}Relationship", {
            "Id": rid,
            "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet",
            "Target": f"worksheets/sheet{idx}.xml",
        })
    ss_rid = f"rId{len(sheet_xmls) + 1}"
    st_rid = f"rId{len(sheet_xmls) + 2}"
    ET.SubElement(wb_rels, f"{{{_PKG_REL_NS}}}Relationship", {
        "Id": ss_rid,
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings",
        "Target": "sharedStrings.xml",
    })
    ET.SubElement(wb_rels, f"{{{_PKG_REL_NS}}}Relationship", {
        "Id": st_rid,
        "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles",
        "Target": "styles.xml",
    })

    styles = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        b'<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
        b'<fills count="1"><fill><patternFill patternType="none"/></fill></fills>'
        b'<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        b'<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        b'<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
        b'</styleSheet>'
    )

    entries = [
        ("[Content_Types].xml", ET.tostring(ct_root, encoding="utf-8", xml_declaration=True)),
        ("_rels/.rels", ET.tostring(pkg_rels, encoding="utf-8", xml_declaration=True)),
        ("xl/workbook.xml", ET.tostring(wb, encoding="utf-8", xml_declaration=True)),
        ("xl/_rels/workbook.xml.rels", ET.tostring(wb_rels, encoding="utf-8", xml_declaration=True)),
        ("xl/sharedStrings.xml", strings.to_xml()),
        ("xl/styles.xml", styles),
    ]
    for idx, (_, xml_bytes) in enumerate(sheet_xmls, 1):
        entries.append((f"xl/worksheets/sheet{idx}.xml", xml_bytes))

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, payload in entries:
            info = zipfile.ZipInfo(arcname, date_time=_FIXED_ZIP_DT)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, payload)
    return buf.getvalue()


def export_extraction_workbook(db, project_id: str, revision: str) -> bytes:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    custom = protocol["content"].get("evidence_fields") or []
    if custom and protocol["content"].get("profile") != "SWT302 W7":
        fields = [dict(item) for item in custom]
    else:
        fields = [{"name": name, "type": "text"} for name in FIELDS]
    field_names = [item["name"].strip() for item in fields]

    headers = ["paper_id", "title", "document_id"]
    for name in field_names:
        headers.extend([name, f"{name}_page", f"{name}_quote", f"{name}_reviewer"])

    papers = db.connection.execute("""
        SELECT DISTINCT p.id, p.title
        FROM papers p
        JOIN source_records s ON s.paper_id=p.id
        JOIN source_runs r ON r.id=s.run_id
        WHERE p.project_id=? AND r.protocol_id=? AND r.scope='official'
          AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)
        ORDER BY p.id
    """, (project_id, revision)).fetchall()

    extraction_rows: list[list] = [headers]
    for paper_id, title in papers:
        v2 = current_v2(db, paper_id, revision)
        if not v2 or v2["label"] != "INCLUDE":
            continue
        doc = latest_document(db, paper_id)
        doc_id = doc["id"] if doc else ""
        latest_ev = {item["field"]: item for item in evidence_for(db, paper_id, revision)}
        row: list = [paper_id, title, doc_id]
        for name in field_names:
            ev = latest_ev.get(name)
            if ev:
                row.extend([
                    ev["value"],
                    ev["page"] if ev["page"] is not None else "",
                    ev["quote"],
                    ev["reviewer"],
                ])
            else:
                row.extend(["", "", "", ""])
        extraction_rows.append(row)

    schema_rows = [
        ["key", "value"],
        ["protocol_hash", protocol["hash"] or ""],
        ["fields", json.dumps(fields, ensure_ascii=False, sort_keys=True, separators=(",", ":"))],
    ]
    return _build_xlsx([("Extraction", extraction_rows), ("Schema", schema_rows)])


def _read_shared_strings(zf: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(_read_zip_member(zf, "xl/sharedStrings.xml"))
    strings = []
    for si in root:
        if _local(si.tag) != "si":
            continue
        parts = [el.text or "" for el in si.iter() if _local(el.tag) == "t"]
        strings.append("".join(parts))
    return strings


def _parse_cell_value(cell: ET.Element, shared_strings: list[str]):
    cell_type = cell.attrib.get("t")
    if cell_type == "inlineStr":
        parts = [el.text or "" for el in cell.iter() if _local(el.tag) == "t"]
        return "".join(parts)
    v_el = next((child for child in cell if _local(child.tag) == "v"), None)
    if v_el is None or v_el.text is None:
        return ""
    raw = v_el.text
    if cell_type == "s":
        idx = int(raw)
        if not 0 <= idx < len(shared_strings):
            raise ValueError("Chỉ số sharedStrings không hợp lệ.")
        return shared_strings[idx]
    if cell_type in ("str", "e"):
        return raw
    if cell_type == "b":
        return "true" if raw.strip() in ("1", "true", "TRUE") else "false"
    # Numeric (t="n" or omitted)
    text = raw.strip()
    if re.fullmatch(r"[+-]?[0-9]+", text):
        return int(text)
    try:
        return float(text)
    except ValueError:
        return raw


def _parse_sheet_rows(xml_bytes: bytes, shared_strings: list[str]) -> list[list]:
    root = ET.fromstring(xml_bytes)
    sheet_data = next((el for el in root if _local(el.tag) == "sheetData"), None)
    if sheet_data is None:
        return []
    parsed_rows: dict[int, dict[int, object]] = {}
    seq_row = 0
    for row_el in sheet_data:
        if _local(row_el.tag) != "row":
            continue
        seq_row += 1
        r_attr = row_el.attrib.get("r", "")
        r_num = int(r_attr) if r_attr.isdigit() else seq_row
        if r_num < 1 or r_num > _MAX_XLSX_ROWS:
            raise ValueError("Tham chiếu dòng vượt quá giới hạn OOXML (1.048.576).")
        cells = parsed_rows.setdefault(r_num, {})
        next_col = 0
        for cell in row_el:
            if _local(cell.tag) != "c":
                continue
            ref = cell.attrib.get("r", "")
            if ref and any(ch.isdigit() for ch in ref):
                _row_number(ref, r_num)
            col_idx = _col_to_index(ref) if any(ch.isalpha() for ch in ref) else next_col
            if col_idx < 0 or col_idx >= _MAX_XLSX_COLS:
                raise ValueError("Tham chiếu cột vượt quá giới hạn OOXML (XFD / 16.384).")
            next_col = col_idx + 1
            cells[col_idx] = _parse_cell_value(cell, shared_strings)
    if not parsed_rows:
        return []
    result = []
    for r_num in sorted(parsed_rows):
        row_map = parsed_rows[r_num]
        row_width = (max(row_map) + 1) if row_map else 0
        result.append([row_map.get(c, "") for c in range(row_width)])
    return result


def parse_extraction_workbook(blob: bytes) -> dict:
    if not isinstance(blob, (bytes, bytearray)):
        raise ValueError("Dữ liệu workbook phải là bytes.")
    try:
        with zipfile.ZipFile(io.BytesIO(blob), "r") as zf:
            names = set(zf.namelist())
            if "xl/workbook.xml" not in names or "xl/_rels/workbook.xml.rels" not in names:
                raise ValueError("Tệp .xlsx thiếu workbook.xml.")
            wb_root = ET.fromstring(_read_zip_member(zf, "xl/workbook.xml"))
            rels_root = ET.fromstring(_read_zip_member(zf, "xl/_rels/workbook.xml.rels"))
            rel_targets = {}
            for rel in rels_root:
                if _local(rel.tag) != "Relationship":
                    continue
                rid = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "").lstrip("/")
                if not target.startswith("xl/"):
                    target = "xl/" + target
                rel_targets[rid] = target

            sheet_paths: dict[str, str] = {}
            for sheet in wb_root.iter():
                if _local(sheet.tag) != "sheet":
                    continue
                name = sheet.attrib.get("name", "")
                rid = next(
                    (val for key, val in sheet.attrib.items() if _local(key) == "id"),
                    "",
                )
                if name and rid in rel_targets:
                    sheet_paths[name] = rel_targets[rid]

            if "Extraction" not in sheet_paths or sheet_paths["Extraction"] not in names:
                raise ValueError("Workbook thiếu sheet Extraction.")
            if "Schema" not in sheet_paths or sheet_paths["Schema"] not in names:
                raise ValueError("Workbook thiếu sheet Schema.")

            shared_strings = _read_shared_strings(zf)
            extraction_grid = _parse_sheet_rows(_read_zip_member(zf, sheet_paths["Extraction"]), shared_strings)
            schema_grid = _parse_sheet_rows(_read_zip_member(zf, sheet_paths["Schema"]), shared_strings)
    except ValueError:
        raise
    except (zipfile.BadZipFile, ET.ParseError, KeyError, UnicodeDecodeError) as exc:
        raise ValueError("Không đọc được tệp .xlsx.") from exc

    schema: dict = {}
    for row in schema_grid:
        if len(row) < 2:
            continue
        k = str(row[0]).strip()
        v = row[1]
        if not k or (k == "key" and str(v).strip() == "value"):
            continue
        if k == "fields" and isinstance(v, str):
            try:
                schema[k] = json.loads(v)
            except ValueError as exc:
                raise ValueError("Metadata Schema.fields không phải JSON hợp lệ.") from exc
        else:
            schema[k] = v

    rows: list[dict] = []
    if extraction_grid:
        headers = [str(cell).strip() for cell in extraction_grid[0]]
        for raw_row in extraction_grid[1:]:
            if not any(cell != "" and cell is not None for cell in raw_row):
                continue
            item = {}
            for idx, header in enumerate(headers):
                if not header:
                    continue
                item[header] = raw_row[idx] if idx < len(raw_row) else ""
            rows.append(item)

    return {"schema": schema, "rows": rows}
