"""Verification tests for generated SVG charts, JSON summary, and HTML dashboard."""

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT / "assets" / "charts"
DASHBOARD_HTML = ROOT / "dashboard" / "index.html"
SUMMARY_JSON = ROOT / "data" / "processed" / "misuo_sales_summary.json"
PHONE_RE = re.compile(r"\b01[0125]\d{8}\b|\+20\s?\d")

EXPECTED_CHARTS = [
    "monthly_trend.svg",
    "platform_performance.svg",
    "category_revenue_volume.svg",
    "delivery_status_punctuality.svg",
    "architecture_pipeline.svg",
]


class TestOutputs(unittest.TestCase):
    def test_summary_json_valid(self) -> None:
        self.assertTrue(SUMMARY_JSON.exists())
        data = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
        self.assertIn("kpis", data)
        self.assertIn("delivery_performance", data)
        self.assertIn("breakdowns", data)

    def test_svg_charts_exist_and_valid_xml(self) -> None:
        for fname in EXPECTED_CHARTS:
            path = CHARTS_DIR / fname
            self.assertTrue(path.exists(), f"Missing chart: {path}")
            content = path.read_text(encoding="utf-8")
            self.assertGreater(len(content), 500)
            root = ET.fromstring(content)
            self.assertTrue(root.tag.endswith("svg"))

    def test_dashboard_html_valid_and_no_pii(self) -> None:
        self.assertTrue(DASHBOARD_HTML.exists())
        html = DASHBOARD_HTML.read_text(encoding="utf-8")
        self.assertIn("MISUO Sales Performance Dashboard", html)
        self.assertIn("https://github.com/ahmedmohamedrefaat1", html)
        self.assertIn("https://www.linkedin.com/in/ahmedmohamedrefaat1/", html)
        self.assertIsNone(PHONE_RE.search(html), "Phone number detected in dashboard HTML!")
        self.assertNotIn("ahmed5196643@gmail.com", html)


if __name__ == "__main__":
    unittest.main()
