# Data Dictionary — MISUO Sales Performance Analysis

## 1. Processed Public-Safe Dataset (`data/processed/misuo_sales_clean.csv`)

Grain: **1 row = 1 analyzed sales record** (`N = 120`, July–December 2024).

| Column | Type | Nullable | Description & Derivation |
| --- | --- | --- | --- |
| `record_id` | Integer | No | Sequential row identifier (`1`–`120`) |
| `operation_id` | String | Yes | Source operation number (`رقم العملية`), populated on 89/120 rows |
| `order_id` | String | Yes | Source order number (`رقم الطلب`), populated on 70/120 rows (61 unique) |
| `customer_id` | String | No | Deterministic SHA-256 pseudonymized customer token (`CUST-XXXXXXXX`); replaces raw customer name |
| `customer_segment` | String | No | Canonical English customer type: `Individual` (88) or `Company` (32) |
| `governorate` | String | No | Standardized Egyptian governorate (9 values including `Unspecified`) |
| `governorate_ar` | String | No | Trimmed original Arabic governorate label |
| `sales_platform` | String | No | Standardized sales channel (8 channels, led by `Homezmart`) |
| `sales_platform_ar` | String | No | Trimmed original Arabic platform label |
| `product_category` | String | No | Canonical product category (`Beds`, `Sofas`, `Tables`, `Sectionals`, `Chairs`, `Chaise Lounges`) |
| `product_category_ar` | String | No | Trimmed original Arabic category label |
| `product_subcategory` | String | No | Normalized product sub-type (merged trailing-space duplicates like `دورين` / `دورين `) |
| `metal_color` | String | No | Normalized metal finish (`Black`, `White`, `Gray`, `Blue`, `Purple`, `Pink`, `Multicolor`, `Gold`, `Burgundy`, `Unspecified`) |
| `selling_price_egp` | Float | No | Recorded selling price in Egyptian Pounds (EGP) |
| `payment_method` | String | No | Normalized payment type (`Prepaid`, `Cash on Delivery`, `Company Account`, `Unspecified`) |
| `order_date` | Date (ISO) | Yes | Order placement date (`YYYY-MM-DD`); 119/120 populated |
| `order_month` | String | No | Year-month bucket (`YYYY-MM` or `Unknown`) |
| `expected_delivery_date` | Date (ISO) | Yes | Promised delivery date (`YYYY-MM-DD`); 115/120 populated |
| `actual_delivery_date` | Date (ISO) | Yes | Confirmed delivery date (`YYYY-MM-DD`); 95/120 populated |
| `expected_delivery_days` | Integer | Yes | `expected_delivery_date - order_date` in days |
| `actual_delivery_days` | Integer | Yes | `actual_delivery_date - order_date` in days |
| `delivery_delay_days` | Integer | Yes | `actual_delivery_days - expected_delivery_days` for `Delivered` orders (`<= 0` on time, `> 0` late) |
| `order_status` | String | No | `Delivered` (96), `Failed Delivery` (23), or `Returned` (1) |
| `order_status_ar` | String | No | Trimmed Arabic status (`تم التسليم`, `فشل التسليم`, `مرتجع`) |
| `workbook_on_time_flag` | Integer | No | Original Excel `on time` column (`1` = 44 rows, `0` = 76 rows) preserved for audit reconciliation |
| `delivered_on_time_flag` | Integer | Yes | Dynamic flag (`1` if `delivery_delay_days <= 0`, `0` if late, blank if non-delivered or missing dates) |
| `realized_revenue_egp` | Float | No | Equals `selling_price_egp` when `order_status == 'Delivered'`, else `0.00` |

## 2. Canonical Arabic → English Mapping Summary

- **Order Status:** `تم التسليم` → `Delivered` · `فشل التسليم` → `Failed Delivery` · `مرتجع` → `Returned`
- **Customer Segment:** `افراد` → `Individual` · `شركات` → `Company`
- **Payment Method:** `مسبق الدفع`, `مسبق الدفع `, `مسبق` → `Prepaid` · `كاش` → `Cash on Delivery` · `حساب شركه` → `Company Account` · `0` → `Unspecified`
- **Metal Color:** `اسود ` → `Black` · `ابيض` → `White` · `الوان` & `ملون` → `Multicolor`
