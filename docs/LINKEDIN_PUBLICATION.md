# LinkedIn Publication Package — MISUO Sales Performance Analysis

**Target Profile:** https://www.linkedin.com/in/ahmedmohamedrefaat1/  
**Project URL:** https://github.com/ahmedmohamedrefaat1/MISUO-Sales-Performance-Analysis

---

## 1. LinkedIn Project Entry (Copy-Paste Ready)

### Project Title
**MISUO Sales Performance Analysis — Excel BI, Reproducible Python ETL & Interactive Executive Dashboard**

### Project Description
Built an end-to-end sales analytics and business intelligence solution on 2024 furniture order records (126 raw rows → 120 analyzed records, EGP 1.25M gross sales). Started with an interactive Microsoft Excel dashboard (10 Pivot Tables, 13 charts, slicers) and upgraded the project into a production-ready, verifiable analytics pipeline using zero-dependency Python:

• Separated Realized Delivered Revenue (EGP 989,082.41 | 79.0%) from Failed Delivery Leakage (EGP 255,706.91 | 20.4%) and Returns (EGP 7,849.00 | 0.6%).
• Audited and corrected the On-Time Delivery metric denominator from 36.7% (44/120 all rows) to 47.8% (44/92 fully-dated delivered orders) and uncovered an unbiased mean delivery duration of 19.3 days (late orders averaging +5.77 days).
• Identified key commercial drivers: September 2024 accounted for 50.8% of orders; Sofas generated 2.19× more realized revenue than Tables on identical order volume (17 orders each); Cash on Delivery carried a 24.4% failure rate vs. 17.5% for Prepaid.
• Optimized the Excel workbook at the OpenXML layer, stripping 1,048,450+ phantom blank rows to shrink file size by 91.6% (2.91 MB → 244 KB) and cut pipeline runtime from 4.99s to ~0.2s.
• Built a standalone interactive HTML executive dashboard with live cross-filtering, SHA-256 customer PII anonymization, 5 static SVG charts, and 14 automated unittest checks.

### Skills to Tag on LinkedIn
`Data Analytics` · `Microsoft Excel` · `Pivot Tables` · `Python` · `ETL` · `Business Intelligence (BI)` · `Data Cleaning` · `Data Visualization` · `KPI Reporting` · `Dashboard Design` · `Automated Testing`

### Recommended Media Upload Order
1. `assets/charts/monthly_trend.svg` (or PNG export of `dashboard/index.html` after opening in browser)
2. `assets/charts/platform_performance.svg`
3. `assets/charts/category_revenue_volume.svg`
4. `assets/charts/delivery_status_punctuality.svg`
5. `assets/charts/architecture_pipeline.svg`

---

## 2. LinkedIn Announcement Post (Copy-Paste Ready)

Turning raw, messy sales spreadsheets into trustworthy business decisions takes more than building charts — it takes auditing the definitions behind every KPI.

I recently upgraded my **MISUO Sales Performance Analysis** project from an Excel Pivot Dashboard into a reproducible, fully tested analytics pipeline and interactive web dashboard.

**The Problem:**
The original 2024 furniture order workbook (126 raw Arabic rows → 120 analyzed records) had inconsistent status labels, 116 trailing-whitespace anomalies, mixed date formats, and a single "Total Sales" figure that blended delivered revenue with failed deliveries. Even the workbook itself was bloated to 2.91 MB because of 1M+ phantom empty rows.

**What I Built & Verified:**
- **Excel BI Optimization:** Stripped 1,048,450+ phantom blank rows at the OpenXML level, reducing `MISUO_Sales_Analysis.xlsx` by **91.6%** (2.91 MB → 244 KB) while keeping all 10 Pivot Tables, 13 charts, and slicers intact.
- **Zero-Dependency Python ETL & KPI Engine:** Normalized bilingual Arabic/English dimensions, pseudonymized customer PII with SHA-256 tokens for public-safe sharing, and automated all KPI calculations (~0.2s runtime).
- **Interactive Executive Dashboard & 14 Automated Tests:** Built a standalone HTML dashboard with live filtering by status, platform, governorate, category, and segment — backed by 14 `unittest` checks verifying revenue conservation, data hygiene, and zero PII leakage.

**Key Verified Findings:**
1. **Revenue Leakage:** Out of **EGP 1,252,638** in gross recorded sales, **EGP 989,082 (79.0%)** was realized on 96 delivered orders — while **EGP 255,707 (20.4%)** was lost across 23 failed deliveries.
2. **Channel Economics:** Homezmart drove 65.0% of orders (78) but had a 21.8% failure rate and 36.7% delivered on-time rate, compared to 13.3% failure on Chic Homes and 10.0% on Oscar Riten.
3. **Category Margin Signal:** Sofas and Tables tied at 17 orders each, yet Sofas generated **2.19× more realized revenue** (EGP 213.2K vs. EGP 97.5K) with less than half the failure rate.
4. **Metric Governance:** Correcting the on-time denominator from all 120 rows (36.7%) to the 92 delivered orders with complete expected and actual dates revealed a true punctuality rate of **47.8%** (late orders averaging +5.77 days).

**Biggest Lesson Learned:**
A dashboard is only as reliable as its denominators and data hygiene. Catching zero-skewed averages, trailing-space category splits, and PII exposure turned a standard BI exercise into a production-ready analytical deliverable.

Explore the full code, interactive dashboard, and documentation on GitHub:
https://github.com/ahmedmohamedrefaat1/MISUO-Sales-Performance-Analysis

#DataAnalytics #BusinessIntelligence #Python #Excel #SalesAnalytics #DataVisualization #Portfolio
