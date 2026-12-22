# Analytical Methodology & Metric Governance

## 1. Data Preparation Stages

1. **Raw Source Ingestion (`126` rows, `21` columns):** Original Excel file `data/raw/MISUO_Raw_Data.xlsx` contained 11 inconsistent status spellings (e.g., `تم التسليم`, `نم التسليم`, `تم التسليم `, `لغى`, `لاغى`, `لغي`), mixed text/serial dates, and unstandardized locations.
2. **Excel BI Preparation (`120` rows, `24` columns):** Consolidated statuses into 3 clean categories, extracted governorates from addresses, classified customers into individuals vs. companies, and added delivery duration columns.
3. **Python ETL Hardening (`src/etl.py`):**
   - Trimmed **116 trailing/leading whitespace instances** across categorical fields.
   - Merged duplicate subcategories (`دورين` / `دورين ` → 47 Bunk Beds; `فردى` / `فردى ` → 28 Single Beds).
   - Consolidated 6 raw payment strings into 4 canonical payment methods (`Prepaid`, `Cash on Delivery`, `Company Account`, `Unspecified`).
   - Replaced customer names and addresses with irreversible SHA-256 pseudonymized IDs (`CUST-XXXXXXXX`) in all public outputs.

## 2. KPI Definitions & Reconciliation

### Revenue Separation
- **Gross Recorded Sales** = $\sum \text{selling\_price\_egp}$ across all 120 rows = **EGP 1,252,638.32**.
- **Realized Revenue** = $\sum \text{selling\_price\_egp}$ where `order_status == "Delivered"` = **EGP 989,082.41 (79.0%)**.
- **Failed Delivery Leakage** = $\sum \text{selling\_price\_egp}$ where `order_status == "Failed Delivery"` = **EGP 255,706.91 (20.4%)**.
- **Returned Value** = **EGP 7,849.00 (0.6%)**.

### On-Time Delivery Rate (Denominator Transparency)
Because the original Excel dashboard divides `44` on-time flags by all `120` rows (including 23 failed deliveries and 1 return), we report all three reconciled views explicitly:

| Definition | Formula | Verified Result |
| --- | --- | ---: |
| **Original Excel Dashboard KPI** | `44 / 120` (all rows) | **36.7%** |
| **All Delivered Orders** | `44 / 96` (delivered rows) | **45.8%** |
| **Fully-Dated Delivered Orders (Recommended)** | `44 / 92` (delivered with both expected & actual dates) | **47.8%** |

### Delivery Duration Correction
In the original Excel workbook, `=AVERAGE(misuo[المدة الفعلية])` yielded **15.21 days** because failed deliveries and undated rows carried `0` in the actual-duration column. Filtering strictly to the **92 fully-dated delivered orders** produces the unbiased operational metrics:
- **Mean Actual Delivery Duration:** **19.30 days** (median **19.0 days**)
- **Mean Expected Delivery Duration:** **23.30 days** (median **16.0 days**)
- **Late Deliveries:** **48 / 92 (52.2%)**, averaging **+5.77 days** late (median **5.0 days**, max **20 days**).
