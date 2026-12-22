"""Build a standalone, zero-dependency, interactive Executive Sales Dashboard (HTML)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


def build_interactive_dashboard(
    records: List[Dict[str, Any]],
    summary: Dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Generate ``dashboard/index.html`` with live filtering and WCAG-compliant visuals."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Embed only anonymized public-safe fields
    safe_records = [
        {
            "id": r["record_id"],
            "cid": r["customer_id"],
            "seg": r["customer_segment"],
            "gov": r["governorate"],
            "plat": r["sales_platform"],
            "cat": r["product_category"],
            "sub": r["product_subcategory"],
            "color": r["metal_color"],
            "price": r["selling_price_egp"],
            "pay": r["payment_method"],
            "date": r["order_date"] or "Unknown",
            "month": r["order_month"],
            "exp_d": r["expected_delivery_days"],
            "act_d": r["actual_delivery_days"],
            "delay": r["delivery_delay_days"],
            "status": r["order_status"],
            "wb_ot": r["workbook_on_time_flag"],
            "del_ot": r["delivered_on_time_flag"],
            "realized": r["realized_revenue_egp"],
        }
        for r in records
    ]

    data_json = json.dumps(safe_records, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MISUO Sales Performance Dashboard | Ahmed Mohamed Refaat</title>
  <style>
    :root {{
      --bg: #0b1120;
      --surface: #131c31;
      --surface-2: #1b2845;
      --border: #263554;
      --text: #f8fafc;
      --muted: #94a3b8;
      --teal: #14b8a6;
      --emerald: #10b981;
      --blue: #38bdf8;
      --amber: #f59e0b;
      --coral: #f43f5e;
      --purple: #a78bfa;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px;
    }}
    .container {{ max-width: 1380px; margin: 0 auto; }}
    header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 20px;
    }}
    .brand h1 {{ font-size: 1.65rem; font-weight: 700; letter-spacing: -0.02em; }}
    .brand p {{ color: var(--muted); font-size: 0.92rem; margin-top: 4px; }}
    .badge {{
      display: inline-flex; align-items: center; gap: 8px;
      background: rgba(20, 184, 166, 0.14); color: var(--teal);
      border: 1px solid rgba(20, 184, 166, 0.35);
      padding: 6px 14px; border-radius: 999px; font-size: 0.82rem; font-weight: 600;
    }}
    .filters {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 12px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 20px;
    }}
    .filter-group label {{
      display: block; font-size: 0.74rem; text-transform: uppercase;
      letter-spacing: 0.06em; color: var(--muted); margin-bottom: 6px; font-weight: 600;
    }}
    .filter-group select, .reset-btn {{
      width: 100%; height: 38px; border-radius: 8px;
      background: var(--bg); color: var(--text);
      border: 1px solid var(--border); padding: 0 10px; font-size: 0.88rem;
    }}
    .reset-btn {{
      background: var(--surface-2); cursor: pointer; font-weight: 600;
      margin-top: 22px; transition: background 0.15s ease;
    }}
    .reset-btn:hover {{ background: #263861; border-color: var(--teal); }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
      gap: 14px;
      margin-bottom: 22px;
    }}
    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
      position: relative;
      overflow: hidden;
    }}
    .kpi-card::before {{
      content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px;
      background: var(--accent, var(--teal));
    }}
    .kpi-label {{ font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 600; }}
    .kpi-value {{ font-size: 1.55rem; font-weight: 700; margin: 6px 0 4px; }}
    .kpi-sub {{ font-size: 0.8rem; color: var(--muted); }}
    .charts-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
      gap: 18px;
      margin-bottom: 22px;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
    }}
    .panel h2 {{ font-size: 1rem; font-weight: 600; margin-bottom: 4px; }}
    .panel .panel-sub {{ font-size: 0.82rem; color: var(--muted); margin-bottom: 14px; }}
    .bar-row {{ margin-bottom: 11px; }}
    .bar-meta {{ display: flex; justify-content: space-between; font-size: 0.83rem; margin-bottom: 4px; gap: 8px; }}
    .bar-track {{ width: 100%; height: 10px; background: var(--bg); border-radius: 999px; overflow: hidden; display: flex; }}
    .bar-fill {{ height: 100%; transition: width 0.25s ease; }}
    .split-bar {{ width: 100%; height: 22px; background: var(--bg); border-radius: 8px; overflow: hidden; display: flex; margin: 12px 0 16px; }}
    .legend {{ display: flex; flex-wrap: wrap; gap: 14px; font-size: 0.82rem; color: var(--muted); margin-top: 8px; }}
    .legend-dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; margin-top: 10px; }}
    th, td {{ padding: 9px 10px; text-align: left; border-bottom: 1px solid var(--border); }}
    th {{ color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; }}
    .pill {{
      display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 0.74rem; font-weight: 600;
    }}
    .pill-del {{ background: rgba(16, 185, 129, 0.16); color: #34d399; }}
    .pill-fail {{ background: rgba(244, 63, 94, 0.16); color: #fb7185; }}
    .pill-ret {{ background: rgba(245, 158, 11, 0.16); color: #fbbf24; }}
    footer {{
      margin-top: 24px; padding-top: 16px; border-top: 1px solid var(--border);
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px;
      color: var(--muted); font-size: 0.82rem;
    }}
    footer a {{ color: var(--blue); text-decoration: none; }}
    footer a:hover {{ text-decoration: underline; }}
    @media (max-width: 640px) {{
      body {{ padding: 14px; }}
      .charts-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="brand">
        <h1>MISUO Sales Performance Dashboard</h1>
        <p>Interactive Executive Analytics · July–December 2024 · Anonymized Public-Safe Dataset (N = 120)</p>
      </div>
      <div class="badge" id="activeCountBadge">Showing 120 of 120 records</div>
    </header>

    <section class="filters" aria-label="Dashboard Filters">
      <div class="filter-group">
        <label for="fStatus">Order Status</label>
        <select id="fStatus"><option value="ALL">All Statuses</option></select>
      </div>
      <div class="filter-group">
        <label for="fPlatform">Sales Platform</label>
        <select id="fPlatform"><option value="ALL">All Platforms</option></select>
      </div>
      <div class="filter-group">
        <label for="fGov">Governorate</label>
        <select id="fGov"><option value="ALL">All Governorates</option></select>
      </div>
      <div class="filter-group">
        <label for="fCat">Product Category</label>
        <select id="fCat"><option value="ALL">All Categories</option></select>
      </div>
      <div class="filter-group">
        <label for="fSeg">Customer Segment</label>
        <select id="fSeg"><option value="ALL">All Segments</option></select>
      </div>
      <div class="filter-group">
        <button class="reset-btn" id="resetBtn" type="button">Reset Filters</button>
      </div>
    </section>

    <section class="kpi-grid" id="kpiGrid" aria-label="Key Performance Indicators"></section>

    <section class="charts-grid">
      <div class="panel">
        <h2>Monthly Sales &amp; Realized Revenue Trend</h2>
        <div class="panel-sub">Gross recorded sales (blue) vs. realized delivered revenue (emerald)</div>
        <div id="chartMonthly"></div>
      </div>
      <div class="panel">
        <h2>Fulfillment Status &amp; Revenue Leakage</h2>
        <div class="panel-sub">Separating delivered revenue from failed-delivery and returned value</div>
        <div id="chartStatus"></div>
      </div>
      <div class="panel">
        <h2>Sales Platform Economics</h2>
        <div class="panel-sub">Realized revenue vs. failed/returned leakage by channel</div>
        <div id="chartPlatform"></div>
      </div>
      <div class="panel">
        <h2>Product Category Performance</h2>
        <div class="panel-sub">Order volume, realized revenue, and average selling price</div>
        <div id="chartCategory"></div>
      </div>
      <div class="panel">
        <h2>Geographic Distribution (Governorates)</h2>
        <div class="panel-sub">Order concentration and fulfillment rate by governorate</div>
        <div id="chartGov"></div>
      </div>
      <div class="panel">
        <h2>Customer Segments &amp; Payment Method Risk</h2>
        <div class="panel-sub">Segment revenue split and failure rates by payment method</div>
        <div id="chartSegPay"></div>
      </div>
    </section>

    <section class="panel">
      <h2>Anonymized Order Records Explorer</h2>
      <div class="panel-sub">Showing top 25 matching records (customer PII replaced with SHA-256 pseudonymized IDs)</div>
      <div style="overflow-x: auto;">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Customer ID</th>
              <th>Order Date</th>
              <th>Platform</th>
              <th>Category</th>
              <th>Governorate</th>
              <th>Payment</th>
              <th>Price (EGP)</th>
              <th>Status</th>
              <th>Delay</th>
            </tr>
          </thead>
          <tbody id="recordsBody"></tbody>
        </table>
      </div>
    </section>

    <footer>
      <div>Prepared by <strong>Ahmed Mohamed Refaat</strong> · MISUO Sales Performance Analysis</div>
      <div>
        <a href="https://github.com/ahmedmohamedrefaat1" target="_blank" rel="noopener">GitHub</a> ·
        <a href="https://www.linkedin.com/in/ahmedmohamedrefaat1/" target="_blank" rel="noopener">LinkedIn</a>
      </div>
    </footer>
  </div>

  <script>
    const DATA = {data_json};

    const fmtEGP = (v) => "EGP " + Math.round(v).toLocaleString("en-US");
    const fmtEGP2 = (v) => "EGP " + Number(v).toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});

    function populateSelect(id, field) {{
      const sel = document.getElementById(id);
      const vals = [...new Set(DATA.map(r => r[field]))].sort();
      vals.forEach(v => {{
        const opt = document.createElement("option");
        opt.value = v; opt.textContent = v;
        sel.appendChild(opt);
      }});
    }}

    ["fStatus:status", "fPlatform:plat", "fGov:gov", "fCat:cat", "fSeg:seg"].forEach(pair => {{
      const [id, field] = pair.split(":");
      populateSelect(id, field);
      document.getElementById(id).addEventListener("change", render);
    }});

    document.getElementById("resetBtn").addEventListener("click", () => {{
      ["fStatus", "fPlatform", "fGov", "fCat", "fSeg"].forEach(id => document.getElementById(id).value = "ALL");
      render();
    }});

    function groupBy(arr, field) {{
      const map = new Map();
      arr.forEach(r => {{
        const k = r[field] || "Unspecified";
        if (!map.has(k)) map.set(k, []);
        map.get(k).push(r);
      }});
      return [...map.entries()].map(([label, items]) => {{
        const gross = items.reduce((s, x) => s + x.price, 0);
        const realized = items.reduce((s, x) => s + x.realized, 0);
        const failed = items.filter(x => x.status === "Failed Delivery").length;
        const delivered = items.filter(x => x.status === "Delivered").length;
        return {{ label, orders: items.length, gross, realized, failed, delivered, failRate: items.length ? (failed / items.length * 100) : 0 }};
      }});
    }}

    function render() {{
      const fStatus = document.getElementById("fStatus").value;
      const fPlatform = document.getElementById("fPlatform").value;
      const fGov = document.getElementById("fGov").value;
      const fCat = document.getElementById("fCat").value;
      const fSeg = document.getElementById("fSeg").value;

      const rows = DATA.filter(r =>
        (fStatus === "ALL" || r.status === fStatus) &&
        (fPlatform === "ALL" || r.plat === fPlatform) &&
        (fGov === "ALL" || r.gov === fGov) &&
        (fCat === "ALL" || r.cat === fCat) &&
        (fSeg === "ALL" || r.seg === fSeg)
      );

      document.getElementById("activeCountBadge").textContent = `Showing ${{rows.length}} of ${{DATA.length}} records`;

      const n = rows.length;
      const gross = rows.reduce((s, r) => s + r.price, 0);
      const realized = rows.reduce((s, r) => s + r.realized, 0);
      const failedRows = rows.filter(r => r.status === "Failed Delivery");
      const failedVal = failedRows.reduce((s, r) => s + r.price, 0);
      const delRows = rows.filter(r => r.status === "Delivered");
      const datedDel = delRows.filter(r => r.del_ot !== null);
      const onTimeCnt = datedDel.filter(r => r.del_ot === 1).length;
      const onTimePct = datedDel.length ? (onTimeCnt / datedDel.length * 100) : 0;
      const wbOnTimePct = n ? (rows.filter(r => r.wb_ot === 1).length / n * 100) : 0;
      const avgPrice = n ? gross / n : 0;

      const kpis = [
        {{ label: "Gross Recorded Sales", val: fmtEGP(gross), sub: `All statuses (${{n}} records)`, accent: "var(--blue)" }},
        {{ label: "Realized Revenue", val: fmtEGP(realized), sub: `${{gross ? (realized / gross * 100).toFixed(1) : "0.0"}}% of gross (${{delRows.length}} delivered)`, accent: "var(--emerald)" }},
        {{ label: "Failed Delivery Leakage", val: fmtEGP(failedVal), sub: `${{failedRows.length}} failed (${{n ? (failedRows.length / n * 100).toFixed(1) : "0.0"}}% of orders)`, accent: "var(--coral)" }},
        {{ label: "Delivered On-Time Rate", val: `${{onTimePct.toFixed(1)}}%`, sub: `${{onTimeCnt}} / ${{datedDel.length}} dated · ${{wbOnTimePct.toFixed(1)}}% all-rows`, accent: "var(--teal)" }},
        {{ label: "Average Selling Price", val: fmtEGP2(avgPrice), sub: "Mean recorded selling price", accent: "var(--purple)" }},
        {{ label: "Fulfillment Rate", val: `${{n ? (delRows.length / n * 100).toFixed(1) : "0.0"}}%`, sub: `${{delRows.length}} delivered / ${{n}} analyzed`, accent: "var(--amber)" }},
      ];

      document.getElementById("kpiGrid").innerHTML = kpis.map(k => `
        <div class="kpi-card" style="--accent: ${{k.accent}}">
          <div class="kpi-label">${{k.label}}</div>
          <div class="kpi-value">${{k.val}}</div>
          <div class="kpi-sub">${{k.sub}}</div>
        </div>
      `).join("");

      // Monthly
      const months = groupBy(rows, "month").sort((a, b) => (a.label === "Unknown" ? "9999" : a.label).localeCompare(b.label === "Unknown" ? "9999" : b.label));
      const maxM = Math.max(1, ...months.map(m => m.gross));
      document.getElementById("chartMonthly").innerHTML = months.map(m => `
        <div class="bar-row">
          <div class="bar-meta"><span><strong>${{m.label}}</strong> (${{m.orders}} ord)</span><span>${{fmtEGP(m.realized)}} / ${{fmtEGP(m.gross)}}</span></div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${{(m.realized / maxM * 100).toFixed(1)}}%; background:var(--emerald)"></div>
            <div class="bar-fill" style="width:${{((m.gross - m.realized) / maxM * 100).toFixed(1)}}%; background:var(--coral)"></div>
          </div>
        </div>
      `).join("") || "<p class='panel-sub'>No matching records.</p>";

      // Status
      const retRows = rows.filter(r => r.status === "Returned");
      const retVal = retRows.reduce((s, r) => s + r.price, 0);
      const pDel = n ? (delRows.length / n * 100) : 0;
      const pFail = n ? (failedRows.length / n * 100) : 0;
      const pRet = n ? (retRows.length / n * 100) : 0;
      document.getElementById("chartStatus").innerHTML = `
        <div class="split-bar">
          <div style="width:${{pDel.toFixed(1)}}%; background:var(--emerald)" title="Delivered"></div>
          <div style="width:${{pFail.toFixed(1)}}%; background:var(--coral)" title="Failed"></div>
          <div style="width:${{pRet.toFixed(1)}}%; background:var(--amber)" title="Returned"></div>
        </div>
        <div class="bar-row"><div class="bar-meta"><span><span class="legend-dot" style="background:var(--emerald)"></span>Delivered</span><span><strong>${{delRows.length}}</strong> (${{pDel.toFixed(1)}}%) · ${{fmtEGP(realized)}}</span></div></div>
        <div class="bar-row"><div class="bar-meta"><span><span class="legend-dot" style="background:var(--coral)"></span>Failed Delivery</span><span><strong>${{failedRows.length}}</strong> (${{pFail.toFixed(1)}}%) · ${{fmtEGP(failedVal)}}</span></div></div>
        <div class="bar-row"><div class="bar-meta"><span><span class="legend-dot" style="background:var(--amber)"></span>Returned</span><span><strong>${{retRows.length}}</strong> (${{pRet.toFixed(1)}}%) · ${{fmtEGP(retVal)}}</span></div></div>
      `;

      // Platform
      const plats = groupBy(rows, "plat").sort((a, b) => b.gross - a.gross);
      const maxP = Math.max(1, ...plats.map(p => p.gross));
      document.getElementById("chartPlatform").innerHTML = plats.map(p => `
        <div class="bar-row">
          <div class="bar-meta"><span><strong>${{p.label}}</strong> (${{p.orders}} ord)</span><span>${{fmtEGP(p.realized)}} · <span style="color:${{p.failRate >= 20 ? 'var(--coral)' : 'var(--muted)'}}">${{p.failRate.toFixed(1)}}% fail</span></span></div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${{(p.realized / maxP * 100).toFixed(1)}}%; background:var(--teal)"></div>
            <div class="bar-fill" style="width:${{((p.gross - p.realized) / maxP * 100).toFixed(1)}}%; background:var(--coral)"></div>
          </div>
        </div>
      `).join("");

      // Category
      const cats = groupBy(rows, "cat").sort((a, b) => b.orders - a.orders);
      const maxC = Math.max(1, ...cats.map(c => c.gross));
      document.getElementById("chartCategory").innerHTML = cats.map(c => `
        <div class="bar-row">
          <div class="bar-meta"><span><strong>${{c.label}}</strong> (${{c.orders}} ord)</span><span>${{fmtEGP(c.realized)}} realized · avg ${{fmtEGP(c.gross / c.orders)}}</span></div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${{(c.realized / maxC * 100).toFixed(1)}}%; background:var(--blue)"></div>
            <div class="bar-fill" style="width:${{((c.gross - c.realized) / maxC * 100).toFixed(1)}}%; background:var(--coral)"></div>
          </div>
        </div>
      `).join("");

      // Governorate
      const govs = groupBy(rows, "gov").sort((a, b) => b.orders - a.orders);
      const maxG = Math.max(1, ...govs.map(g => g.orders));
      document.getElementById("chartGov").innerHTML = govs.map(g => `
        <div class="bar-row">
          <div class="bar-meta"><span><strong>${{g.label}}</strong></span><span>${{g.orders}} ord · ${{fmtEGP(g.gross)}} (${{g.failRate.toFixed(0)}}% fail)</span></div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${{(g.orders / maxG * 100).toFixed(1)}}%; background:var(--purple)"></div>
          </div>
        </div>
      `).join("");

      // Segment & Payment
      const segs = groupBy(rows, "seg").sort((a, b) => b.orders - a.orders);
      const pays = groupBy(rows, "pay").sort((a, b) => b.orders - a.orders);
      document.getElementById("chartSegPay").innerHTML =
        `<div class="kpi-label" style="margin-bottom:8px;">Customer Segments</div>` +
        segs.map(s => `
          <div class="bar-row">
            <div class="bar-meta"><span><strong>${{s.label}}</strong> (${{s.orders}} ord, ${{(n ? s.orders / n * 100 : 0).toFixed(1)}}%)</span><span>${{fmtEGP(s.realized)}} · ${{s.failRate.toFixed(1)}}% fail</span></div>
            <div class="bar-track"><div class="bar-fill" style="width:${{(n ? s.orders / n * 100 : 0).toFixed(1)}}%; background:var(--emerald)"></div></div>
          </div>
        `).join("") +
        `<div class="kpi-label" style="margin:14px 0 8px;">Payment Method Failure Risk</div>` +
        pays.map(p => `
          <div class="bar-row">
            <div class="bar-meta"><span><strong>${{p.label}}</strong> (${{p.orders}} ord)</span><span>${{fmtEGP(p.gross)}} · <span style="color:${{p.failRate >= 20 ? 'var(--coral)' : 'var(--muted)'}}">${{p.failRate.toFixed(1)}}% fail</span></span></div>
            <div class="bar-track"><div class="bar-fill" style="width:${{(n ? p.orders / n * 100 : 0).toFixed(1)}}%; background:var(--amber)"></div></div>
          </div>
        `).join("");

      // Table
      document.getElementById("recordsBody").innerHTML = rows.slice(0, 25).map(r => {{
        const pillCls = r.status === "Delivered" ? "pill-del" : (r.status === "Failed Delivery" ? "pill-fail" : "pill-ret");
        const delayTxt = r.delay === null ? "—" : (r.delay > 0 ? `+${{r.delay}}d late` : `${{r.delay}}d`);
        return `
          <tr>
            <td>${{r.id}}</td>
            <td><code>${{r.cid}}</code></td>
            <td>${{r.date}}</td>
            <td>${{r.plat}}</td>
            <td>${{r.cat}}</td>
            <td>${{r.gov}}</td>
            <td>${{r.pay}}</td>
            <td>${{r.price.toLocaleString("en-US", {{ minimumFractionDigits: 2 }})}}</td>
            <td><span class="pill ${{pillCls}}">${{r.status}}</span></td>
            <td>${{delayTxt}}</td>
          </tr>
        `;
      }}).join("");
    }}

    render();
  </script>
</body>
</html>
"""
    out.write_text(html, encoding="utf-8")
    return out
