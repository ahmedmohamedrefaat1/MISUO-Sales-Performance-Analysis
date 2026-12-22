# System Architecture — MISUO Sales Performance Analysis

## 1. Architectural Overview

The project combines an **Excel Business Intelligence layer** (familiar to business stakeholders) with a **reproducible, zero-dependency Python analytics and visualization pipeline** (providing automated quality assurance, PII anonymization, version-controllable logic, and an accessible interactive web dashboard).

![Architecture Diagram](../assets/charts/architecture_pipeline.svg)

## 2. Component Breakdown

| Layer | Module / Artifact | Responsibility |
| --- | --- | --- |
| **Source Layer** | `data/raw/MISUO_Raw_Data.xlsx` | Original 126-row, 21-column Arabic sales log |
| **Excel BI Layer** | `workbooks/MISUO_Sales_Analysis.xlsx` | Cleaned 120-row dataset, 10 Pivot Tables, 13 Charts, Slicer; optimized from 2.91 MB to 244 KB |
| **Ingestion Layer** | `src/xlsx_reader.py` | Streaming OpenXML (`zipfile` + `ET.iterparse`) reader with Excel 1900-serial date conversion |
| **Transformation Layer** | `src/etl.py` | Whitespace normalization, bilingual Arabic→English canonical mapping, dynamic date-diff calculation, SHA-256 customer pseudonymization |
| **Analytics Layer** | `src/analytics.py` | Multi-dimensional aggregation, revenue vs. leakage separation, multi-denominator on-time delivery reconciliation |
| **Optimization Layer** | `src/optimize_workbook.py` | Safe OpenXML surgical cleanup stripping 1,048,450+ phantom blank rows without touching BI objects |
| **Presentation Layer** | `src/chart_generator.py`, `src/dashboard_builder.py` | Static SVG visual assets (`assets/charts/`) and standalone interactive HTML dashboard (`dashboard/index.html`) |
| **Verification Layer** | `tests/` | 14 automated `unittest` cases covering ETL, KPI reconciliation, workbook integrity, and PII safety |

## 3. Data Flow

1. `src/pipeline.py` invokes `extract_and_clean()` on `workbooks/MISUO_Sales_Analysis.xlsx` and cross-checks raw record count in `data/raw/MISUO_Raw_Data.xlsx`.
2. `write_clean_csv()` exports 120 anonymized, normalized rows to `data/processed/misuo_sales_clean.csv`.
3. `compute_analytics()` aggregates all KPIs and 9 dimensional breakdowns and writes `data/processed/misuo_sales_summary.json`.
4. `generate_all_charts()` renders 5 deterministic SVG charts directly from the verified summary JSON.
5. `build_interactive_dashboard()` embeds only the anonymized dataset into `dashboard/index.html` with client-side cross-filtering.

## 4. Key Architectural Decisions

- **Zero External Dependencies:** Using Python's standard library (`zipfile`, `xml.etree.ElementTree`, `csv`, `json`, `hashlib`, `statistics`, `unittest`) guarantees 100% reproducibility on any Python 3.10+ environment without `pip` or binary wheel friction.
- **Streaming XML Parsing:** `ET.iterparse` with element clearing (`elem.clear()`) keeps memory usage flat even when reading bloated worksheets.
- **Separation of Public vs. Raw Data:** Raw customer identifiers remain isolated in source Excel files while all generated CSV, JSON, SVG, and HTML artifacts are strictly pseudonymized.
