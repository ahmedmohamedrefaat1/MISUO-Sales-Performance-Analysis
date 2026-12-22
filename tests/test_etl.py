"""Unit tests for ETL extraction, normalization, and PII anonymization."""

import csv
import re
import unittest
from pathlib import Path

from src.etl import CLEAN_COLUMNS, extract_and_clean

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_XLSX = ROOT / "workbooks" / "MISUO_Sales_Analysis.xlsx"
RAW_XLSX = ROOT / "data" / "raw" / "MISUO_Raw_Data.xlsx"
CLEAN_CSV = ROOT / "data" / "processed" / "misuo_sales_clean.csv"
PHONE_RE = re.compile(r"\b01[0125]\d{8}\b|\+20\s?\d")


class TestETL(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = extract_and_clean(ANALYSIS_XLSX, RAW_XLSX)
        cls.records = cls.result["records"]

    def test_record_counts(self) -> None:
        self.assertEqual(self.result["raw_record_count"], 126)
        self.assertEqual(self.result["analyzed_record_count"], 120)
        self.assertEqual(len(self.records), 120)

    def test_no_leading_or_trailing_whitespace(self) -> None:
        text_fields = [
            "customer_segment",
            "governorate",
            "sales_platform",
            "product_category",
            "product_subcategory",
            "metal_color",
            "payment_method",
            "order_status",
        ]
        for rec in self.records:
            for field in text_fields:
                val = rec[field]
                self.assertEqual(val, val.strip(), f"Untrimmed whitespace in {field}: {val!r}")

    def test_canonical_payment_methods(self) -> None:
        allowed = {"Prepaid", "Cash on Delivery", "Company Account", "Unspecified"}
        observed = {r["payment_method"] for r in self.records}
        self.assertTrue(observed.issubset(allowed), f"Unexpected payment methods: {observed - allowed}")

    def test_pii_anonymized_in_records_and_csv(self) -> None:
        for rec in self.records:
            self.assertRegex(rec["customer_id"], r"^CUST-[0-9A-F]{8}$")
            self.assertNotIn("customer_name", rec)
            self.assertNotIn("address", rec)
            self.assertNotIn("phone", rec)

        if CLEAN_CSV.exists():
            content = CLEAN_CSV.read_text(encoding="utf-8")
            self.assertIsNone(PHONE_RE.search(content), "Phone number pattern detected in clean CSV!")
            with CLEAN_CSV.open("r", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                self.assertEqual(reader.fieldnames, CLEAN_COLUMNS)
                rows = list(reader)
                self.assertEqual(len(rows), 120)


if __name__ == "__main__":
    unittest.main()
