"""Structural integrity and optimization verification tests for the Excel workbook."""

import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from src.xlsx_reader import get_workbook_stats

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_XLSX = ROOT / "workbooks" / "MISUO_Sales_Analysis.xlsx"
MAIN_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class TestWorkbookIntegrity(unittest.TestCase):
    def test_valid_zip_and_bi_objects_preserved(self) -> None:
        self.assertTrue(zipfile.is_zipfile(ANALYSIS_XLSX))
        stats = get_workbook_stats(ANALYSIS_XLSX)
        self.assertEqual(len(stats["sheet_names"]), 4)
        self.assertEqual(stats["pivot_table_count"], 10)
        self.assertEqual(stats["chart_count"], 13)
        self.assertEqual(stats["slicer_count"], 1)

    def test_bloat_removed_and_size_optimized(self) -> None:
        size_bytes = ANALYSIS_XLSX.stat().st_size
        self.assertLess(size_bytes, 350_000, f"Workbook still bloated: {size_bytes} bytes")

        with zipfile.ZipFile(ANALYSIS_XLSX, "r") as zf:
            xml_bytes = zf.read("xl/worksheets/sheet2.xml")
            self.assertLess(len(xml_bytes), 250_000, "sheet2.xml still contains phantom rows")
            root = ET.fromstring(xml_bytes)
            dim = root.find("m:dimension", MAIN_NS)
            self.assertIsNotNone(dim)
            self.assertEqual(dim.attrib["ref"], "A1:X124")
            rows = root.findall(".//m:sheetData/m:row", MAIN_NS)
            self.assertEqual(len(rows), 124)


if __name__ == "__main__":
    unittest.main()
