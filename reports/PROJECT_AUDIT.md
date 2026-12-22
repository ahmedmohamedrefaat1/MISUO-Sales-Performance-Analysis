# Comprehensive Technical & Data Audit — MISUO Sales Performance Analysis

**Audited Project:** MISUO Sales Performance Analysis  
**Author:** Ahmed Mohamed Refaat  
**Audit Scope:** Source Excel workbooks (`MISUO_Raw_Data.xlsx`, `MISUO_Sales_Analysis.xlsx`), static dashboard (`dashboard.png`), executive reports (`.pdf`, `.pptx`), and repository hygiene.

---

## 1. Verified Project Inventory (Initial State)

| File | Initial Size | Type / Role |
| --- | ---: | --- |
| `MISUO_Raw_Data.xlsx` | 45,349 B | Source Arabic sales log (2 sheets: `الارشادات`, `البيانات` — 126 data rows, 21 cols) |
| `MISUO_Sales_Analysis.xlsx` | 2,912,812 B | Analysis BI workbook (4 sheets, 10 Pivot Tables, 13 Charts, 1 Slicer, 120 data rows, 24 cols) |
| `dashboard.png` | 314,260 B | Static screenshot of Excel dashboard |
| `MISUO_Sales_Performance_Report.pdf` | 555,740 B | 8-page executive presentation |
| `MISUO_Sales_Performance_Report.pptx` | 102,872 B | Source PowerPoint deck |
| `README.md` | 7,069 B | Project documentation |
| `.gitignore` | 117 B | Minimal Office/OS exclusions |

---

## 2. Critical & High-Priority Audit Findings

### 2.1 Performance & File Bloat (HIGH — FIXED)
- **Finding:** `xl/worksheets/sheet2.xml` (`البيانات`) inside `MISUO_Sales_Analysis.xlsx` had `<dimension ref="A1:X1048576"/>` and **1,048,576 `<row>` elements**, inflating the uncompressed XML to **40.98 MB** and the workbook to **2.91 MB** for a 120-row dataset.
- **Impact:** Sluggish Excel open/save times and ~5-second automated parsing latency.
- **Resolution:** Stripped phantom empty rows beyond row 124 via `src/optimize_workbook.py`, reducing workbook size by **91.6%** (to **244 KB**) and XML by **99.7%** (to **117.8 KB**).

### 2.2 KPI & Analytical Logic Gaps (HIGH — FIXED)
- **Gross vs. Realized Revenue Conflation:** The original dashboard reported `Total Sales = 1,252,638 EGP` across all statuses without isolating **EGP 989,082.41 (79.0%)** in realized delivered revenue from **EGP 255,706.91 (20.4%)** in failed deliveries and **EGP 7,849.00 (0.6%)** returned.
- **On-Time Delivery Denominator & Hardcoding:** Column `X` (`on time`) was 100% hardcoded (`0`/`1`, zero formulas). Dividing `44` on-time flags by `120` total rows yielded **36.7%**, conflating fulfillment failure with delivery lateness. Restricting to the **92 fully-dated delivered orders** yields **47.8%** on-time (44/92) and **52.2%** late (48/92).
- **Zero-Skewed Average Delivery Duration:** Row 123 used `=AVERAGE(misuo[المدة الفعلية])` = **15.21 days**, which included `0` values from 23 failed deliveries and 2 delivered rows missing actual dates. True mean delivery duration across the 92 dated deliveries is **19.30 days** (median **19.0 days**).

### 2.3 Remaining Data Quality Defects (MEDIUM — FIXED IN PIPELINE)
- **116 trailing/leading whitespace fields** across categorical columns split identical categories (`دورين` 42 vs. `دورين ` 5; `فردى` 26 vs. `فردى ` 2; `مسبق الدفع` 49 vs. `مسبق الدفع ` 13 vs. `مسبق` 1).
- **Uncleaned sentinel values:** 4 records had `'0'` as payment method; 18 records lacked metal color; 11 records had `غير محدد` (Unspecified) governorate; 2 delivered records lacked actual delivery dates and 2 lacked expected delivery dates.
- **Column contamination:** `Col V` (`المسئول عن التسليم`) contained product descriptions (e.g., `كنبه سرير رمادى `) on some rows.
- **Generic sheet names:** `Sheet1` and `Sheet2` in `MISUO_Sales_Analysis.xlsx` lacked descriptive names.

### 2.4 Visual & UX Accessibility Defects (MEDIUM — FIXED IN NEW DASHBOARD & CHARTS)
- In `dashboard.png`, the **Best Color Sold** KPI displayed `"Black"` in black text on a dark navy background (WCAG contrast failure).
- Pie chart legends rendered dark red/blue text against dark navy backgrounds without percentage labels.
- Mixed English titles with untranslated Arabic categories limited readability for international recruiters.

### 2.5 Privacy, PII & Identity Hygiene (HIGH — MITIGATED & DOCUMENTED)
- `README.md` exposed Ahmed's personal phone number and personal email and linked to an outdated LinkedIn slug (`ahmed-mohamed-refaat-642064330`) instead of `https://www.linkedin.com/in/ahmedmohamedrefaat1/` and `https://github.com/ahmedmohamedrefaat1`.
- `data/raw/MISUO_Raw_Data.xlsx` contains customer names (126), addresses (118), and **3 customer mobile phone numbers** in `Col F` (rows 37, 90, 109). `workbooks/MISUO_Sales_Analysis.xlsx` retains customer names (120) and addresses (112).
- **Mitigation:** Removed personal contact info and corrected owner links in `README.md` and `dashboard/index.html`; pseudonymized all customer PII via SHA-256 in all public pipeline outputs (`misuo_sales_clean.csv`, `misuo_sales_summary.json`, `dashboard/index.html`); documented pre-push PII governance for raw Excel files in `SECURITY_REVIEW.md`.
