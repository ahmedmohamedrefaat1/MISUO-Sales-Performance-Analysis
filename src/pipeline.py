"""End-to-end CLI pipeline for MISUO Sales Performance Analysis.

Run from the repository root:
    python -m src.pipeline
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

from src.analytics import compute_analytics, write_summary_json
from src.chart_generator import generate_all_charts
from src.dashboard_builder import build_interactive_dashboard
from src.etl import extract_and_clean, write_clean_csv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("misuo.pipeline")


def run_pipeline(base_dir: str | Path = ".") -> dict:
    t0 = time.perf_counter()
    root = Path(base_dir)
    analysis_xlsx = root / "workbooks" / "MISUO_Sales_Analysis.xlsx"
    raw_xlsx = root / "data" / "raw" / "MISUO_Raw_Data.xlsx"

    logger.info("Starting MISUO Sales Performance Analytics Pipeline")
    etl_result = extract_and_clean(analysis_xlsx, raw_xlsx)
    logger.info(
        "ETL complete: %d analyzed records (raw=%s), %d whitespace fields normalized",
        etl_result["analyzed_record_count"],
        etl_result["raw_record_count"],
        etl_result["quality_audit"]["whitespace_trimmed_fields"],
    )

    csv_path = write_clean_csv(etl_result["records"], root / "data" / "processed" / "misuo_sales_clean.csv")
    logger.info("Exported anonymized clean dataset -> %s", csv_path)

    summary = compute_analytics(etl_result)
    json_path = write_summary_json(summary, root / "data" / "processed" / "misuo_sales_summary.json")
    logger.info("Exported analytics summary JSON -> %s", json_path)

    charts = generate_all_charts(summary, root / "assets" / "charts")
    logger.info("Generated %d static SVG charts -> %s", len(charts), root / "assets" / "charts")

    dash_path = build_interactive_dashboard(
        etl_result["records"], summary, root / "dashboard" / "index.html"
    )
    logger.info("Built interactive HTML dashboard -> %s", dash_path)

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    k = summary["kpis"]
    logger.info(
        "Pipeline finished in %.1f ms | Gross: EGP %s | Realized: EGP %s (%.1f%%) | Delivered On-Time (dated): %.1f%%",
        elapsed_ms,
        f"{k['gross_recorded_sales_egp']:,.2f}",
        f"{k['realized_delivered_revenue_egp']:,.2f}",
        k["realized_revenue_share_pct"],
        k["delivered_on_time_rate_dated_pct"],
    )
    return {"elapsed_ms": elapsed_ms, "summary": summary}


if __name__ == "__main__":
    run_pipeline()
