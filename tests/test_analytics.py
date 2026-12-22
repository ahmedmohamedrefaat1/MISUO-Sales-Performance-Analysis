"""Unit tests verifying exact KPI reconciliation and analytical integrity."""

import unittest
from pathlib import Path

from src.analytics import compute_analytics
from src.etl import extract_and_clean

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_XLSX = ROOT / "workbooks" / "MISUO_Sales_Analysis.xlsx"
RAW_XLSX = ROOT / "data" / "raw" / "MISUO_Raw_Data.xlsx"


class TestAnalytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        etl = extract_and_clean(ANALYSIS_XLSX, RAW_XLSX)
        cls.summary = compute_analytics(etl)
        cls.kpis = cls.summary["kpis"]

    def test_revenue_conservation_and_exact_totals(self) -> None:
        k = self.kpis
        self.assertAlmostEqual(k["gross_recorded_sales_egp"], 1252638.32, places=2)
        self.assertAlmostEqual(k["realized_delivered_revenue_egp"], 989082.41, places=2)
        self.assertAlmostEqual(k["failed_delivery_value_egp"], 255706.91, places=2)
        self.assertAlmostEqual(k["returned_value_egp"], 7849.00, places=2)
        total_parts = round(
            k["realized_delivered_revenue_egp"]
            + k["failed_delivery_value_egp"]
            + k["returned_value_egp"],
            2,
        )
        self.assertAlmostEqual(total_parts, k["gross_recorded_sales_egp"], places=2)

    def test_order_status_counts_and_rates(self) -> None:
        k = self.kpis
        self.assertEqual(k["total_orders"], 120)
        self.assertEqual(k["delivered_orders"], 96)
        self.assertEqual(k["failed_orders"], 23)
        self.assertEqual(k["returned_orders"], 1)
        self.assertEqual(k["delivered_orders"] + k["failed_orders"] + k["returned_orders"], 120)
        self.assertEqual(k["fulfillment_rate_pct"], 80.0)
        self.assertEqual(k["failure_rate_pct"], 19.2)

    def test_on_time_delivery_denominators(self) -> None:
        k = self.kpis
        self.assertEqual(k["on_time_orders"], 44)
        self.assertEqual(k["workbook_on_time_rate_all_records_pct"], 36.7)
        self.assertEqual(k["delivered_on_time_rate_all_delivered_pct"], 45.8)
        self.assertEqual(k["delivered_with_confirmed_date_count"], 92)
        self.assertEqual(k["delivered_on_time_rate_dated_pct"], 47.8)

    def test_top_dimensions(self) -> None:
        k = self.kpis
        self.assertEqual(k["best_selling_category"], "Beds")
        self.assertEqual(k["best_selling_category_orders"], 83)
        self.assertEqual(k["most_common_metal_color"], "Black")
        self.assertEqual(k["most_common_metal_color_orders"], 45)
        self.assertEqual(k["top_governorate"], "Cairo")
        self.assertEqual(k["top_governorate_orders"], 56)
        self.assertEqual(k["top_platform"], "Homezmart")
        self.assertEqual(k["top_platform_orders"], 78)

    def test_customer_segment_split(self) -> None:
        segs = {s["label"]: s["orders"] for s in self.summary["breakdowns"]["by_segment"]}
        self.assertEqual(segs["Individual"], 88)
        self.assertEqual(segs["Company"], 32)


if __name__ == "__main__":
    unittest.main()
