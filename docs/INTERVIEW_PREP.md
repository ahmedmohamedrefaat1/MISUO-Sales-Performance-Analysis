# Technical Interview Preparation — MISUO Sales Performance Analysis

Use this guide to confidently walk technical interviewers and hiring managers through every analytical, engineering, and design decision in this project.

---

## 1. Project Overview & Architecture

### Q1: Walk me through the architecture of this project. Why combine Excel with Python?
**Model Answer:**  
The project started with an Excel-based BI workflow (`MISUO_Raw_Data.xlsx` → `MISUO_Sales_Analysis.xlsx` with 10 Pivot Tables, 13 charts, and slicers) because business stakeholders work natively in Excel. However, Excel workbooks alone are hard to version-control, test, or audit for subtle data bugs. So I added a **zero-dependency Python ETL, analytics, and testing layer (`src/`, `tests/`)** that streams the OpenXML workbook directly, reproduces all cleaning and bilingual Arabic-to-English mappings, pseudonymizes customer PII, reconciles every KPI programmatically, and generates both static SVG charts and a standalone interactive HTML dashboard (`dashboard/index.html`).

### Q2: Why did you write a custom streaming `.xlsx` reader instead of using `pandas` or `openpyxl`?
**Model Answer:**  
For a 120-row dataset, pulling in heavy external dependencies creates environment friction and slower cold starts. Because `.xlsx` is just a ZIP archive of OpenXML files (`xl/sharedStrings.xml`, `xl/worksheets/sheet2.xml`), using Python's built-in `zipfile` and `xml.etree.ElementTree.iterparse` gave me constant-memory streaming, zero external installation requirements, ~0.2-second full pipeline execution, and direct visibility into the XML bloat bug (`1,048,576` empty `<row>` elements) that standard high-level loaders hide.

---

## 2. Analytical Rigor & Metric Governance

### Q3: What was the most important analytical correction you made during your audit?
**Model Answer:**  
Three interrelated KPI corrections:
1. **Gross vs. Realized Revenue:** The initial dashboard reported `EGP 1,252,638` as "Total Sales," which included 23 failed deliveries (`EGP 255,707`, 20.4%) and 1 return (`EGP 7,849`). Separating **Realized Delivered Revenue (`EGP 989,082`, 79.0%)** immediately surfaced over a quarter-million EGP in fulfillment leakage.
2. **On-Time Delivery Denominator:** The Excel workbook divided `44` on-time flags by all `120` rows (`36.7%`), penalizing punctuality for orders that were never delivered. Restricting the denominator to the **92 delivered orders with both expected and actual dates** gives the true punctuality rate of **47.8%** (44/92), with late deliveries averaging **+5.77 days** late.
3. **Zero-Skewed Delivery Duration:** Excel's `=AVERAGE(misuo[المدة الفعلية])` returned `15.21 days` because failed and undated orders held `0`. Excluding zeros revealed the true mean actual delivery duration is **19.30 days** (median 19.0 days).

### Q4: What business recommendations would you present to MISUO's management based on this data?
**Model Answer:**  
1. **Target Failed-Delivery Leakage (EGP 255.7K):** Cash on Delivery has a **24.4% failure rate** vs. **17.5% for Prepaid**. Introducing pre-dispatch SMS/WhatsApp confirmation or a small deposit on COD orders could recover substantial revenue.
2. **Audit Homezmart Fulfillment SLAs:** Homezmart brings 65% of volume (78 orders) but has a **21.8% failure rate** and only **36.7% delivered on-time rate**, vs. 13.3% failure on Chic Homes and 10.0% on Oscar Riten.
3. **Prioritize High-Yield Categories:** Sofas and Tables both had 17 orders, yet Sofas delivered **2.19× more realized revenue** (`EGP 213.2K` vs. `EGP 97.5K`) with far lower failure rates (11.8% vs. 29.4%).
4. **Plan Capacity for Seasonal Spikes:** September 2024 alone drove **50.8% of total volume (61 orders)** — pre-staging inventory for Black-frame Beds in Cairo (46.7%) and Giza (20.0%) directly addresses peak demand.

---

## 3. Performance, Data Quality & Security

### Q5: How did you reduce the Excel workbook size by 91.6% without breaking Pivot Tables or Charts?
**Model Answer:**  
Inspecting the ZIP entries showed `xl/worksheets/sheet2.xml` was **40.98 MB uncompressed** because formatting had been applied down to row `1,048,576`. In `src/optimize_workbook.py`, I surgically stripped only empty `<row>` elements beyond row 124 (with a safety guard ensuring no row containing `<v>`, `<f>`, or `<is>` could ever be dropped) and updated `<dimension ref="A1:X124"/>`, while copying all Pivot Tables, Pivot Caches, Charts, Slicers, and Styles byte-for-byte. File size dropped from **2.91 MB to 244 KB**, and pipeline runtime dropped from **4.99 seconds to ~0.2 seconds** (22×–46× faster).

### Q6: How did you handle customer privacy and PII?
**Model Answer:**  
My audit caught customer names, street addresses, and 3 Egyptian mobile numbers in the raw source workbook, plus personal contact details in the old README. In the ETL pipeline, I strip raw names, addresses, and phone numbers and replace customer identifiers with deterministic **SHA-256 pseudonymized tokens (`CUST-XXXXXXXX`)**. Automated tests in `tests/test_etl.py` and `tests/test_outputs.py` run regex checks on both `misuo_sales_clean.csv` and `dashboard/index.html` to guarantee zero phone numbers or personal emails can leak into public deliverables.

### Q7: What data quality issues remained in the "cleaned" Excel file, and how did you catch them?
**Model Answer:**  
Running programmatic frequency distributions revealed **116 trailing/leading whitespace fields** that silently split identical categories (`دورين` vs. `دورين `, `فردى` vs. `فردى `, `مسبق الدفع` vs. `مسبق الدفع `), sentinel `'0'` values in payment methods, 4 delivered rows missing expected or actual dates, and hardcoded `0`/`1` values in the `on time` column instead of formulas.

---

## 4. Testing, Limitations & Future Scale

### Q8: How do you test an analytics project?
**Model Answer:**  
I built a 14-test `unittest` suite across 4 areas:
- **ETL integrity:** Exact row counts (126 raw, 120 analyzed), zero untrimmed whitespace, canonical payment methods, and PII anonymization.
- **KPI reconciliation:** Revenue conservation (`realized + failed + returned == gross`), exact status counts, and all three on-time delivery denominators.
- **Workbook structural integrity:** Valid ZIP/XML, file size < 350 KB, `A1:X124` dimension, and preservation of 4 sheets, 10 Pivot Tables, 13 Charts, and 1 Slicer.
- **Output validation:** Valid JSON, well-formed SVG XML across all 5 charts, and PII-free HTML dashboard.

### Q9: What are the key limitations of this dataset and how would you scale this in production?
**Model Answer:**  
- **Grain limitation:** `order_id` is only populated on 70 of 120 rows (61 unique), so `120` represents analyzed line-item records rather than 120 verified unique orders.
- **Missing cost data:** Without unit COGS and shipping fees, we can measure realized revenue but not net margin.
- **Production scaling:** As order volume grows from hundreds to tens of thousands of rows, I would ingest directly from the e-commerce/ERP API into PostgreSQL/BigQuery with dbt models, enforce schema contracts at ingestion, and connect Power BI or Superset to the modeled warehouse.
