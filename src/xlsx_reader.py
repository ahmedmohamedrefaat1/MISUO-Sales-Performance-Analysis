"""Zero-dependency streaming XLSX reader built on Python's standard library.

Uses ``zipfile`` and ``xml.etree.ElementTree.iterparse`` so large worksheets
(including bloated sheets with 1M+ empty rows) are parsed with constant memory.
"""

from __future__ import annotations

import re
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"main": MAIN_NS, "r": REL_NS}
CELL_REF_RE = re.compile(r"^([A-Z]+)(\d+)$")


def excel_serial_to_iso(value: Any) -> Optional[str]:
    """Convert an Excel serial date number (1900 date system) to ``YYYY-MM-DD``."""
    if value is None:
        return None
    try:
        serial = float(value)
    except (TypeError, ValueError):
        return None
    if 30000 < serial < 60000:
        dt = datetime(1899, 12, 30) + timedelta(days=int(round(serial)))
        return dt.strftime("%Y-%m-%d")
    return None


def list_sheets(xlsx_path: str | Path) -> List[Tuple[str, str]]:
    """Return ``[(sheet_name, internal_xml_path), ...]`` for an XLSX workbook."""
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
        rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rel_map = {r.attrib["Id"]: r.attrib["Target"] for r in rels_root}

        sheets: List[Tuple[str, str]] = []
        for sheet_el in wb_root.findall(".//main:sheet", NS):
            name = sheet_el.attrib["name"]
            rid = sheet_el.attrib[f"{{{REL_NS}}}id"]
            target = rel_map[rid]
            if not target.startswith("xl/"):
                target = "xl/" + target.lstrip("/")
            sheets.append((name, target))
        return sheets


def _load_shared_strings(zf: zipfile.ZipFile) -> List[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    strings: List[str] = []
    for si in root.findall("main:si", NS):
        strings.append("".join(t.text or "" for t in si.findall(".//main:t", NS)))
    return strings


def read_sheet_rows(
    xlsx_path: str | Path,
    sheet_name: str,
    max_row: Optional[int] = None,
) -> Dict[int, Dict[str, Any]]:
    """Stream non-empty rows from ``sheet_name`` as ``{row_num: {col_letter: value}}``."""
    sheet_map = dict(list_sheets(xlsx_path))
    if sheet_name not in sheet_map:
        raise KeyError(
            f"Sheet {sheet_name!r} not found in {xlsx_path}. Available: {list(sheet_map)}"
        )
    target_xml = sheet_map[sheet_name]

    rows: Dict[int, Dict[str, Any]] = {}
    row_tag = f"{{{MAIN_NS}}}row"

    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings = _load_shared_strings(zf)
        with zf.open(target_xml) as stream:
            for _event, elem in ET.iterparse(stream, events=("end",)):
                if elem.tag == row_tag:
                    rnum = int(elem.attrib["r"])
                    if max_row is not None and rnum > max_row:
                        elem.clear()
                        continue
                    row_dict: Dict[str, Any] = {}
                    for cell in elem.findall("main:c", NS):
                        ref = cell.attrib.get("r", "")
                        match = CELL_REF_RE.match(ref)
                        if not match:
                            continue
                        col_let = match.group(1)
                        cell_type = cell.attrib.get("t", "")
                        v_el = cell.find("main:v", NS)
                        is_el = cell.find("main:is", NS)

                        val: Any = None
                        if cell_type == "s" and v_el is not None and v_el.text is not None:
                            val = shared_strings[int(v_el.text)]
                        elif cell_type == "inlineStr" and is_el is not None:
                            val = "".join(t.text or "" for t in is_el.findall(".//main:t", NS))
                        elif v_el is not None:
                            val = v_el.text

                        if val is not None:
                            row_dict[col_let] = val

                    if row_dict:
                        rows[rnum] = row_dict
                    elem.clear()
    return rows


def get_workbook_stats(xlsx_path: str | Path) -> Dict[str, Any]:
    """Inspect structural metadata of an XLSX workbook for auditing and testing."""
    path = Path(xlsx_path)
    with zipfile.ZipFile(path, "r") as zf:
        names = zf.namelist()
        sheet_sizes = {
            info.filename: info.file_size
            for info in zf.infolist()
            if info.filename.startswith("xl/worksheets/sheet") and info.filename.endswith(".xml")
        }
        sheets = list_sheets(path)
        return {
            "file_size_bytes": path.stat().st_size,
            "sheet_names": [s[0] for s in sheets],
            "sheet_xml_sizes": sheet_sizes,
            "pivot_table_count": sum(1 for n in names if "pivotTables/pivotTable" in n and n.endswith(".xml")),
            "chart_count": sum(1 for n in names if "charts/chart" in n and n.endswith(".xml")),
            "slicer_count": sum(1 for n in names if "slicers/slicer" in n and n.endswith(".xml")),
        }
