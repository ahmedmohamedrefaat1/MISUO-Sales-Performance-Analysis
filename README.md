# MISUO Sales Performance Analysis

### End-to-End Sales Analytics · Excel BI · Reproducible Python ETL · Interactive Executive Dashboard

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Stdlib%20Only-10B981)](src/)
[![Tests](https://img.shields.io/badge/Tests-14%20Passed-10B981)](tests/)
[![Workbook Optimized](https://img.shields.io/badge/Excel%20Size--91.6%25-38BDF8)](reports/PERFORMANCE_REPORT.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-A78BFA)](LICENSE)

**Author:** Ahmed Mohamed Refaat — [GitHub](https://github.com/ahmedmohamedrefaat1) · [LinkedIn](https://www.linkedin.com/in/ahmedmohamedrefaat1/)

---

## 1. Project Overview

**MISUO Sales Performance Analysis** is a production-grade sales analytics and business intelligence project built on real-world furniture order records (July–December 2024). It transforms unstructured, bilingual (Arabic/English) Excel order sheets into:

1. **An optimized Microsoft Excel BI workbook** (`workbooks/MISUO_Sales_Analysis.xlsx`) containing 10 Pivot Tables, 13 charts, and interactive slicers — stripped of 1,048,450+ phantom blank rows (**91.6% file size reduction**, from 2.91 MB to 244 KB).
2. **A zero-dependency Python ETL & Analytics pipeline** (`src/`) that reproduces cleaning, trims 116 trailing-whitespace anomalies, maps Arabic labels to canonical English dimensions, anonymizes customer PII with SHA-256 tokens, and reconciles every KPI.
3. **An interactive, WCAG-compliant Executive Web Dashboard** (`dashboard/index.html`) with live multi-dimensional filtering (Order Status, Platform, Governorate, Category, Segment) and real-time KPI recalculation.
4. **An automated `unittest` verification suite** (`tests/`, 14 tests) validating ETL accuracy, revenue conservation, on-time delivery denominators, workbook structural integrity, and zero PII leakage in public outputs.

![MISUO Analytics Pipeline Architecture](assets/charts/architecture_pipeline.svg)

---

## 2. Problem Statement & Objectives

MISUO's raw order tracking workbook (`126` rows, `21` columns) suffered from inconsistent Arabic spelling (`تم التسليم` vs. `نم التسليم`), mixed date formats, missing identifiers, unstandardized payment labels, and no separation between **gross recorded sales** and **realized delivered revenue**.

### Core Objectives
- **Quantify true commercial performance:** Separate gross recorded sales from realized delivered revenue and failed-delivery leakage.
- **Evaluate product & channel economics:** Identify top-performing categories, subcategories, metal colors, and sales platforms by both volume and realized revenue.
- **Audit fulfillment & delivery punctuality:** Establish accurate on-time delivery metrics using confirmed delivery dates rather than unadjusted all-row averages.
- **Deliver reproducible, privacy-safe analytics:** Ensure every metric is programmatically testable and public outputs contain zero customer PII.

---

## 3. Verified Executive KPIs (Jul–Dec 2024)

| Metric | Verified Value | Analytical Interpretation |
| --- | ---: | --- |
| **Gross Recorded Sales** | **EGP 1,252,638.32** | Sum of selling prices across all 120 analyzed records (all statuses) |
| **Realized (Delivered) Revenue** | **EGP 989,082.41** | **79.0%** of gross sales across **96 delivered orders** |
| **Failed Delivery Leakage** | **EGP 255,706.91** | **20.4%** of gross sales lost across **23 failed deliveries** |
| **Returned Value** | **EGP 7,849.00** | **0.6%** of gross sales (**1 returned order**) |
| **Total Analyzed Records** | **120** | Cleaned from 126 raw rows (note: rows, not 120 distinct order IDs) |
| **Average / Median Selling Price** | **EGP 10,438.65 / 10,102.50** | Range: EGP 4,020.00 – EGP 22,000.00 |
| **On-Time Rate (Fully-Dated Delivered)** | **47.8%** | **44 / 92** delivered orders with both expected and actual dates |
| **On-Time Rate (All Delivered)** | **45.8%** | **44 / 96** delivered orders (4 delivered rows lack expected or actual dates) |
| **On-Time Rate (Original Excel All-Rows)** | **36.7%** | **44 / 120** records (includes 23 failed + 1 returned in denominator) |
| **True Mean Delivery Duration** | **19.30 days** | Across 92 dated deliveries (median 19.0d; late orders average **+5.77d** delay) |
| **Best-Selling Category** | **Beds** | **83 records (69.2%)** · EGP 637,095.41 realized |
| **Most Common Metal Color** | **Black** | **45 of 102** populated metal-color records |
| **Leading Governorate** | **Cairo** | **56 records (46.7%)** · Giza follows with 24 (20.0%) |
| **Leading Sales Platform** | **Homezmart** | **78 records (65.0%)** · EGP 868,468 gross / EGP 663,260 realized |

---

## 4. Key Analytical Findings & Visuals

### Monthly Demand & Realized Revenue Trend
September 2024 generated **50.8% of total order volume** (**61 orders**, **EGP 649,981** gross / **EGP 514,613** realized), indicating strong seasonal demand concentration.

![Monthly Sales and Realized Revenue Trend](assets/charts/monthly_trend.svg)

### Sales Platform Economics & Channel Risk
While **Homezmart** dominates volume (**78 orders, 65.0%**), it carries a **21.8% delivery failure rate (17 failed)** and only **36.7% delivered on-time rate (22/60)** — significantly trailing **Chic Homes** (13.3% failure) and **Oscar Riten** (10.0% failure).

![Sales Platform Economics](assets/charts/platform_performance.svg)

### Product Category Revenue vs. Volume
**Beds** lead with 83 orders (69.2%). Notably, **Sofas** and **Tables** tie at **17 orders each**, yet **Sofas generate 2.19× more realized revenue** (**EGP 213,235**, avg EGP 14,778, 11.8% failure) than **Tables** (**EGP 97,452**, avg EGP 8,871, 29.4% failure).

![Product Category Performance](assets/charts/category_revenue_volume.svg)

### Fulfillment Status & On-Time Delivery Methodology Audit
Separating realized revenue from the **EGP 255,706.91** in failed deliveries and restricting the on-time denominator to the **92 fully-dated delivered orders** reveals a true punctuality rate of **47.8%** (52.2% late, averaging +5.77 days delay, max 20 days).

![Delivery Performance and On-Time Audit](assets/charts/delivery_status_punctuality.svg)

### Customer Segments & Payment Method Risk
- **Individuals** represent **73.3% of orders (88)** and **EGP 738,280.91** realized revenue (20.5% failure rate); **Companies** represent **26.7% (32)** and **EGP 250,801.50** realized revenue (15.6% failure rate).
- **Cash on Delivery (COD)** exhibits a **24.4% failure rate (10/41)** vs. **17.5% for Prepaid (11/63)** and **16.7% for Company Accounts (2/12)** — highlighting a direct lever to reduce delivery cancellations through pre-dispatch confirmation or deposit policies.

---

## 5. Interactive Dashboard & Original Excel BI

- **New Interactive Web Dashboard:** Open [`dashboard/index.html`](dashboard/index.html) locally in any modern browser to filter live by Order Status, Sales Platform, Governorate, Product Category, and Customer Segment.
- **Optimized Excel BI Workbook:** Open [`workbooks/MISUO_Sales_Analysis.xlsx`](workbooks/MISUO_Sales_Analysis.xlsx) in desktop Microsoft Excel to interact with the 10 Pivot Tables, 13 charts, and slicers.

<details>
<summary>View Original Excel Dashboard Screenshot (archived for before/after comparison)</summary>

![Original MISUO Excel Sales Dashboard](screenshots/dashboard_original_excel.png)

*Note: Visual audit identified low-contrast text on the "Best Color Sold" card and pie chart legends, missing data labels, and an all-rows on-time denominator — all resolved in the upgraded interactive web dashboard and static SVG visual suite.*

</details>

---

## 6. Technology Stack

- **Business Intelligence:** Microsoft Excel (Power Query / Formula Enrichment, 10 Pivot Tables, 13 Pivot Charts, Interactive Slicers)
- **Data Engineering & Analytics:** Python 3.12+ (100% standard library — `zipfile`, `xml.etree.ElementTree`, `csv`, `json`, `hashlib`, `statistics`, `unittest`)
- **Interactive Visualization:** Standalone HTML5, Modern CSS Grid, Vanilla JavaScript, Data-Driven SVG Charts
- **Reporting:** PDF & PowerPoint Executive Deck (`reports/MISUO_Sales_Performance_Report.pdf`)

---

## 7. Repository Structure

```text
MISUO-Sales-Performance-Analysis/
├── README.md                                 # Project overview, verified KPIs & usage guide
├── LICENSE                                   # MIT License
├── .gitignore                                # Python, Office temp, OS & env exclusions
├── src/
│   ├── __init__.py
│   ├── xlsx_reader.py                        # Streaming zero-dependency OpenXML .xlsx parser
│   ├── etl.py                                # Cleaning, bilingual mapping & SHA-256 PII masking
│   ├── analytics.py                          # KPI reconciliation & dimensional aggregations
│   ├── chart_generator.py                    # Data-driven static SVG chart generator
│   ├── dashboard_builder.py                  # Interactive standalone HTML dashboard builder
│   ├── optimize_workbook.py                  # Strips 1,048,450+ phantom blank Excel rows
│   └── pipeline.py                           # End-to-end CLI pipeline orchestrator
├── tests/
│   ├── test_etl.py                           # Record counts, whitespace & PII anonymization tests
│   ├── test_analytics.py                     # Exact KPI & revenue conservation tests
│   ├── test_workbook_integrity.py            # Excel ZIP, Pivot/Chart preservation & size tests
│   └── test_outputs.py                       # JSON, SVG XML & HTML dashboard validation
├── data/
│   ├── raw/MISUO_Raw_Data.xlsx               # Source workbook (126 rows, 21 cols)
│   └── processed/
│       ├── misuo_sales_clean.csv             # Anonymized, normalized dataset (120 rows)
│       └── misuo_sales_summary.json          # Full verified KPI & breakdown JSON
├── workbooks/
│   └── MISUO_Sales_Analysis.xlsx             # Optimized Excel BI workbook (244 KB, -91.6%)
├── dashboard/
│   └── index.html                            # Interactive executive dashboard (open in browser)
├── assets/charts/                            # 5 publication-grade SVG charts & architecture diagram
├── screenshots/
│   └── dashboard_original_excel.png          # Original Excel dashboard reference
├── docs/
│   ├── ARCHITECTURE.md                       # System architecture & data flow
│   ├── DATA_DICTIONARY.md                    # Schema & bilingual mapping reference
│   ├── METHODOLOGY.md                        # Cleaning rules, KPI definitions & audit notes
│   ├── GITHUB_PUBLICATION.md                 # GitHub metadata, topics & publishing checklist
│   ├── LINKEDIN_PUBLICATION.md               # LinkedIn project entry & announcement post
│   └── INTERVIEW_PREP.md                     # Technical interview Q&A grounded in this project
└── reports/
    ├── MISUO_Sales_Performance_Report.pdf    # Executive presentation (PDF)
    ├── MISUO_Sales_Performance_Report.pptx   # Executive presentation (PowerPoint)
    ├── PROJECT_AUDIT.md                      # Comprehensive technical & data audit
    ├── IMPLEMENTATION_REPORT.md              # Record of all engineering & design changes
    ├── TESTING_REPORT.md                     # Verified automated test results
    ├── SECURITY_REVIEW.md                    # PII audit, privacy controls & publication guidance
    ├── PERFORMANCE_REPORT.md                 # Measured before/after size & runtime benchmarks
    └── FINAL_DELIVERY_REPORT.md              # Quality gates evaluation & handoff summary
```

---

## 8. Installation, Usage & Testing

No external packages or `pip install` steps are required — the pipeline runs natively on **Python 3.10+**.

### Run the Complete Analytics Pipeline
```bash
python -m src.pipeline
```
This parses `workbooks/MISUO_Sales_Analysis.xlsx`, generates the anonymized `data/processed/misuo_sales_clean.csv` and `data/processed/misuo_sales_summary.json`, refreshes all 5 SVG charts in `assets/charts/`, and rebuilds `dashboard/index.html` in ~0.2 seconds.

### Run the Automated Test Suite
```bash
python -m unittest discover -s tests -v
```
Expected result: **14 tests run, 14 passed (`OK`)**.

### Open the Interactive Dashboard
Open `dashboard/index.html` directly in Chrome, Edge, Firefox, or Safari.

---

## 9. Limitations & Privacy Note

- **Dataset scope:** Analysis covers 120 prepared order rows from July–December 2024; 1 failed record lacks an order date, and 4 delivered records lack either an expected or actual delivery date.
- **Row-level vs. Order-ID grain:** `order_id` is populated on 70 of 120 rows (61 unique values), so `Total Orders = 120` represents analyzed line-item records rather than 120 distinct order IDs.
- **PII governance:** All public-facing pipeline outputs (`data/processed/misuo_sales_clean.csv`, `misuo_sales_summary.json`, `dashboard/index.html`) are strictly anonymized. Before pushing `data/raw/MISUO_Raw_Data.xlsx` or `workbooks/MISUO_Sales_Analysis.xlsx` to a public remote repository, review [`reports/SECURITY_REVIEW.md`](reports/SECURITY_REVIEW.md) regarding raw customer names/addresses and 3 phone numbers in the source spreadsheet.

---

## 10. Future Improvements

- Automate dynamic Excel formulas for `on time` (replacing hardcoded `0`/`1` values) and separate `Realized Revenue` Pivot measures inside the workbook.
- Add unit-cost and shipping-fee fields to move from gross/realized revenue to **net contribution margin by platform and product**.
- Connect the Python ETL pipeline to a scheduled refresh or lightweight SQLite/PostgreSQL store as monthly order volume scales.

---

## 11. Author

**Ahmed Mohamed Refaat**  
- **GitHub:** [https://github.com/ahmedmohamedrefaat1](https://github.com/ahmedmohamedrefaat1)
- **LinkedIn:** [https://www.linkedin.com/in/ahmedmohamedrefaat1/](https://www.linkedin.com/in/ahmedmohamedrefaat1/)
