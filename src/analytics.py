"""KPI computation and multi-dimensional analytics engine for MISUO sales data."""

from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List


def _aggregate_dimension(records: List[Dict[str, Any]], field: str) -> List[Dict[str, Any]]:
    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for rec in records:
        groups[str(rec.get(field) or "Unspecified")].append(rec)

    total_records = len(records) or 1
    total_gross = sum(r["selling_price_egp"] for r in records) or 1.0

    rows: List[Dict[str, Any]] = []
    for key, grp in groups.items():
        gross = round(sum(r["selling_price_egp"] for r in grp), 2)
        delivered = [r for r in grp if r["order_status"] == "Delivered"]
        failed = [r for r in grp if r["order_status"] == "Failed Delivery"]
        returned = [r for r in grp if r["order_status"] == "Returned"]
        realized = round(sum(r["selling_price_egp"] for r in delivered), 2)
        deliv_dated = [r for r in delivered if r["delivered_on_time_flag"] is not None]
        on_time_cnt = sum(r["workbook_on_time_flag"] for r in grp)

        rows.append(
            {
                "label": key,
                "orders": len(grp),
                "order_share_pct": round(len(grp) / total_records * 100, 1),
                "gross_sales_egp": gross,
                "gross_share_pct": round(gross / total_gross * 100, 1),
                "realized_revenue_egp": realized,
                "avg_selling_price_egp": round(gross / len(grp), 2),
                "delivered_orders": len(delivered),
                "failed_orders": len(failed),
                "returned_orders": len(returned),
                "failure_rate_pct": round(len(failed) / len(grp) * 100, 1),
                "on_time_orders": on_time_cnt,
                "delivered_on_time_rate_pct": (
                    round(on_time_cnt / len(deliv_dated) * 100, 1) if deliv_dated else None
                ),
            }
        )

    rows.sort(key=lambda x: (-x["orders"], -x["gross_sales_egp"], x["label"]))
    return rows


def compute_analytics(etl_result: Dict[str, Any]) -> Dict[str, Any]:
    """Compute executive KPIs, delivery metrics, and dimensional breakdowns."""
    records: List[Dict[str, Any]] = etl_result["records"]
    n = len(records)
    gross_sales = round(sum(r["selling_price_egp"] for r in records), 2)

    delivered = [r for r in records if r["order_status"] == "Delivered"]
    failed = [r for r in records if r["order_status"] == "Failed Delivery"]
    returned = [r for r in records if r["order_status"] == "Returned"]

    realized_revenue = round(sum(r["selling_price_egp"] for r in delivered), 2)
    failed_sales = round(sum(r["selling_price_egp"] for r in failed), 2)
    returned_sales = round(sum(r["selling_price_egp"] for r in returned), 2)

    prices = [r["selling_price_egp"] for r in records]
    avg_price = round(gross_sales / n, 2) if n else 0.0
    median_price = round(statistics.median(prices), 2) if prices else 0.0

    wb_on_time_cnt = sum(r["workbook_on_time_flag"] for r in records)
    deliv_dated = [r for r in delivered if r["delivered_on_time_flag"] is not None]
    deliv_on_time_cnt = sum(r["delivered_on_time_flag"] for r in deliv_dated)

    exp_vals = [r["expected_delivery_days"] for r in deliv_dated if r["expected_delivery_days"] is not None]
    act_vals = [r["actual_delivery_days"] for r in deliv_dated if r["actual_delivery_days"] is not None]
    delays = [r["delivery_delay_days"] for r in deliv_dated if r["delivery_delay_days"] is not None]
    late_delays = [d for d in delays if d > 0]

    by_category = _aggregate_dimension(records, "product_category")
    by_subcategory = _aggregate_dimension(records, "product_subcategory")
    by_governorate = _aggregate_dimension(records, "governorate")
    by_platform = _aggregate_dimension(records, "sales_platform")
    by_segment = _aggregate_dimension(records, "customer_segment")
    by_payment = _aggregate_dimension(records, "payment_method")
    by_status = _aggregate_dimension(records, "order_status")
    by_metal_color = _aggregate_dimension(records, "metal_color")

    # Monthly trend sorted chronologically (Unknown last)
    by_month = _aggregate_dimension(records, "order_month")
    by_month.sort(key=lambda x: ("9999-99" if x["label"] == "Unknown" else x["label"]))

    populated_colors = [c for c in by_metal_color if c["label"] != "Unspecified"]
    top_color = populated_colors[0] if populated_colors else {"label": "N/A", "orders": 0}
    top_category = by_category[0] if by_category else {"label": "N/A", "orders": 0}
    top_governorate = by_governorate[0] if by_governorate else {"label": "N/A", "orders": 0}
    top_platform = by_platform[0] if by_platform else {"label": "N/A", "orders": 0}

    return {
        "metadata": {
            "project": "MISUO Sales Performance Analysis",
            "currency": "EGP",
            "date_range": {
                "min_order_date": min(r["order_date"] for r in records if r["order_date"]),
                "max_order_date": max(r["order_date"] for r in records if r["order_date"]),
            },
            "raw_record_count": etl_result.get("raw_record_count"),
            "analyzed_record_count": n,
        },
        "kpis": {
            "gross_recorded_sales_egp": gross_sales,
            "realized_delivered_revenue_egp": realized_revenue,
            "realized_revenue_share_pct": round(realized_revenue / gross_sales * 100, 1) if gross_sales else 0.0,
            "failed_delivery_value_egp": failed_sales,
            "failed_value_share_pct": round(failed_sales / gross_sales * 100, 1) if gross_sales else 0.0,
            "returned_value_egp": returned_sales,
            "total_orders": n,
            "delivered_orders": len(delivered),
            "failed_orders": len(failed),
            "returned_orders": len(returned),
            "fulfillment_rate_pct": round(len(delivered) / n * 100, 1) if n else 0.0,
            "failure_rate_pct": round(len(failed) / n * 100, 1) if n else 0.0,
            "return_rate_pct": round(len(returned) / n * 100, 1) if n else 0.0,
            "avg_selling_price_egp": avg_price,
            "median_selling_price_egp": median_price,
            "min_selling_price_egp": min(prices) if prices else 0.0,
            "max_selling_price_egp": max(prices) if prices else 0.0,
            "on_time_orders": wb_on_time_cnt,
            "workbook_on_time_rate_all_records_pct": round(wb_on_time_cnt / n * 100, 1) if n else 0.0,
            "delivered_on_time_rate_all_delivered_pct": round(deliv_on_time_cnt / len(delivered) * 100, 1) if delivered else 0.0,
            "delivered_on_time_rate_dated_pct": round(deliv_on_time_cnt / len(deliv_dated) * 100, 1) if deliv_dated else 0.0,
            "delivered_with_confirmed_date_count": len(deliv_dated),
            "best_selling_category": top_category["label"],
            "best_selling_category_orders": top_category["orders"],
            "most_common_metal_color": top_color["label"],
            "most_common_metal_color_orders": top_color["orders"],
            "top_governorate": top_governorate["label"],
            "top_governorate_orders": top_governorate["orders"],
            "top_platform": top_platform["label"],
            "top_platform_orders": top_platform["orders"],
        },
        "delivery_performance": {
            "delivered_with_dates": len(deliv_dated),
            "expected_days_mean": round(statistics.mean(exp_vals), 2) if exp_vals else None,
            "expected_days_median": round(statistics.median(exp_vals), 1) if exp_vals else None,
            "actual_days_mean": round(statistics.mean(act_vals), 2) if act_vals else None,
            "actual_days_median": round(statistics.median(act_vals), 1) if act_vals else None,
            "late_delivered_count": len(late_delays),
            "late_delivered_pct": round(len(late_delays) / len(deliv_dated) * 100, 1) if deliv_dated else 0.0,
            "late_delay_mean_days": round(statistics.mean(late_delays), 2) if late_delays else 0.0,
            "late_delay_median_days": round(statistics.median(late_delays), 1) if late_delays else 0.0,
            "max_delay_days": max(late_delays) if late_delays else 0,
        },
        "quality_audit": etl_result.get("quality_audit", {}),
        "breakdowns": {
            "by_month": by_month,
            "by_status": by_status,
            "by_category": by_category,
            "by_subcategory": by_subcategory,
            "by_platform": by_platform,
            "by_governorate": by_governorate,
            "by_segment": by_segment,
            "by_payment": by_payment,
            "by_metal_color": by_metal_color,
        },
    }


def write_summary_json(summary: Dict[str, Any], output_path: str | Path) -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return out
