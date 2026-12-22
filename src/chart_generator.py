"""Generate publication-grade static SVG charts from verified MISUO analytics."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any, Dict, List

BG = "#0F172A"
CARD = "#1E293B"
BORDER = "#334155"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
TEAL = "#14B8A6"
EMERALD = "#10B981"
BLUE = "#38BDF8"
AMBER = "#F59E0B"
CORAL = "#F43F5E"
PURPLE = "#A78BFA"
FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"


def _fmt_egp(val: float) -> str:
    if val >= 1_000_000:
        return f"EGP {val / 1_000_000:.2f}M"
    if val >= 1_000:
        return f"EGP {val / 1_000:.1f}K"
    return f"EGP {val:,.0f}"


def _svg_wrapper(width: int, height: int, title: str, subtitle: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(title)}">
  <defs>
    <style>
      .title {{ font: 700 20px {FONT}; fill: {TEXT}; }}
      .subtitle {{ font: 400 13px {FONT}; fill: {MUTED}; }}
      .label {{ font: 600 12px {FONT}; fill: {TEXT}; }}
      .muted {{ font: 400 11px {FONT}; fill: {MUTED}; }}
      .val {{ font: 700 12px {FONT}; fill: {TEXT}; }}
      .kpi-big {{ font: 700 24px {FONT}; fill: {TEXT}; }}
      .kpi-lbl {{ font: 600 11px {FONT}; fill: {MUTED}; letter-spacing: 0.6px; }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" rx="14" fill="{BG}"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="13" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="28" y="38" class="title">{escape(title)}</text>
  <text x="28" y="58" class="subtitle">{escape(subtitle)}</text>
  {body}
</svg>
"""


def generate_monthly_trend_svg(summary: Dict[str, Any], out_path: Path) -> None:
    months = [m for m in summary["breakdowns"]["by_month"] if m["label"] != "Unknown"]
    w, h = 880, 400
    pad_l, pad_r, pad_t, pad_b = 76, 40, 95, 70
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    max_val = max(m["gross_sales_egp"] for m in months) * 1.15
    bar_group_w = plot_w / len(months)
    bar_w = min(38, bar_group_w * 0.34)

    parts: List[str] = []
    # Legend
    parts.append(f'<rect x="{w - 290}" y="24" width="12" height="12" rx="3" fill="{BLUE}"/>')
    parts.append(f'<text x="{w - 272}" y="34" class="muted">Gross Recorded Sales</text>')
    parts.append(f'<rect x="{w - 145}" y="24" width="12" height="12" rx="3" fill="{EMERALD}"/>')
    parts.append(f'<text x="{w - 127}" y="34" class="muted">Realized Revenue</text>')

    # Horizontal gridlines
    for i in range(5):
        y = pad_t + plot_h - (i / 4) * plot_h
        val = (i / 4) * max_val
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{BORDER}" stroke-dasharray="4,4"/>')
        parts.append(f'<text x="{pad_l - 10}" y="{y + 4:.1f}" text-anchor="end" class="muted">{val / 1000:.0f}K</text>')

    for idx, m in enumerate(months):
        cx = pad_l + idx * bar_group_w + bar_group_w / 2
        gh = (m["gross_sales_egp"] / max_val) * plot_h
        rh = (m["realized_revenue_egp"] / max_val) * plot_h
        gy = pad_t + plot_h - gh
        ry = pad_t + plot_h - rh

        parts.append(f'<rect x="{cx - bar_w - 3:.1f}" y="{gy:.1f}" width="{bar_w:.1f}" height="{gh:.1f}" rx="4" fill="{BLUE}" opacity="0.85"/>')
        parts.append(f'<rect x="{cx + 3:.1f}" y="{ry:.1f}" width="{bar_w:.1f}" height="{rh:.1f}" rx="4" fill="{EMERALD}"/>')

        parts.append(f'<text x="{cx - bar_w / 2 - 3:.1f}" y="{gy - 6:.1f}" text-anchor="middle" class="muted">{m["gross_sales_egp"] / 1000:.0f}K</text>')
        parts.append(f'<text x="{cx + bar_w / 2 + 3:.1f}" y="{ry - 6:.1f}" text-anchor="middle" class="val" fill="{EMERALD}">{m["realized_revenue_egp"] / 1000:.0f}K</text>')

        parts.append(f'<text x="{cx:.1f}" y="{h - 42}" text-anchor="middle" class="label">{m["label"]}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{h - 24}" text-anchor="middle" class="muted">{m["orders"]} orders ({m["failed_orders"]} failed)</text>')

    svg = _svg_wrapper(
        w,
        h,
        "Monthly Sales & Realized Revenue Trend (Jul–Dec 2024)",
        "September 2024 accounts for 50.8% of order volume (61 orders, EGP 650K gross / EGP 515K realized). 1 failed order lacks an order date.",
        "\n  ".join(parts),
    )
    out_path.write_text(svg, encoding="utf-8")


def generate_platform_performance_svg(summary: Dict[str, Any], out_path: Path) -> None:
    plats = summary["breakdowns"]["by_platform"]
    w, h = 880, 420
    pad_l, pad_r, pad_t = 140, 175, 92
    row_h = 36
    bar_area_w = w - pad_l - pad_r
    max_gross = max(p["gross_sales_egp"] for p in plats)

    parts: List[str] = []
    parts.append(f'<rect x="{w - 300}" y="24" width="12" height="12" rx="3" fill="{EMERALD}"/>')
    parts.append(f'<text x="{w - 282}" y="34" class="muted">Realized Revenue</text>')
    parts.append(f'<rect x="{w - 165}" y="24" width="12" height="12" rx="3" fill="{CORAL}" opacity="0.85"/>')
    parts.append(f'<text x="{w - 147}" y="34" class="muted">Failed / Returned</text>')

    for idx, p in enumerate(plats):
        y = pad_t + idx * row_h
        gross_w = (p["gross_sales_egp"] / max_gross) * bar_area_w
        real_w = (p["realized_revenue_egp"] / max_gross) * bar_area_w
        leak_w = max(0.0, gross_w - real_w)

        parts.append(f'<text x="{pad_l - 12}" y="{y + 16}" text-anchor="end" class="label">{escape(p["label"])}</text>')
        parts.append(f'<rect x="{pad_l}" y="{y + 2}" width="{bar_area_w}" height="20" rx="5" fill="{CARD}"/>')
        if real_w > 0:
            parts.append(f'<rect x="{pad_l}" y="{y + 2}" width="{real_w:.1f}" height="20" rx="5" fill="{EMERALD}"/>')
        if leak_w > 0.5:
            parts.append(f'<rect x="{pad_l + real_w:.1f}" y="{y + 2}" width="{leak_w:.1f}" height="20" rx="3" fill="{CORAL}" opacity="0.88"/>')

        fail_badge_color = CORAL if p["failure_rate_pct"] >= 20 else (AMBER if p["failure_rate_pct"] > 0 else EMERALD)
        parts.append(
            f'<text x="{pad_l + gross_w + 10:.1f}" y="{y + 16}" class="val">'
            f'{_fmt_egp(p["gross_sales_egp"])} · {p["orders"]} ord '
            f'<tspan fill="{fail_badge_color}">({p["failure_rate_pct"]:.1f}% fail)</tspan></text>'
        )

    svg = _svg_wrapper(
        w,
        h,
        "Sales Platform Economics: Realized Revenue vs. Delivery Leakage",
        "Homezmart drives 65.0% of orders (78) and 69.3% of gross sales, but carries a 21.8% failure rate and 36.7% delivered on-time rate.",
        "\n  ".join(parts),
    )
    out_path.write_text(svg, encoding="utf-8")


def generate_category_chart_svg(summary: Dict[str, Any], out_path: Path) -> None:
    cats = summary["breakdowns"]["by_category"]
    w, h = 880, 360
    pad_l, pad_r, pad_t = 140, 210, 92
    row_h = 40
    bar_area_w = w - pad_l - pad_r
    max_gross = max(c["gross_sales_egp"] for c in cats)

    parts: List[str] = []
    for idx, c in enumerate(cats):
        y = pad_t + idx * row_h
        gw = (c["gross_sales_egp"] / max_gross) * bar_area_w
        rw = (c["realized_revenue_egp"] / max_gross) * bar_area_w
        lw = max(0.0, gw - rw)

        parts.append(f'<text x="{pad_l - 12}" y="{y + 18}" text-anchor="end" class="label">{escape(c["label"])}</text>')
        parts.append(f'<rect x="{pad_l}" y="{y + 3}" width="{bar_area_w}" height="22" rx="5" fill="{CARD}"/>')
        if rw > 0:
            parts.append(f'<rect x="{pad_l}" y="{y + 3}" width="{rw:.1f}" height="22" rx="5" fill="{TEAL}"/>')
        if lw > 0.5:
            parts.append(f'<rect x="{pad_l + rw:.1f}" y="{y + 3}" width="{lw:.1f}" height="22" rx="3" fill="{CORAL}" opacity="0.85"/>')

        parts.append(
            f'<text x="{pad_l + gw + 10:.1f}" y="{y + 18}" class="val">'
            f'{_fmt_egp(c["realized_revenue_egp"])} realized · {c["orders"]} ord (avg EGP {c["avg_selling_price_egp"]:,.0f})</text>'
        )

    svg = _svg_wrapper(
        w,
        h,
        "Product Category Performance: Realized Revenue vs. Order Volume",
        "Beds dominate volume (69.2%). Sofas and Tables both have 17 orders, yet Sofas generate 2.19x more realized revenue than Tables.",
        "\n  ".join(parts),
    )
    out_path.write_text(svg, encoding="utf-8")


def generate_delivery_punctuality_svg(summary: Dict[str, Any], out_path: Path) -> None:
    k = summary["kpis"]
    dp = summary["delivery_performance"]
    w, h = 880, 360
    parts: List[str] = []

    # Left Card: Order Status Stacked Bar
    parts.append(f'<rect x="28" y="84" width="400" height="248" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    parts.append(f'<text x="48" y="114" class="label">ORDER FULFILLMENT &amp; REVENUE LEAKAGE (N = 120)</text>')

    bar_x, bar_y, bar_w, bar_h = 48, 134, 360, 28
    w_del = bar_w * (k["delivered_orders"] / k["total_orders"])
    w_fail = bar_w * (k["failed_orders"] / k["total_orders"])
    w_ret = max(4.0, bar_w - w_del - w_fail)

    parts.append(f'<rect x="{bar_x}" y="{bar_y}" width="{w_del:.1f}" height="{bar_h}" rx="4" fill="{EMERALD}"/>')
    parts.append(f'<rect x="{bar_x + w_del:.1f}" y="{bar_y}" width="{w_fail:.1f}" height="{bar_h}" fill="{CORAL}"/>')
    parts.append(f'<rect x="{bar_x + w_del + w_fail:.1f}" y="{bar_y}" width="{w_ret:.1f}" height="{bar_h}" rx="3" fill="{AMBER}"/>')

    status_rows = [
        ("Delivered (Realized)", f"{k['delivered_orders']} orders ({k['fulfillment_rate_pct']}%)", _fmt_egp(k["realized_delivered_revenue_egp"]), EMERALD),
        ("Failed Delivery (Lost)", f"{k['failed_orders']} orders ({k['failure_rate_pct']}%)", _fmt_egp(k["failed_delivery_value_egp"]), CORAL),
        ("Returned", f"{k['returned_orders']} order ({k['return_rate_pct']}%)", _fmt_egp(k["returned_value_egp"]), AMBER),
    ]
    for i, (name, cnt, rev, col) in enumerate(status_rows):
        ry = 192 + i * 42
        parts.append(f'<circle cx="56" cy="{ry - 4}" r="6" fill="{col}"/>')
        parts.append(f'<text x="72" y="{ry}" class="label">{name}</text>')
        parts.append(f'<text x="72" y="{ry + 16}" class="muted">{cnt}</text>')
        parts.append(f'<text x="408" y="{ry + 4}" text-anchor="end" class="val" fill="{col}">{rev}</text>')

    # Right Card: On-Time Punctuality Methodology Comparison
    parts.append(f'<rect x="452" y="84" width="400" height="248" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    parts.append(f'<text x="472" y="114" class="label">ON-TIME DELIVERY METRIC AUDIT</text>')

    metrics = [
        ("Original Excel KPI (All 120 rows)", k["workbook_on_time_rate_all_records_pct"], "44 / 120 (includes failed)", MUTED),
        ("Delivered Orders Denominator", k["delivered_on_time_rate_all_delivered_pct"], "44 / 96 delivered", BLUE),
        ("True Delivered w/ Dates (Recommended)", k["delivered_on_time_rate_dated_pct"], f"44 / {k['delivered_with_confirmed_date_count']} fully-dated deliveries", TEAL),
    ]
    for i, (lbl, pct, sub, col) in enumerate(metrics):
        my = 144 + i * 54
        parts.append(f'<text x="472" y="{my}" class="label">{lbl}</text>')
        parts.append(f'<text x="832" y="{my}" text-anchor="end" class="val" fill="{col}">{pct:.1f}%</text>')
        parts.append(f'<rect x="472" y="{my + 8}" width="360" height="12" rx="6" fill="{BG}"/>')
        parts.append(f'<rect x="472" y="{my + 8}" width="{360 * pct / 100:.1f}" height="12" rx="6" fill="{col}"/>')
        parts.append(f'<text x="472" y="{my + 33}" class="muted">{sub}</text>')

    parts.append(
        f'<text x="472" y="318" class="muted">True avg delivery: {dp["actual_days_mean"]}d actual vs. {dp["expected_days_mean"]}d expected '
        f'· Late orders ({dp["late_delivered_count"]}): avg +{dp["late_delay_mean_days"]}d delay</text>'
    )

    svg = _svg_wrapper(
        w,
        h,
        "Delivery Performance & On-Time Punctuality Audit",
        "Separates realized revenue from EGP 255.7K failed-delivery leakage and corrects the on-time denominator to confirmed deliveries.",
        "\n  ".join(parts),
    )
    out_path.write_text(svg, encoding="utf-8")


def generate_architecture_svg(out_path: Path) -> None:
    w, h = 920, 270
    boxes = [
        ("1. Raw Source", "MISUO_Raw_Data.xlsx\n126 rows · 21 cols\nUnstructured Arabic", "#334155"),
        ("2. Excel Analysis", "MISUO_Sales_Analysis.xlsx\n120 rows · 24 cols\n10 Pivots · 13 Charts\nOptimized (-91% size)", "#0EA5E9"),
        ("3. Python ETL", "src/etl.py\nTrim & normalize labels\nBilingual EN/AR map\nSHA-256 PII masking", "#14B8A6"),
        ("4. Analytics & QA", "src/analytics.py + tests/\nKPI reconciliation\nRevenue vs. leakage\nAutomated unittest", "#10B981"),
        ("5. Visual Delivery", "dashboard/index.html\nassets/charts/*.svg\nInteractive filters\nWCAG AA contrast", "#A78BFA"),
    ]
    parts: List[str] = []
    bw, bh = 156, 138
    gap = 22
    start_x = 26
    y = 92

    for i, (title, lines, accent) in enumerate(boxes):
        x = start_x + i * (bw + gap)
        parts.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{CARD}" stroke="{accent}" stroke-width="2"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{bw}" height="30" rx="9" fill="{accent}" opacity="0.22"/>')
        parts.append(f'<text x="{x + bw / 2:.1f}" y="{y + 20}" text-anchor="middle" class="label" fill="{TEXT}">{escape(title)}</text>')
        for li, line in enumerate(lines.split("\n")):
            parts.append(f'<text x="{x + 12}" y="{y + 52 + li * 20}" class="muted">{escape(line)}</text>')
        if i < len(boxes) - 1:
            ax1 = x + bw + 3
            ax2 = x + bw + gap - 5
            ay = y + bh / 2
            parts.append(f'<line x1="{ax1}" y1="{ay:.1f}" x2="{ax2}" y2="{ay:.1f}" stroke="{MUTED}" stroke-width="2"/>')
            parts.append(f'<polygon points="{ax2},{ay - 5:.1f} {ax2 + 6},{ay:.1f} {ax2},{ay + 5:.1f}" fill="{MUTED}"/>')

    svg = _svg_wrapper(
        w,
        h,
        "MISUO Sales Analytics — End-to-End Architecture",
        "Hybrid Excel BI + zero-dependency Python ETL, automated KPI verification, PII anonymization, and interactive web dashboard.",
        "\n  ".join(parts),
    )
    out_path.write_text(svg, encoding="utf-8")


def generate_all_charts(summary: Dict[str, Any], charts_dir: str | Path) -> List[Path]:
    out = Path(charts_dir)
    out.mkdir(parents=True, exist_ok=True)
    files = [
        (out / "monthly_trend.svg", lambda p: generate_monthly_trend_svg(summary, p)),
        (out / "platform_performance.svg", lambda p: generate_platform_performance_svg(summary, p)),
        (out / "category_revenue_volume.svg", lambda p: generate_category_chart_svg(summary, p)),
        (out / "delivery_status_punctuality.svg", lambda p: generate_delivery_punctuality_svg(summary, p)),
        (out / "architecture_pipeline.svg", lambda p: generate_architecture_svg(p)),
    ]
    paths: List[Path] = []
    for path, fn in files:
        fn(path)
        paths.append(path)
    return paths
