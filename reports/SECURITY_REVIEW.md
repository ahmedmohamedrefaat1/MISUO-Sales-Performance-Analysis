# Security & Privacy Review — MISUO Sales Performance Analysis

**Review Scope:** Source workbooks, processed outputs, Python pipeline, interactive HTML dashboard, documentation, and `.gitignore`.

---

## 1. Secrets & Credentials Scan

- **Hardcoded API keys / tokens / passwords:** None found.
- **Database connection strings / cloud credentials:** None found.
- **External network calls or third-party CDN scripts:** None — the Python pipeline uses 100% standard library modules, and `dashboard/index.html` is fully self-contained (zero external JS/CSS CDN dependencies, eliminating supply-chain or tracking exposure).

---

## 2. PII & Personal Data Findings

| Severity | Asset | Finding | Status |
| :---: | --- | --- | --- |
| **HIGH** | `data/raw/MISUO_Raw_Data.xlsx` | Contains 126 customer names (`Col D`), 118 street addresses (`Col E`), and **3 customer mobile phone numbers** in `Col F` (rows 37, 90, 109) | **Preserved locally (non-destructive); flagged for redaction or `.gitignore` before public GitHub push** |
| **MEDIUM** | `workbooks/MISUO_Sales_Analysis.xlsx` | Mobile phone column was removed, but `Col C` (120 customer names) and `Col E` (112 street addresses) remain | **Preserved locally; flagged for review before public push** |
| **MEDIUM** | `README.md` (original) | Exposed author's personal mobile number, personal email, and outdated LinkedIn URL | **FIXED** — removed personal phone/email; updated to official GitHub & LinkedIn URLs |
| **MEDIUM** | `reports/MISUO_Sales_Performance_Report.pdf` & `.pptx` (Slide 8) | Still displays author's personal phone, email, and old LinkedIn URL inside binary slides | **Documented** — update Slide 8 in PowerPoint before public upload |
| **LOW / PASS** | `data/processed/misuo_sales_clean.csv`, `misuo_sales_summary.json`, `dashboard/index.html` | Customer names and addresses stripped; replaced with deterministic SHA-256 tokens (`CUST-XXXXXXXX`) | **VERIFIED SAFE** via automated regex/PII assertions in `tests/test_etl.py` and `tests/test_outputs.py` |

---

## 3. Application & Code Security

- **HTML/SVG Injection Prevention:** All SVG chart strings in `src/chart_generator.py` are escaped with `html.escape()`. The HTML dashboard embeds JSON produced exclusively from sanitized, typed fields.
- **XML Parsing Safety:** `src/xlsx_reader.py` parses local trusted `.xlsx` files via `xml.etree.ElementTree.iterparse` without executing external entities or macros (`.xlsx` is macro-free; no `.xlsm`/VBA code exists).
- **Zero-Dependency Attack Surface:** No third-party PyPI or npm packages are installed, yielding zero known CVE exposure in the dependency tree.

---

## 4. Recommended Pre-Publication Privacy Action

Before pushing this repository to a **public** GitHub repository:
1. Either **exclude** `data/raw/MISUO_Raw_Data.xlsx` via `.gitignore` (keeping `data/processed/misuo_sales_clean.csv` as the public dataset), **or** blank out `Col D`, `Col E`, and `Col F` in `MISUO_Raw_Data.xlsx` and `Col C`/`Col E` in `MISUO_Sales_Analysis.xlsx`.
2. Update Slide 8 of `reports/MISUO_Sales_Performance_Report.pptx` to replace the personal phone/email and old LinkedIn URL with `https://github.com/ahmedmohamedrefaat1` and `https://www.linkedin.com/in/ahmedmohamedrefaat1/`, then re-export `MISUO_Sales_Performance_Report.pdf`.
