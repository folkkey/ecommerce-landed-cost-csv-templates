#!/usr/bin/env python3
"""
Zero-dependency Python 3 validator for cross-border e-commerce catalog CSVs
(Shopify, WooCommerce, Etsy, Amazon FBA, Excel Formula sheets, and DutyMeter).

Checks required/recommended headers (SKU, Price, COGS, HS Code, Origin) and
row-level data integrity before running 2026-2027 tariff & DDP simulations.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

SKU_ALIASES = ("sku", "variant_sku", "product_sku", "item_sku")
PRICE_ALIASES = (
    "item_price",
    "price",
    "unit_price",
    "variant_price",
    "regular_price",
    "sale_price",
)
COGS_ALIASES = (
    "unit_cogs",
    "cogs",
    "cost_per_item",
    "unit_cost",
    "meta_cogs_total_value",
    "purchase_cost",
)
HS_ALIASES = (
    "hs_code",
    "hs",
    "hs_harmonized_system_code",
    "harmonized_system_code",
    "tariff_code",
    "meta_hs_code",
)
ORIGIN_ALIASES = (
    "origin_country",
    "origin",
    "country_region_of_origin",
    "country_of_origin",
    "coo",
    "made_in",
    "meta_country_of_origin",
)

ISO2_RE = re.compile(r"^[A-Z]{2}$")
HS_DIGITS_RE = re.compile(r"^\d{4,10}$")


def normalize_header(raw: str) -> str:
    cleaned = raw.lstrip("\ufeff").strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned)
    return cleaned.strip("_")


def detect_platform(headers: Sequence[str]) -> str:
    hset = set(headers)
    if "variant_sku" in hset or "variant_price" in hset or "hs_harmonized_system_code" in hset:
        return "shopify"
    if "regular_price" in hset or ("categories" in hset and "name" in hset):
        return "woocommerce"
    if "currency_code" in hset and "price" in hset and "title" in hset:
        return "etsy"
    if "asin" in hset and "sku" in hset:
        return "amazon_fba"
    if "customs_value" in hset and "total_landed_cost" in hset:
        return "excel_formulas"
    return "generic"


def find_column(col_index: Dict[str, int], aliases: Sequence[str]) -> Optional[Tuple[str, int]]:
    for alias in aliases:
        if alias in col_index:
            return alias, col_index[alias]
    return None


def parse_number(raw: str) -> Optional[float]:
    val = raw.strip()
    if not val:
        return None
    if val.startswith("="):
        return None  # Excel formula cell
    cleaned = re.sub(r"[$€£¥,\s]", "", val)
    try:
        return float(cleaned)
    except ValueError:
        return float("nan")


def validate_csv(path: Path, strict: bool = False) -> Dict[str, object]:
    errors: List[str] = []
    warnings: List[str] = []

    if not path.exists():
        return {
            "file": str(path),
            "platform": "unknown",
            "rows": 0,
            "errors": [f"File not found: {path}"],
            "warnings": [],
            "ok": False,
        }

    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = list(csv.reader(fh))

    if len(reader) < 2:
        return {
            "file": str(path),
            "platform": "unknown",
            "rows": 0,
            "errors": ["CSV must contain a header row and at least one data row."],
            "warnings": [],
            "ok": False,
        }

    raw_headers = reader[0]
    norm_headers = [normalize_header(h) for h in raw_headers]
    col_index: Dict[str, int] = {}
    for idx, name in enumerate(norm_headers):
        if name and name not in col_index:
            col_index[name] = idx

    platform = detect_platform(norm_headers)

    sku_col = find_column(col_index, SKU_ALIASES)
    price_col = find_column(col_index, PRICE_ALIASES)
    cogs_col = find_column(col_index, COGS_ALIASES)
    hs_col = find_column(col_index, HS_ALIASES)
    origin_col = find_column(col_index, ORIGIN_ALIASES)

    if sku_col is None:
        errors.append(f"Missing required SKU header (expected one of: {', '.join(SKU_ALIASES)}).")
    if price_col is None:
        errors.append(f"Missing required Price header (expected one of: {', '.join(PRICE_ALIASES)}).")
    if cogs_col is None:
        warnings.append("Missing COGS header (profit & DDP margin simulation requires unit COGS).")
    if hs_col is None:
        warnings.append("Missing HS Code header (tariffs will fall back to product category inference).")
    if origin_col is None:
        warnings.append("Missing Origin Country header (tariffs will fall back to default origin).")

    seen_skus: Dict[str, int] = {}
    data_rows = 0
    missing_cogs = 0
    missing_hs = 0
    missing_origin = 0

    for row_num, row in enumerate(reader[1:], start=2):
        if not any(cell.strip() for cell in row):
            continue
        data_rows += 1

        def get_cell(col: Optional[Tuple[str, int]]) -> str:
            if col is None:
                return ""
            idx = col[1]
            return row[idx].strip() if idx < len(row) else ""

        sku = get_cell(sku_col)
        price_raw = get_cell(price_col)
        cogs_raw = get_cell(cogs_col)
        hs_raw = get_cell(hs_col)
        origin_raw = get_cell(origin_col)

        if sku_col is not None:
            if not sku:
                errors.append(f"Row {row_num}: blank SKU.")
            elif sku in seen_skus:
                warnings.append(f"Row {row_num}: duplicate SKU '{sku}' (first seen on row {seen_skus[sku]}).")
            else:
                seen_skus[sku] = row_num

        if price_col is not None:
            price = parse_number(price_raw)
            if price is None:
                errors.append(f"Row {row_num} ({sku or 'no-sku'}): blank item price.")
            elif price != price or price <= 0:
                errors.append(f"Row {row_num} ({sku or 'no-sku'}): invalid price '{price_raw}' (must be > 0).")

        if cogs_col is not None:
            if not cogs_raw:
                missing_cogs += 1
            else:
                cogs = parse_number(cogs_raw)
                if cogs is not None and (cogs != cogs or cogs < 0):
                    errors.append(f"Row {row_num} ({sku or 'no-sku'}): invalid COGS '{cogs_raw}'.")

        if hs_col is not None:
            if not hs_raw:
                missing_hs += 1
            else:
                digits = re.sub(r"[^0-9]", "", hs_raw)
                if not HS_DIGITS_RE.match(digits):
                    errors.append(
                        f"Row {row_num} ({sku or 'no-sku'}): invalid HS code '{hs_raw}' (expected 4-10 digits)."
                    )

        if origin_col is not None:
            if not origin_raw:
                missing_origin += 1
            else:
                code = origin_raw.upper()
                if len(code) == 2 and not ISO2_RE.match(code):
                    errors.append(f"Row {row_num} ({sku or 'no-sku'}): invalid ISO-2 origin '{origin_raw}'.")
                elif len(code) != 2:
                    warnings.append(
                        f"Row {row_num} ({sku or 'no-sku'}): non-ISO-2 origin '{origin_raw}' (prefer 2-letter code like CN, VN, US, DE)."
                    )

    if missing_cogs:
        warnings.append(f"{missing_cogs} row(s) have blank COGS cells.")
    if missing_hs:
        warnings.append(f"{missing_hs} row(s) have blank HS Code cells.")
    if missing_origin:
        warnings.append(f"{missing_origin} row(s) have blank Origin Country cells.")

    ok = len(errors) == 0 and (not strict or len(warnings) == 0)
    return {
        "file": str(path),
        "platform": platform,
        "rows": data_rows,
        "columns": {
            "sku": sku_col[0] if sku_col else None,
            "price": price_col[0] if price_col else None,
            "cogs": cogs_col[0] if cogs_col else None,
            "hs_code": hs_col[0] if hs_col else None,
            "origin": origin_col[0] if origin_col else None,
        },
        "errors": errors,
        "warnings": warnings,
        "ok": ok,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate Shopify, WooCommerce, Etsy, Amazon FBA, and Excel landed-cost CSV files."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="One or more CSV file paths or directories containing .csv files.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings (missing COGS/HS/Origin or duplicate SKUs) as validation failures.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output machine-readable JSON report.",
    )
    args = parser.parse_args(argv)

    csv_files: List[Path] = []
    for raw_p in args.paths:
        p = Path(raw_p)
        if p.is_dir():
            csv_files.extend(sorted(p.glob("*.csv")))
        else:
            csv_files.append(p)

    if not csv_files:
        print("No CSV files found.", file=sys.stderr)
        return 1

    results = [validate_csv(f, strict=args.strict) for f in csv_files]
    all_ok = all(r["ok"] for r in results)

    if args.as_json:
        print(json.dumps({"ok": all_ok, "results": results}, indent=2))
    else:
        for r in results:
            badge = "PASS" if r["ok"] else "FAIL"
            print(
                f"[{badge}] {r['file']}  (platform={r['platform']}, rows={r['rows']}, "
                f"errors={len(r['errors'])}, warnings={len(r['warnings'])})"
            )
            for err in r["errors"]:
                print(f"  ERROR: {err}")
            for warn in r["warnings"]:
                print(f"  WARN:  {warn}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
