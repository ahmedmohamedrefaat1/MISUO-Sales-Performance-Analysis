"""Reproducible ETL, bilingual normalization, and PII anonymization for MISUO sales data."""

from __future__ import annotations

import csv
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.xlsx_reader import excel_serial_to_iso, read_sheet_rows

CUSTOMER_TYPE_MAP = {
    "افراد": "Individual",
    "شركات": "Company",
}

GOVERNORATE_MAP = {
    "القاهره": "Cairo",
    "الجيزه": "Giza",
    "غير محدد": "Unspecified",
    "القليوبية": "Qalyubia",
    "السويس": "Suez",
    "الإسكندرية": "Alexandria",
    "البحر الأحمر": "Red Sea",
    "مطروح": "Matrouh",
    "أسيوط": "Assiut",
}

PLATFORM_MAP = {
    "هومزمارت": "Homezmart",
    "شيك هومز": "Chic Homes",
    "اوسكار ريتن": "Oscar Riten",
    "تاكى": "Taki",
    "السويس": "Suez Direct",
    "فيس بوك": "Facebook",
    "منزلى": "Manzeli",
    "كيمت": "Kemet",
}

CATEGORY_MAP = {
    "سرير": "Beds",
    "كنبة": "Sofas",
    "ترابيزه": "Tables",
    "ركنة": "Sectionals",
    "كرسى": "Chairs",
    "شيزلونج": "Chaise Lounges",
}

SUBCATEGORY_MAP = {
    "دورين": "Bunk Bed",
    "فردى": "Single Bed",
    "4×1": "4-in-1 Convertible",
    "منطبق": "Folding Bed",
    "2 ميكانزم": "Dual-Mechanism Table",
    "رف سحاب": "Sliding-Shelf Bed",
    "ثلاثه ادوار": "Triple Bunk Bed",
    "بمكتبة": "Bed with Bookshelf",
    "سحارة": "Storage Bed",
    "فنيسيا": "Venice Model",
    "t1": "T1 Model",
    "ركنة بسرير": "Sofa Bed Sectional",
}

METAL_COLOR_MAP = {
    "اسود": "Black",
    "ابيض": "White",
    "رمادى": "Gray",
    "ازرق": "Blue",
    "بنفسجى": "Purple",
    "بينك": "Pink",
    "الوان": "Multicolor",
    "ملون": "Multicolor",
    "دهبي": "Gold",
    "نبيتى": "Burgundy",
}

PAYMENT_MAP = {
    "مسبق الدفع": "Prepaid",
    "مسبق": "Prepaid",
    "كاش": "Cash on Delivery",
    "حساب شركه": "Company Account",
    "0": "Unspecified",
}

STATUS_MAP = {
    "تم التسليم": "Delivered",
    "فشل التسليم": "Failed Delivery",
    "مرتجع": "Returned",
}

CLEAN_COLUMNS = [
    "record_id",
    "operation_id",
    "order_id",
    "customer_id",
    "customer_segment",
    "governorate",
    "governorate_ar",
    "sales_platform",
    "sales_platform_ar",
    "product_category",
    "product_category_ar",
    "product_subcategory",
    "metal_color",
    "selling_price_egp",
    "payment_method",
    "order_date",
    "order_month",
    "expected_delivery_date",
    "actual_delivery_date",
    "expected_delivery_days",
    "actual_delivery_days",
    "delivery_delay_days",
    "order_status",
    "order_status_ar",
    "workbook_on_time_flag",
    "delivered_on_time_flag",
    "realized_revenue_egp",
]


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _anonymize_customer(raw_name: str, row_num: int) -> str:
    """Create a deterministic, irreversible pseudonymized customer token (no PII)."""
    key = raw_name.strip().lower() if raw_name and raw_name.strip() else f"row-{row_num}"
    digest = hashlib.sha256(f"misuo-anon-v1::{key}".encode("utf-8")).hexdigest()[:8].upper()
    return f"CUST-{digest}"


def _parse_float(value: Any) -> Optional[float]:
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _date_diff_days(start_iso: Optional[str], end_iso: Optional[str]) -> Optional[int]:
    if not start_iso or not end_iso:
        return None
    d1 = datetime.strptime(start_iso, "%Y-%m-%d")
    d2 = datetime.strptime(end_iso, "%Y-%m-%d")
    return (d2 - d1).days


def extract_and_clean(
    analysis_workbook: str | Path,
    raw_workbook: Optional[str | Path] = None,
) -> Dict[str, Any]:
    """Extract analyzed sales records, normalize fields, anonymize PII, and audit quality."""
    analysis_rows = read_sheet_rows(analysis_workbook, "البيانات", max_row=125)

    raw_record_count: Optional[int] = None
    if raw_workbook and Path(raw_workbook).exists():
        raw_rows = read_sheet_rows(raw_workbook, "البيانات", max_row=200)
        raw_record_count = sum(1 for rnum in raw_rows if rnum > 1)

    cleaned_records: List[Dict[str, Any]] = []
    quality_counters = {
        "whitespace_trimmed_fields": 0,
        "missing_operation_id": 0,
        "missing_order_id": 0,
        "missing_order_date": 0,
        "missing_expected_date": 0,
        "delivered_missing_actual_date": 0,
        "missing_metal_color": 0,
        "unspecified_governorate": 0,
        "unspecified_payment_method": 0,
    }

    for idx, rnum in enumerate(range(2, 122), start=1):
        row = analysis_rows.get(rnum, {})

        # Track whitespace issues cleaned
        for col in ("D", "F", "G", "H", "I", "L", "P", "W"):
            raw_v = row.get(col)
            if isinstance(raw_v, str) and raw_v != raw_v.strip():
                quality_counters["whitespace_trimmed_fields"] += 1

        op_id = _clean_text(row.get("A"))
        order_id = _clean_text(row.get("B"))
        if not op_id:
            quality_counters["missing_operation_id"] += 1
        if not order_id:
            quality_counters["missing_order_id"] += 1

        cust_type_ar = _clean_text(row.get("D"))
        gov_ar = _clean_text(row.get("F"))
        plat_ar = _clean_text(row.get("G"))
        cat_ar = _clean_text(row.get("H"))
        subcat_ar = _clean_text(row.get("I"))
        color_ar = _clean_text(row.get("L"))
        pay_ar = _clean_text(row.get("P"))
        status_ar = _clean_text(row.get("W"))

        customer_segment = CUSTOMER_TYPE_MAP.get(cust_type_ar, cust_type_ar or "Unspecified")
        governorate = GOVERNORATE_MAP.get(gov_ar, gov_ar or "Unspecified")
        platform = PLATFORM_MAP.get(plat_ar, plat_ar or "Other")
        category = CATEGORY_MAP.get(cat_ar, cat_ar or "Other")
        subcategory = SUBCATEGORY_MAP.get(subcat_ar, subcat_ar or "Unspecified")
        metal_color = METAL_COLOR_MAP.get(color_ar, color_ar or "Unspecified")
        payment_method = PAYMENT_MAP.get(pay_ar, pay_ar or "Unspecified")
        order_status = STATUS_MAP.get(status_ar, status_ar or "Unknown")

        if governorate == "Unspecified":
            quality_counters["unspecified_governorate"] += 1
        if metal_color == "Unspecified":
            quality_counters["missing_metal_color"] += 1
        if payment_method == "Unspecified":
            quality_counters["unspecified_payment_method"] += 1

        price = round(_parse_float(row.get("O")) or 0.0, 2)
        order_date = excel_serial_to_iso(row.get("S"))
        expected_date = excel_serial_to_iso(row.get("T"))
        actual_date = excel_serial_to_iso(row.get("U"))

        if not order_date:
            quality_counters["missing_order_date"] += 1
        if not expected_date:
            quality_counters["missing_expected_date"] += 1
        if order_status == "Delivered" and not actual_date:
            quality_counters["delivered_missing_actual_date"] += 1

        exp_days = _date_diff_days(order_date, expected_date)
        act_days = _date_diff_days(order_date, actual_date) if actual_date else None
        delay_days = (
            (act_days - exp_days)
            if (act_days is not None and exp_days is not None and order_status == "Delivered")
            else None
        )

        wb_on_time = int(float(row.get("X", 0))) if row.get("X") is not None else 0
        delivered_on_time: Optional[int] = None
        if order_status == "Delivered" and delay_days is not None:
            delivered_on_time = 1 if delay_days <= 0 else 0

        realized_revenue = price if order_status == "Delivered" else 0.0

        cleaned_records.append(
            {
                "record_id": idx,
                "operation_id": op_id or None,
                "order_id": order_id or None,
                "customer_id": _anonymize_customer(_clean_text(row.get("C")), rnum),
                "customer_segment": customer_segment,
                "governorate": governorate,
                "governorate_ar": gov_ar,
                "sales_platform": platform,
                "sales_platform_ar": plat_ar,
                "product_category": category,
                "product_category_ar": cat_ar,
                "product_subcategory": subcategory,
                "metal_color": metal_color,
                "selling_price_egp": price,
                "payment_method": payment_method,
                "order_date": order_date,
                "order_month": order_date[:7] if order_date else "Unknown",
                "expected_delivery_date": expected_date,
                "actual_delivery_date": actual_date,
                "expected_delivery_days": exp_days,
                "actual_delivery_days": act_days,
                "delivery_delay_days": delay_days,
                "order_status": order_status,
                "order_status_ar": status_ar,
                "workbook_on_time_flag": wb_on_time,
                "delivered_on_time_flag": delivered_on_time,
                "realized_revenue_egp": realized_revenue,
            }
        )

    return {
        "raw_record_count": raw_record_count,
        "analyzed_record_count": len(cleaned_records),
        "quality_audit": quality_counters,
        "records": cleaned_records,
    }


def write_clean_csv(records: List[Dict[str, Any]], output_path: str | Path) -> Path:
    """Export anonymized, normalized sales records to UTF-8 CSV."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CLEAN_COLUMNS)
        writer.writeheader()
        for rec in records:
            writer.writerow({k: ("" if rec.get(k) is None else rec.get(k)) for k in CLEAN_COLUMNS})
    return out
