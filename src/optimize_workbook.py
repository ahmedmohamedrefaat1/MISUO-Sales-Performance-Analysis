"""Optimize MISUO_Sales_Analysis.xlsx by stripping 1,048,450+ phantom blank rows.

The original ``xl/worksheets/sheet2.xml`` (``البيانات``) stored empty ``<row>``
elements all the way down to Excel row 1,048,576, inflating the XML to 40.98 MB
and the workbook to 2.91 MB. This optimizer removes only empty rows beyond row
124 while preserving all data, formulas, Pivot Tables, Pivot Caches, Charts,
Slicers, Styles, and OpenXML namespaces verbatim.
"""

from __future__ import annotations

import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Dict

DIMENSION_RE = re.compile(r'<dimension\s+ref="A1:X1048576"\s*/>')
ROW_SPLIT_RE = re.compile(r'(<row\b[^>]*\br="(\d+)"[^>]*/>|<row\b[^>]*\br="(\d+)"[^>]*>(?:(?!</row>).)*</row>)', re.DOTALL)


def optimize_analysis_workbook(
    workbook_path: str | Path,
    max_keep_row: int = 124,
) -> Dict[str, int | float]:
    """Strip phantom empty rows > ``max_keep_row`` from ``xl/worksheets/sheet2.xml``."""
    path = Path(workbook_path)
    before_bytes = path.stat().st_size

    with zipfile.ZipFile(path, "r") as zin:
        orig_xml = zin.read("xl/worksheets/sheet2.xml").decode("utf-8")
        before_xml_bytes = len(orig_xml.encode("utf-8"))

        # Find <sheetData>...</sheetData> bounds
        sd_start = orig_xml.find("<sheetData>")
        sd_end = orig_xml.find("</sheetData>")
        if sd_start == -1 or sd_end == -1:
            raise ValueError("Could not locate <sheetData> section in sheet2.xml")

        prefix = orig_xml[: sd_start + len("<sheetData>")]
        sheet_data_body = orig_xml[sd_start + len("<sheetData>") : sd_end]
        suffix = orig_xml[sd_end:]

        # Update dimension ref cleanly
        prefix = DIMENSION_RE.sub(f'<dimension ref="A1:X{max_keep_row}"/>', prefix)

        kept_rows = []
        removed_rows = 0
        for match in ROW_SPLIT_RE.finditer(sheet_data_body):
            row_xml = match.group(1)
            rnum = int(match.group(2) or match.group(3))
            if rnum <= max_keep_row:
                kept_rows.append(row_xml)
            else:
                # Safety check: never drop a row that contains a cell value (<v>) or formula (<f>)
                if "<v>" in row_xml or "<f" in row_xml or "<is>" in row_xml:
                    kept_rows.append(row_xml)
                else:
                    removed_rows += 1

        new_xml = prefix + "".join(kept_rows) + suffix
        new_xml_bytes = new_xml.encode("utf-8")

        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            tmp_path = Path(tmp.name)

        try:
            with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
                for info in zin.infolist():
                    if info.filename == "xl/worksheets/sheet2.xml":
                        zout.writestr(info.filename, new_xml_bytes, compress_type=zipfile.ZIP_DEFLATED)
                    else:
                        zout.writestr(info, zin.read(info.filename))
            shutil.move(str(tmp_path), str(path))
        finally:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

    after_bytes = path.stat().st_size
    reduction_pct = round((1 - after_bytes / before_bytes) * 100, 1) if before_bytes else 0.0
    return {
        "before_file_bytes": before_bytes,
        "after_file_bytes": after_bytes,
        "file_reduction_pct": reduction_pct,
        "before_sheet2_xml_bytes": before_xml_bytes,
        "after_sheet2_xml_bytes": len(new_xml_bytes),
        "removed_empty_rows": removed_rows,
    }


if __name__ == "__main__":
    result = optimize_analysis_workbook("workbooks/MISUO_Sales_Analysis.xlsx")
    print("Workbook optimization complete:", result)
