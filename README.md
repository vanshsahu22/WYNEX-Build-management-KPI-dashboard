# Task 03 — Build Management KPI Dashboard

**Data Analyst Internship | SWYNEX Technologies (Curriculum V2)**

![Task 03 Management KPI Dashboard Preview](evidence/task03-dashboard-screenshot.png)

## 1. Project Overview
This repository delivers an interactive **Management KPI Dashboard**, an Excel dashboard workbook, completed filter validation workbooks, a reproducible Python pipeline, and row-level reconciliation evidence built on the supplied fictional retail profitability dataset (`data/retail-sales-raw.csv`).

All dashboard metrics reconcile directly to **Task 02** totals (`₹699,180.00` net sales, `₹244,662.88` gross profit, `34.99%` gross margin, and `8.07%` return rate across `483` valid cleaned transactions out of `525` raw rows).

## 2. Repository Structure
```text
swynex-task03-management-kpi-dashboard/
├── index.html                           # GitHub Pages entry redirect -> dashboard
├── management-kpi-dashboard.html        # Offline interactive HTML/SVG dashboard
├── management-kpi-dashboard.xlsx        # Interactive Excel KPI dashboard workbook
├── dashboard-validation.xlsx            # Filter & Task 02 validation workbook
├── build_management_dashboard.py        # Data cleaning, KPI & T01-T06 test pipeline
├── build_excel_workbooks.py             # Generates both Excel workbooks
├── build_html_dashboard.py              # Builds offline HTML dashboard
├── generate_summary_pdf.py              # Generates 1-page PDF & PNG summary
├── requirements.txt                     # Python dependencies
├── .gitignore                           # Python, OS & Excel temp exclusions
├── README.md                            # Project documentation
├── data/
│   ├── retail-sales-raw.csv             # Supplied 525-row synthetic practice input
│   ├── data-dictionary.csv              # Field definitions
│   └── validation-template.csv          # Test-case template
├── outputs/
│   ├── kpi-transaction-detail.csv       # 483 cleaned valid transactions
│   ├── quarantined-records.csv          # 17 quarantined rows with reasons
│   ├── reconciliation-log.csv           # Row-level audit (525 = 483 + 17 + 25)
│   ├── validation-results.csv           # Executed T01-T06 validation log
│   ├── monthly-kpis.csv                 # Monthly KPI summary
│   ├── region-kpis.csv                  # Regional KPI summary
│   ├── category-kpis.csv                # Category KPI summary
│   ├── month-region-kpis.csv            # Month × Region KPIs
│   ├── month-category-kpis.csv          # Month × Category KPIs
│   ├── month-region-category-kpis.csv   # Month × Region × Category KPIs
│   └── dashboard-data.json              # JSON payload powering HTML dashboard
└── evidence/
    ├── task03-dashboard-screenshot.png  # Summary dashboard image
    └── Task03_Dashboard_Result_Summary.pdf # 1-page visual executive summary
```

## 3. Deliverables Overview
| File | Description |
| :--- | :--- |
| `management-kpi-dashboard.html` | Interactive, offline browser dashboard (zero external CDNs) with Month, Region, and Category filters, Reset Filters button, Test No-Data & Zero-Sales buttons, 4 KPI cards, SVG charts, reconciliation badge, validation log tab, and filtered CSV export. |
| `management-kpi-dashboard.xlsx` | Interactive Excel dashboard workbook with dropdown filters (`Dashboard!C5`, `F5`, `I5`), dynamic `SUMIFS`/`COUNTIFS`/`IFERROR` KPI cards, no-data status banner, 3 native Excel charts, plus `Calc_Engine`, `Raw_Data`, `Cleaned_Data`, `Quarantined_Data`, `Reconciliation`, `Validation`, and `Data_Dictionary` tabs. |
| `dashboard-validation.xlsx` | Completed upload template preserving `All` and `North` rows, expanded to validate all regions, all months, subset combinations, zero-sales edge case, natural no-data slice, out-of-range empty filter, and post-reset baseline using live Excel formulas. |
| `build_management_dashboard.py` | Reproducible Python pipeline that cleans `retail-sales-raw.csv`, computes KPI tables, verifies Task 02 benchmarks, and runs validation tests T01–T06 programmatically. |
| `outputs/validation-results.csv` | Executed test log recording Expected, Observed, PASS/FAIL, and Evidence for T01–T06. |
| `outputs/reconciliation-log.csv` | Full row-level audit trail (`525 = 483 + 17 + 25`). |
| `evidence/Task03_Dashboard_Result_Summary.pdf` | 1-page visual executive summary and dashboard snapshot for review and presentation. |

## 4. Workflow (Original → Cleaned → Dashboard)
1. **Deduplication (Task 01 rule):** Remove exact full-row duplicates, retaining the first copy (`25` removed; `500` remain).
2. **Quarantine (Task 01 + 02 rules):** Exclude rows failing strict `YYYY-MM-DD` date parsing (`10`), rows with null `unit_price` (`8`, with `1` overlap counted once), or non-positive `quantity <= 0` (`0` in raw input; tested synthetically in T03). Total quarantined: `17`.
3. **Standardization:** Trim whitespace and normalize category casing (`home `, `electronics `, `office `, `accessories ` → `Home`, `Electronics`, `Office`, `Accessories`). Preserve `order_id` as text.
4. **KPI Derivation:**
   - Returned rows (`returned = 1`) are kept in both numerator and denominator of Return Rate, and excluded from Net Sales and COGS (`0.00`).
   - Non-returned rows (`returned = 0`): `net_sales = quantity × unit_price`, `cost_for_net_sales = quantity × unit_cost`, `gross_profit = net_sales − cost_for_net_sales`.
   - `gross_margin_pct = gross_profit / net_sales` (reported as `N/A` when `net_sales = 0`).
   - `return_rate = returned_transactions / transaction_count` (reported as `N/A` when `transaction_count = 0`).
5. **Dashboard Layer:** Interactive slicers for **Month** (`2026-01` to `2026-05`, plus `2026-06` out-of-range test), **Region** (`East`, `North`, `South`, `West`), and **Category** (`Accessories`, `Electronics`, `Home`, `Office`), displaying units (`₹`, `%`, transaction count), currency convention, and dynamic date range (`2026-01-01 to 2026-05-30` unfiltered).

## 5. Reconciliation to Task 02
| Metric | Task 02 Expected | Task 03 Actual | Difference | Status |
| :--- | ---: | ---: | ---: | :---: |
| Raw input rows | 525 | 525 | 0 | PASS |
| Exact duplicate copies removed | 25 | 25 | 0 | PASS |
| Quarantined rows | 17 | 17 | 0 | PASS |
| Valid cleaned rows | 483 | 483 | 0 | PASS |
| Returned valid transactions | 39 | 39 | 0 | PASS |
| Net sales (₹) | ₹699,180.00 | ₹699,180.00 | ₹0.00 | PASS |
| Cost for net sales (₹) | ₹454,517.12 | ₹454,517.12 | ₹0.00 | PASS |
| Gross profit (₹) | ₹244,662.88 | ₹244,662.88 | ₹0.00 | PASS |
| Gross margin (%) | 34.99% | 34.99% | 0.00% | PASS |
| Return rate (%) | 8.07% | 8.07% | 0.00% | PASS |

**Row Reconciliation Check:** `483 valid + 17 quarantined + 25 duplicates = 525 original rows`.

## 6. Key Dashboard Insights (Unfiltered, Jan–May 2026)
- **Peak Revenue Month:** `2026-03` led net sales at `₹150,400.00` (lowest: `2026-01` at `₹122,380.00`).
- **Peak Margin Month:** `2026-02` delivered the highest gross margin (`37.13%`), while `2026-05` recorded the lowest return rate (`3.96%`).
- **Top Category:** `Home` led both net sales (`₹190,450.00`) and gross margin (`36.02%`); `Office` had the lowest margin (`33.91%`).
- **Top Region:** `West` led net sales (`₹195,320.00`, `34.54%` margin, `6.54%` return rate), while `North` achieved the highest regional gross margin (`36.17%`).

## 7. Validation Summary (T01–T06)
| Test ID | Scenario | Status | Key Observed Result |
| :--- | :--- | :---: | :--- |
| T01 | Normal input & Task 02 benchmark | PASS | 525 reconciled; ₹699,180.00 net sales, ₹244,662.88 GP, 34.99% GM, 8.07% RR |
| T02 | Empty input & natural no-data slice | PASS | Empty DataFrame & `2026-05 + West + Office` return 0 rows, GM=`N/A`, RR=`N/A`, zero errors |
| T03 | Constraint violation (`quantity <= 0`) | PASS | Synthetic rows (`SYN-0001` qty=0, `SYN-0002` qty=-3) quarantined; valid stays 483 / ₹699,180.00 |
| T04 | Manual subset filter reconciliation | PASS | `North` = ₹177,930.00 (126 tx, 36.17% GM); `2026-03 + North` = ₹57,480.00 / ₹18,981.36 GP |
| T05 | Zero net sales edge case | PASS | `2026-02 + East + Accessories`: 2/2 returned, ₹0.00 net sales, GM=`N/A`, RR=`100.00%` |
| T06 | Reset filters baseline check | PASS | Resetting to `All / All / All` restores 483 rows, ₹699,180.00 net sales, ₹244,662.88 GP |

Full test evidence is stored in `outputs/validation-results.csv` and `dashboard-validation.xlsx`.

## 8. Tools, Assumptions & Limitations
- **Tools:** Python 3 (`pandas`, `numpy`, `openpyxl`, `matplotlib`), HTML5/CSS3/Vanilla JS (offline SVG charts), Microsoft Excel / spreadsheet formulas.
- **Currency convention:** Values are displayed in Indian Rupees (`₹`) for readability following Task 02; the supplied CSV does not specify an ISO currency code.
- **Synthetic practice data:** All records are fictional practice data containing no customer PII, real accounts, credentials, or production systems.
- **Deduplication rule:** Only exact full-row duplicates are dropped; matching `order_id` alone would not remove distinct records (valid cleaned rows have 0 duplicate `order_id`s).
- **Excel recalculation:** `management-kpi-dashboard.xlsx` and `dashboard-validation.xlsx` set `fullCalcOnLoad=True` so all formulas evaluate automatically when opened in Excel or LibreOffice Calc.

## 9. How to Reproduce
```bash
pip install -r requirements.txt
python build_management_dashboard.py
python build_excel_workbooks.py
python build_html_dashboard.py
python generate_summary_pdf.py
```

Open `management-kpi-dashboard.html` in any web browser (offline), enable **GitHub Pages** (`Settings → Pages → main / root`) to host the live interactive dashboard via `index.html`, or open `management-kpi-dashboard.xlsx` in Excel / LibreOffice Calc to interact with the dropdown filters and inspect live formulas.
