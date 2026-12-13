# 2026–2027 E-Commerce Landed Cost CSV Templates & Validator

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Download Hub](https://img.shields.io/badge/Download%20Hub-GitHub%20Pages-1d4ed8.svg)](https://folkkey.github.io/ecommerce-landed-cost-csv-templates/)
[![Powered by DutyMeter](https://dutymeter.com/badges/dutymeter-powered.svg)](https://dutymeter.com/)

Ready-to-use, UTF-8 **2026–2027 landed cost CSV templates** for **Shopify, WooCommerce, Etsy, Amazon FBA, and Microsoft Excel / Google Sheets**, paired with a **zero-dependency Python 3 catalog validator** (`scripts/validate_catalog_csv.py`).

👉 **Interactive Download Hub:** https://folkkey.github.io/ecommerce-landed-cost-csv-templates/  
👉 **Run 100% Browser-Local Bulk Tariff Simulator (0 Server COGS Upload):** https://dutymeter.com/bulk-csv/

---

## Included Templates

| Template | Platform / Use Case | Key Columns Included |
| --- | --- | --- |
| [`templates/shopify-products-2026.csv`](templates/shopify-products-2026.csv) | Shopify Admin `products_export.csv` | `Handle`, `Title`, `Variant SKU`, `Variant Price`, `Cost per item`, `HS (Harmonized System) code`, `Country/Region of origin` |
| [`templates/woocommerce-products-2026.csv`](templates/woocommerce-products-2026.csv) | WooCommerce Product Importer/Exporter | `SKU`, `Name`, `Regular price`, `Sale price`, `Categories`, `Meta: _cogs_total_value`, `Meta: _hs_code`, `Meta: _country_of_origin` |
| [`templates/etsy-listings-2026.csv`](templates/etsy-listings-2026.csv) | Etsy Listings Export + Customs Fields | `TITLE`, `PRICE`, `CURRENCY_CODE`, `TAGS`, `MATERIALS`, `SKU`, `HS_CODE`, `COUNTRY_OF_ORIGIN`, `UNIT_COGS` |
| [`templates/amazon-fba-batch-2026.csv`](templates/amazon-fba-batch-2026.csv) | Amazon FBA Multi-Corridor Batch | `sku`, `asin`, `origin_country`, `dest_country`, `hs_code`, `category_id`, `item_price`, `unit_cogs`, `shipping_cost`, `extra_tariff_rate`, `incoterm`, `target_margin_pct` |
| [`templates/excel-landed-cost-formulas.csv`](templates/excel-landed-cost-formulas.csv) | Excel / Google Sheets / Numbers | Live `=ROUND()` & `=IF()` formulas for Customs Value, Duty, MPF/UHF Border Fee, Import VAT/JCT/GST, Total Landed Cost, Net Profit & DDP Margin % |

---

## Zero-Dependency Python 3 Catalog Validator

Before running bulk 2026–2027 customs & DDP simulations (US Section 321 repeal + $2.62 MPF, EU €3 flat duty per HS line + €2 UHF IOSS, UK £135 threshold, Japan 60% rule), validate your exported CSV locally to catch missing SKU/Price/COGS/HS/Origin headers, invalid ISO-2 origin codes, malformed HS codes, or duplicate SKUs:

```bash
# Validate all bundled templates (strict mode)
python3 scripts/validate_catalog_csv.py templates/ --strict

# Validate your own store export with JSON output
python3 scripts/validate_catalog_csv.py ~/Downloads/products_export.csv --json
```

**Requirements:** Python 3.8+ standard library only (`csv`, `re`, `json`, `argparse`, `pathlib`) — zero third-party packages.

---

## Run Bulk 2026–2027 Landed Cost Simulation Privately (+ CI/CD GitHub Action)

All templates in this repository drop directly into **DutyMeter Bulk CSV Simulator** without reformatting:

- **Browser-Local Bulk CSV Simulator (Up to 10,000 SKUs, 0 bytes uploaded — `$9.00` Lifetime Founder First-15 Pass with code `FOUNDER9`):** https://dutymeter.com/bulk-csv/ · [Pricing & `FOUNDER9` Offer](https://dutymeter.com/pricing/)
- **GitHub Action — CI/CD Catalog Tariff & DDP Margin Audit (`dutymeter-tariff-audit-action`):** https://github.com/folkkey/dutymeter-tariff-audit-action
- **Remote Streamable-HTTP MCP Server (`https://api.novaerp.vn/mcp/dutymeter`):** https://folkkey.github.io/dutymeter-mcp/ · [Glama MCP Connector](https://glama.ai/mcp/connectors/io.github.folkkey/dutymeter-mcp)
- **Landed Cost Spreadsheet Guide & Formula Reference:** https://dutymeter.com/templates/landed-cost-spreadsheet/
- **Watches & Fine Jewelry Import Duty Calculator (HS 7113 / 9101 / 9102):** https://dutymeter.com/watches-jewelry-import-duty-calculator/
- **Localized Commercial Invoice & Japan Luxury Calculators:**
  - 🇩🇪 **Handelsrechnung Generator (Zoll & IOSS 2026):** https://dutymeter.com/de/handelsrechnung-generator/
  - 🇯🇵 **インボイス作成ツール (Commercial Invoice Generator JP):** https://dutymeter.com/ja/commercial-invoice-generator/
  - 🇯🇵 **スニーカー・革靴 個人輸入 関税計算機 (HS 6403/6404 Quota & 60% Rule):** https://dutymeter.com/ja/sneakers-leather-shoes-import-duty-calculator/
  - 🇯🇵 **ブランドバッグ・高級時計 関税・消費税計算機:** https://dutymeter.com/ja/brand-bag-watch-import-duty-calculator/
- **HS Code Product & Chapter Finder (340+ SKUs, Fill Missing HS Codes Fast):** https://dutymeter.com/hs-code-chapter-finder/
- **Tariff Repricing & Margin Recovery Calculator (DDP Retail & CPA Math):** https://dutymeter.com/tariff-repricing-margin-calculator/
- **Global 32-Market De Minimis Thresholds Matrix (2026 Rules):** https://dutymeter.com/de-minimis-thresholds-2026/

> **Privacy & Disclaimer:** Your supplier COGS stay 100% on your local machine when using `scripts/validate_catalog_csv.py` or DutyMeter's browser-RAM simulator. Tariff rates and formulas are non-binding 2026–2027 planning estimates; final assessments are determined by destination customs authorities.

## License

MIT — see [LICENSE](LICENSE).
