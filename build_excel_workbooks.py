from pathlib import Path
import pandas as pd
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import CellIsRule, FormulaRule

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "outputs"
DATA_DIR = BASE_DIR / "data"

raw_df = pd.read_csv(DATA_DIR / "retail-sales-raw.csv", dtype={"order_id": "string"})
clean_df = pd.read_csv(OUT_DIR / "kpi-transaction-detail.csv", dtype={"order_id": "string"})
quar_df = pd.read_csv(OUT_DIR / "quarantined-records.csv", dtype={"order_id": "string"})
recon_df = pd.read_csv(OUT_DIR / "reconciliation-log.csv")
val_df = pd.read_csv(OUT_DIR / "validation-results.csv")
dd_df = pd.read_csv(DATA_DIR / "data-dictionary.csv")

# Palette
NAVY = "0F172A"
BLUE = "1D4ED8"
BLUE_LIGHT = "DBEAFE"
TEAL = "0D9488"
SLATE_BG = "F8FAFC"
CARD_BG = "FFFFFF"
BORDER_CLR = "CBD5E1"
GREEN_BG = "DCFCE7"
GREEN_TXT = "166534"
AMBER_BG = "FEF3C7"
AMBER_TXT = "92400E"
RED_BG = "FEE2E2"
RED_TXT = "991B1B"
SUB_TXT = "475569"

thin_side = Side(border_style="thin", color=BORDER_CLR)
med_blue = Side(border_style="medium", color=BLUE)
med_teal = Side(border_style="medium", color=TEAL)
med_amber = Side(border_style="medium", color="D97706")
med_coral = Side(border_style="medium", color="E11D48")
card_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)


def style_table_header(ws, row, start_col, end_col, fill_hex=NAVY, font_color="FFFFFF"):
    for c in range(start_col, end_col + 1):
        cell = ws.cell(row, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color=font_color)
        cell.fill = PatternFill("solid", fgColor=fill_hex)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = card_border
    ws.row_dimensions[row].height = 24


def auto_fit_cols(ws, min_w=10, max_w=48, col_overrides=None):
    col_overrides = col_overrides or {}
    for col_idx in range(1, ws.max_column + 1):
        letter = get_column_letter(col_idx)
        if letter in col_overrides:
            ws.column_dimensions[letter].width = col_overrides[letter]
            continue
        best = min_w
        for r in range(1, min(ws.max_row, 120) + 1):
            val = ws.cell(r, col_idx).value
            if val is not None and not str(val).startswith("="):
                best = max(best, min(len(str(val)) + 3, max_w))
        ws.column_dimensions[letter].width = best


def write_df_to_sheet(ws, df, start_row=1, text_cols=None, currency_cols=None, pct_cols=None, int_cols=None):
    text_cols = set(text_cols or [])
    currency_cols = set(currency_cols or [])
    pct_cols = set(pct_cols or [])
    int_cols = set(int_cols or [])

    for c_idx, col_name in enumerate(df.columns, 1):
        ws.cell(start_row, c_idx, col_name)
    style_table_header(ws, start_row, 1, len(df.columns), fill_hex=NAVY)

    for r_offset, row in enumerate(df.itertuples(index=False), 1):
        r = start_row + r_offset
        bg = "FFFFFF" if r_offset % 2 == 1 else "F8FAFC"
        for c_idx, (col_name, val) in enumerate(zip(df.columns, row), 1):
            if pd.isna(val):
                val = None
            cell = ws.cell(r, c_idx, val)
            cell.font = Font(name="Calibri", size=10, color=NAVY)
            cell.fill = PatternFill("solid", fgColor=bg)
            cell.border = card_border
            if col_name in text_cols:
                cell.number_format = "@"
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif col_name in currency_cols:
                cell.number_format = "₹#,##0.00"
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif col_name in pct_cols:
                cell.number_format = "0.00%"
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif col_name in int_cols:
                cell.number_format = "#,##0"
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)


# ============================================================
# 1. BUILD COMPLETED dashboard-validation.xlsx
# ============================================================
wb_val = openpyxl.Workbook()
ws_tpl = wb_val.active
ws_tpl.title = "Template"
ws_tpl.views.sheetView[0].showGridLines = True

# Title banner preserving uploaded template layout
ws_tpl.merge_cells("A1:I1")
ws_tpl["A1"] = "SWYNEX TECHNOLOGIES | DASHBOARD VALIDATION"
ws_tpl["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
ws_tpl["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws_tpl["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_tpl.row_dimensions[1].height = 30

ws_tpl.merge_cells("A2:I2")
ws_tpl["A2"] = "Task 03 Filter Reconciliation vs Task 02 Benchmark & Manual Subsets | Currency: ₹ (display convention) | Synthetic Practice Data (2026-01-01 to 2026-05-30)"
ws_tpl["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=SUB_TXT)
ws_tpl["A2"].fill = PatternFill("solid", fgColor=SLATE_BG)
ws_tpl["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_tpl.row_dimensions[2].height = 20

headers_val = [
    "filter", "expected_net_sales", "actual_net_sales", "difference", "status",
    "tx_count", "returned_tx", "expected_gross_profit", "notes"
]
for c, h in enumerate(headers_val, 1):
    ws_tpl.cell(3, c, h)
style_table_header(ws_tpl, 3, 1, 9, fill_hex=BLUE)

# Build exact filter checks (keeping All and North first to match original template!)
def slice_stats(m=None, reg=None, cat=None):
    sub = clean_df
    if m:
        sub = sub[sub["month"] == m]
    if reg:
        sub = sub[sub["region"] == reg]
    if cat:
        sub = sub[sub["category"] == cat]
    return (
        int(len(sub)),
        int(sub["returned"].sum()),
        round(float(sub["net_sales"].sum()), 2),
        round(float(sub["gross_profit"].sum()), 2),
    )

filter_specs = [
    ("All", None, None, None, "Reconciles directly to Task 02 overall benchmark"),
    ("North", None, "North", None, "Original template check; highest regional gross margin (36.17%)"),
    ("East", None, "East", None, "Regional reconciliation check"),
    ("South", None, "South", None, "Regional reconciliation check"),
    ("West", None, "West", None, "Leading region by net sales"),
    ("Month: 2026-01", "2026-01", None, None, "Lowest net sales month"),
    ("Month: 2026-02", "2026-02", None, None, "Highest gross margin month (37.13%)"),
    ("Month: 2026-03", "2026-03", None, None, "Peak net sales month"),
    ("Month: 2026-04", "2026-04", None, None, "Monthly reconciliation check"),
    ("Month: 2026-05", "2026-05", None, None, "Lowest return rate month (3.96%)"),
    ("2026-03 | North", "2026-03", "North", None, "Manual subset check (Month x Region)"),
    ("2026-05 | West", "2026-05", "West", None, "Month x Region check"),
    ("2026-02 | East | Accessories", "2026-02", "East", "Accessories", "Edge case: 2/2 returned -> Net Sales ₹0, GM N/A"),
    ("2026-05 | West | Office", "2026-05", "West", "Office", "Natural no-data state (0 matching rows)"),
    ("2026-06 (No Data)", "2026-06", None, None, "Out-of-range empty filter state"),
    ("Reset -> All", None, None, None, "Post-filter reset restores Task 02 baseline"),
]

# Write Clean_Ref helper sheet to make actual_net_sales formula-driven too
ws_ref = wb_val.create_sheet("Clean_Data_Ref")
write_df_to_sheet(
    ws_ref,
    clean_df[["order_id", "date", "month", "region", "category", "quantity", "unit_price", "unit_cost", "returned", "net_sales", "cost_for_net_sales", "gross_profit"]],
    start_row=1,
    text_cols={"order_id", "date", "month", "region", "category"},
    currency_cols={"unit_price", "unit_cost", "net_sales", "cost_for_net_sales", "gross_profit"},
    int_cols={"quantity", "returned"},
)
auto_fit_cols(ws_ref)
ws_ref.freeze_panes = "A2"

last_ref = len(clean_df) + 1
for idx, (label, m, reg, cat, note) in enumerate(filter_specs, 4):
    tx_n, ret_n, exp_ns, exp_gp = slice_stats(m, reg, cat)
    ws_tpl.cell(idx, 1, label)
    ws_tpl.cell(idx, 2, exp_ns).number_format = "₹#,##0.00"

    # Build live SUMIFS formula pointing to Clean_Data_Ref!
    criteria = []
    if m:
        criteria.append(f'Clean_Data_Ref!$C$2:$C${last_ref},"{m}"')
    if reg:
        criteria.append(f'Clean_Data_Ref!$D$2:$D${last_ref},"{reg}"')
    if cat:
        criteria.append(f'Clean_Data_Ref!$E$2:$E${last_ref},"{cat}"')
    if criteria:
        sumifs_ns = f"=SUMIFS(Clean_Data_Ref!$J$2:$J${last_ref},{','.join(criteria)})"
        countifs_tx = f"=COUNTIFS({','.join(criteria)})"
        countifs_ret = f"=COUNTIFS({','.join(criteria)},Clean_Data_Ref!$I$2:$I${last_ref},1)"
    else:
        sumifs_ns = f"=SUM(Clean_Data_Ref!$J$2:$J${last_ref})"
        countifs_tx = f"=COUNTA(Clean_Data_Ref!$A$2:$A${last_ref})"
        countifs_ret = f"=SUM(Clean_Data_Ref!$I$2:$I${last_ref})"

    ws_tpl.cell(idx, 3, sumifs_ns).number_format = "₹#,##0.00"
    ws_tpl.cell(idx, 4, f"=ROUND(C{idx}-B{idx},2)").number_format = "₹#,##0.00"
    ws_tpl.cell(idx, 5, f'=IF(ABS(D{idx})<0.01,"PASS","FAIL")')
    ws_tpl.cell(idx, 6, countifs_tx).number_format = "#,##0"
    ws_tpl.cell(idx, 7, countifs_ret).number_format = "#,##0"
    ws_tpl.cell(idx, 8, exp_gp).number_format = "₹#,##0.00"
    ws_tpl.cell(idx, 9, note)

    row_bg = "FFFFFF" if idx % 2 == 0 else SLATE_BG
    for c in range(1, 10):
        cell = ws_tpl.cell(idx, c)
        cell.font = Font(name="Calibri", size=10, color=NAVY)
        cell.fill = PatternFill("solid", fgColor=row_bg)
        cell.border = card_border
        if c in (1, 9):
            cell.alignment = Alignment(horizontal="left", vertical="center")
        elif c == 5:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = Font(name="Calibri", size=10, bold=True, color=GREEN_TXT)
            cell.fill = PatternFill("solid", fgColor=GREEN_BG)
        else:
            cell.alignment = Alignment(horizontal="right", vertical="center")

# Summary row
sum_row = len(filter_specs) + 5
ws_tpl.merge_cells(f"A{sum_row}:D{sum_row}")
ws_tpl[f"A{sum_row}"] = "Validation Status Summary (All Filter Reconciliation Rows)"
ws_tpl[f"A{sum_row}"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
ws_tpl[f"A{sum_row}"].alignment = Alignment(horizontal="right", vertical="center")
ws_tpl[f"E{sum_row}"] = f'=COUNTIF(E4:E{3+len(filter_specs)},"PASS")&"/"&COUNTA(E4:E{3+len(filter_specs)})&" PASS"'
ws_tpl[f"E{sum_row}"].font = Font(name="Calibri", size=10, bold=True, color=GREEN_TXT)
ws_tpl[f"E{sum_row}"].fill = PatternFill("solid", fgColor=GREEN_BG)
ws_tpl[f"E{sum_row}"].alignment = Alignment(horizontal="center", vertical="center")
ws_tpl[f"E{sum_row}"].border = card_border

ws_tpl.freeze_panes = "A4"
auto_fit_cols(ws_tpl, col_overrides={"A": 28, "B": 19, "C": 19, "D": 14, "E": 11, "F": 11, "G": 12, "H": 20, "I": 44})

# Validation_Tests tab
ws_vt = wb_val.create_sheet("Validation_Tests")
ws_vt.merge_cells("A1:F1")
ws_vt["A1"] = "SWYNEX TECHNOLOGIES | TASK 03 VALIDATION TEST LOG (T01–T06)"
ws_vt["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
ws_vt["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws_vt["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_vt.row_dimensions[1].height = 28
write_df_to_sheet(ws_vt, val_df, start_row=3, text_cols={"test_id", "pass_fail"})
for r in range(4, 4 + len(val_df)):
    ws_vt.row_dimensions[r].height = 46
    pf = ws_vt.cell(r, 5)
    pf.font = Font(name="Calibri", size=10, bold=True, color=GREEN_TXT)
    pf.fill = PatternFill("solid", fgColor=GREEN_BG)
    pf.alignment = Alignment(horizontal="center", vertical="center")
auto_fit_cols(ws_vt, col_overrides={"A": 10, "B": 32, "C": 44, "D": 48, "E": 11, "F": 40})

# Task02_Reconciliation tab
ws_t2 = wb_val.create_sheet("Task02_Reconciliation")
ws_t2.merge_cells("A1:F1")
ws_t2["A1"] = "TASK 02 vs TASK 03 RECONCILIATION CHECK"
ws_t2["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
ws_t2["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws_t2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_t2.row_dimensions[1].height = 28

t2_headers = ["Metric", "Task 02 Expected", "Task 03 Actual (Formula)", "Difference", "Status", "Notes"]
for c, h in enumerate(t2_headers, 1):
    ws_t2.cell(3, c, h)
style_table_header(ws_t2, 3, 1, 6, fill_hex=TEAL)

t2_rows = [
    ("Valid cleaned transactions", 483, f"=COUNTA(Clean_Data_Ref!$A$2:$A${last_ref})", "#,##0", "Exact match post dedup & quarantine"),
    ("Returned transactions", 39, f"=SUM(Clean_Data_Ref!$I$2:$I${last_ref})", "#,##0", "Included in return rate only"),
    ("Net sales (₹)", 699180.00, f"=SUM(Clean_Data_Ref!$J$2:$J${last_ref})", "₹#,##0.00", "Non-returned qty * unit_price"),
    ("Cost for net sales (₹)", 454517.12, f"=SUM(Clean_Data_Ref!$K$2:$K${last_ref})", "₹#,##0.00", "Non-returned qty * unit_cost"),
    ("Gross profit (₹)", 244662.88, f"=SUM(Clean_Data_Ref!$L$2:$L${last_ref})", "₹#,##0.00", "Net sales minus cost"),
    ("Gross margin (%)", 244662.88 / 699180.00, "=IFERROR(C8/C6,0)", "0.00%", "Unrounded ratio; display 2 decimals"),
    ("Return rate (%)", 39 / 483, "=IFERROR(C5/C4,0)", "0.00%", "Returned / all valid transactions"),
]
for idx, (metric, exp, formula, numfmt, note) in enumerate(t2_rows, 4):
    ws_t2.cell(idx, 1, metric)
    ws_t2.cell(idx, 2, exp).number_format = numfmt
    ws_t2.cell(idx, 3, formula).number_format = numfmt
    ws_t2.cell(idx, 4, f"=ROUND(C{idx}-B{idx},4)").number_format = "0.0000" if "%" in numfmt else numfmt
    ws_t2.cell(idx, 5, f'=IF(ABS(D{idx})<0.01,"PASS","FAIL")')
    ws_t2.cell(idx, 6, note)
    for c in range(1, 7):
        cell = ws_t2.cell(idx, c)
        cell.font = Font(name="Calibri", size=10, color=NAVY)
        cell.fill = PatternFill("solid", fgColor="FFFFFF" if idx % 2 == 0 else SLATE_BG)
        cell.border = card_border
        if c == 5:
            cell.font = Font(name="Calibri", size=10, bold=True, color=GREEN_TXT)
            cell.fill = PatternFill("solid", fgColor=GREEN_BG)
            cell.alignment = Alignment(horizontal="center", vertical="center")
        elif c in (2, 3, 4):
            cell.alignment = Alignment(horizontal="right", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="left", vertical="center")

auto_fit_cols(ws_t2, col_overrides={"A": 28, "B": 18, "C": 22, "D": 14, "E": 11, "F": 36})

val_xlsx_path = BASE_DIR / "dashboard-validation.xlsx"
wb_val.calculation.fullCalcOnLoad = True
wb_val.save(val_xlsx_path)
print("Saved:", val_xlsx_path)


# ============================================================
# 2. BUILD INTERACTIVE management-kpi-dashboard.xlsx
# ============================================================
wb = openpyxl.Workbook()
ws_dash = wb.active
ws_dash.title = "Dashboard"
ws_dash.views.sheetView[0].showGridLines = False

ws_calc = wb.create_sheet("Calc_Engine")
ws_raw = wb.create_sheet("Raw_Data")
ws_clean = wb.create_sheet("Cleaned_Data")
ws_quar = wb.create_sheet("Quarantined_Data")
ws_rec = wb.create_sheet("Reconciliation")
ws_val = wb.create_sheet("Validation")
ws_dd = wb.create_sheet("Data_Dictionary")

# Populate supporting data sheets first
write_df_to_sheet(
    ws_raw,
    raw_df,
    start_row=1,
    text_cols={"order_id", "date", "region", "category"},
    currency_cols={"unit_price", "unit_cost"},
    int_cols={"quantity", "returned"},
)
auto_fit_cols(ws_raw)
ws_raw.freeze_panes = "A2"

clean_cols_order = [
    "order_id", "date", "month", "region", "category", "quantity",
    "unit_price", "unit_cost", "returned", "net_sales", "cost_for_net_sales", "gross_profit"
]
write_df_to_sheet(
    ws_clean,
    clean_df[clean_cols_order],
    start_row=1,
    text_cols={"order_id", "date", "month", "region", "category"},
    currency_cols={"unit_price", "unit_cost", "net_sales", "cost_for_net_sales", "gross_profit"},
    int_cols={"quantity", "returned"},
)
auto_fit_cols(ws_clean)
ws_clean.freeze_panes = "A2"
last_c = len(clean_df) + 1

write_df_to_sheet(
    ws_quar,
    quar_df,
    start_row=1,
    text_cols={"order_id", "date", "region", "category", "quarantine_reason"},
    currency_cols={"unit_price", "unit_cost"},
    int_cols={"quantity", "returned"},
)
auto_fit_cols(ws_quar)
ws_quar.freeze_panes = "A2"

# Reconciliation sheet
ws_rec.merge_cells("A1:C1")
ws_rec["A1"] = "ROW-LEVEL RECONCILIATION AUDIT (RAW -> CLEANED)"
ws_rec["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
ws_rec["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws_rec["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_rec.row_dimensions[1].height = 28
write_df_to_sheet(ws_rec, recon_df, start_row=3, int_cols={"count"})

# Live formula check below reconciliation log
ws_rec.merge_cells("A17:F17")
ws_rec["A17"] = "TASK 02 vs TASK 03 KPI RECONCILIATION CHECK"
ws_rec["A17"].font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
ws_rec["A17"].fill = PatternFill("solid", fgColor=TEAL)
ws_rec["A17"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_rec.row_dimensions[17].height = 24

for c, h in enumerate(["Metric", "Task 02 Benchmark", "Task 03 Actual (Live)", "Difference", "Status", "Formula / Convention"], 1):
    ws_rec.cell(18, c, h)
style_table_header(ws_rec, 18, 1, 6, fill_hex=NAVY)

rec_checks = [
    ("Valid rows", 483, f"=COUNTA(Cleaned_Data!$A$2:$A${last_c})", "#,##0", "Deduplicated & quarantined"),
    ("Returned valid rows", 39, f"=SUM(Cleaned_Data!$I$2:$I${last_c})", "#,##0", "returned=1"),
    ("Non-returned valid rows", 444, f"=COUNTIF(Cleaned_Data!$I$2:$I${last_c},0)", "#,##0", "returned=0"),
    ("Net Sales (₹)", 699180.00, f"=SUM(Cleaned_Data!$J$2:$J${last_c})", "₹#,##0.00", "SUM(net_sales)"),
    ("Cost for Net Sales (₹)", 454517.12, f"=SUM(Cleaned_Data!$K$2:$K${last_c})", "₹#,##0.00", "SUM(cost_for_net_sales)"),
    ("Gross Profit (₹)", 244662.88, f"=SUM(Cleaned_Data!$L$2:$L${last_c})", "₹#,##0.00", "Net Sales - Cost"),
    ("Gross Margin (%)", 244662.88 / 699180.00, "=IFERROR(C24/C22,0)", "0.00%", "Gross Profit / Net Sales"),
    ("Return Rate (%)", 39 / 483, "=IFERROR(C20/C19,0)", "0.00%", "Returned / Valid Rows"),
]
for idx, (m, exp, formula, numfmt, note) in enumerate(rec_checks, 19):
    ws_rec.cell(idx, 1, m)
    ws_rec.cell(idx, 2, exp).number_format = numfmt
    ws_rec.cell(idx, 3, formula).number_format = numfmt
    ws_rec.cell(idx, 4, f"=ROUND(C{idx}-B{idx},4)").number_format = "0.0000" if "%" in numfmt else numfmt
    ws_rec.cell(idx, 5, f'=IF(ABS(D{idx})<0.01,"PASS","FAIL")')
    ws_rec.cell(idx, 6, note)
    for c in range(1, 7):
        cell = ws_rec.cell(idx, c)
        cell.font = Font(name="Calibri", size=10, color=NAVY)
        cell.fill = PatternFill("solid", fgColor="FFFFFF" if idx % 2 == 1 else SLATE_BG)
        cell.border = card_border
        if c == 5:
            cell.font = Font(name="Calibri", size=10, bold=True, color=GREEN_TXT)
            cell.fill = PatternFill("solid", fgColor=GREEN_BG)
            cell.alignment = Alignment(horizontal="center", vertical="center")
        elif c in (2, 3, 4):
            cell.alignment = Alignment(horizontal="right", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="left", vertical="center")

auto_fit_cols(ws_rec, col_overrides={"A": 42, "B": 18, "C": 22, "D": 15, "E": 11, "F": 44})

# Validation sheet
ws_val.merge_cells("A1:F1")
ws_val["A1"] = "TASK 03 VALIDATION EVIDENCE LOG (T01–T06)"
ws_val["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
ws_val["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws_val["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_val.row_dimensions[1].height = 28
write_df_to_sheet(ws_val, val_df, start_row=3, text_cols={"test_id", "pass_fail"})
for r in range(4, 4 + len(val_df)):
    ws_val.row_dimensions[r].height = 46
    pf = ws_val.cell(r, 5)
    pf.font = Font(name="Calibri", size=10, bold=True, color=GREEN_TXT)
    pf.fill = PatternFill("solid", fgColor=GREEN_BG)
    pf.alignment = Alignment(horizontal="center", vertical="center")
auto_fit_cols(ws_val, col_overrides={"A": 10, "B": 32, "C": 44, "D": 48, "E": 11, "F": 40})

# Data dictionary sheet (raw + derived fields)
derived_dd = pd.DataFrame([
    {"field": "month (derived)", "example": "2026-01", "meaning_or_unit": "YYYY-MM extracted from validated ISO date"},
    {"field": "net_sales (derived)", "example": "1200.00", "meaning_or_unit": "quantity * unit_price if returned=0, else 0.00 (₹ display convention)"},
    {"field": "cost_for_net_sales (derived)", "example": "720.00", "meaning_or_unit": "quantity * unit_cost if returned=0, else 0.00 (₹ display convention)"},
    {"field": "gross_profit (derived)", "example": "480.00", "meaning_or_unit": "net_sales - cost_for_net_sales (₹ display convention)"},
    {"field": "gross_margin_pct (KPI)", "example": "34.99%", "meaning_or_unit": "gross_profit / net_sales; N/A when net_sales = 0"},
    {"field": "return_rate (KPI)", "example": "8.07%", "meaning_or_unit": "returned_transactions / transaction_count; N/A when transaction_count = 0"},
])
dd_all = pd.concat([dd_df, derived_dd], ignore_index=True)
ws_dd.merge_cells("A1:C1")
ws_dd["A1"] = "DATA DICTIONARY — RAW & DERIVED KPI FIELDS"
ws_dd["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
ws_dd["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws_dd["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_dd.row_dimensions[1].height = 28
write_df_to_sheet(ws_dd, dd_all, start_row=3, text_cols={"field", "example"})
auto_fit_cols(ws_dd, col_overrides={"A": 30, "B": 16, "C": 68})

# Calc_Engine sheet: Filter lists + dynamic SUMIFS tables linked to Dashboard!C5 (Month), Dashboard!F5 (Region), Dashboard!I5 (Category)
# Dropdown lists in Columns A–C
months_list = ["All", "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06 (No Data)"]
regions_list = ["All", "East", "North", "South", "West"]
cats_list = ["All", "Accessories", "Electronics", "Home", "Office"]

ws_calc["A1"] = "Month_List"
ws_calc["B1"] = "Region_List"
ws_calc["C1"] = "Category_List"
style_table_header(ws_calc, 1, 1, 3, fill_hex=BLUE)
for i, v in enumerate(months_list, 2):
    ws_calc.cell(i, 1, v)
for i, v in enumerate(regions_list, 2):
    ws_calc.cell(i, 2, v)
for i, v in enumerate(cats_list, 2):
    ws_calc.cell(i, 3, v)

# Helper criteria cells in Calc_Engine (converts "All" -> "*")
ws_calc["E1"] = "Active_Criteria"
ws_calc["F1"] = "Value"
style_table_header(ws_calc, 1, 5, 6, fill_hex=TEAL)
ws_calc["E2"] = "Month_Filter"
ws_calc["F2"] = '=IF(Dashboard!$C$5="All","*",Dashboard!$C$5)'
ws_calc["E3"] = "Region_Filter"
ws_calc["F3"] = '=IF(Dashboard!$F$5="All","*",Dashboard!$F$5)'
ws_calc["E4"] = "Category_Filter"
ws_calc["F4"] = '=IF(Dashboard!$I$5="All","*",Dashboard!$I$5)'

# Overall filtered KPIs (Rows 1-8, Cols H-I)
ws_calc["H1"] = "Filtered_KPI"
ws_calc["I1"] = "Formula_Value"
style_table_header(ws_calc, 1, 8, 9, fill_hex=NAVY)
ws_calc["H2"] = "Transaction Count"
ws_calc["I2"] = f"=COUNTIFS(Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4)"
ws_calc["H3"] = "Returned Transactions"
ws_calc["I3"] = f"=COUNTIFS(Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4,Cleaned_Data!$I$2:$I${last_c},1)"
ws_calc["H4"] = "Net Sales"
ws_calc["I4"] = f"=SUMIFS(Cleaned_Data!$J$2:$J${last_c},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4)"
ws_calc["H5"] = "Cost for Net Sales"
ws_calc["I5"] = f"=SUMIFS(Cleaned_Data!$K$2:$K${last_c},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4)"
ws_calc["H6"] = "Gross Profit"
ws_calc["I6"] = f"=SUMIFS(Cleaned_Data!$L$2:$L${last_c},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4)"
ws_calc["H7"] = "Gross Margin %"
ws_calc["I7"] = '=IF(I4=0,"N/A",I6/I4)'
ws_calc["H8"] = "Return Rate %"
ws_calc["I8"] = '=IF(I2=0,"N/A",I3/I2)'

# Monthly Trend Table (Rows 11-16) — reacts to Region & Category filters (and shows selected month highlighted/filtered)
ws_calc["A10"] = "Month"
ws_calc["B10"] = "Net Sales (₹)"
ws_calc["C10"] = "Gross Profit (₹)"
ws_calc["D10"] = "Gross Margin %"
ws_calc["E10"] = "Return Rate %"
ws_calc["F10"] = "Tx Count"
style_table_header(ws_calc, 10, 1, 6, fill_hex=BLUE)
for idx, m in enumerate(["2026-01", "2026-02", "2026-03", "2026-04", "2026-05"], 11):
    ws_calc.cell(idx, 1, m)
    ws_calc.cell(idx, 2, f'=IF(OR(Dashboard!$C$5="All",Dashboard!$C$5=A{idx}),SUMIFS(Cleaned_Data!$J$2:$J${last_c},Cleaned_Data!$C$2:$C${last_c},A{idx},Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4),0)').number_format = "₹#,##0"
    ws_calc.cell(idx, 3, f'=IF(OR(Dashboard!$C$5="All",Dashboard!$C$5=A{idx}),SUMIFS(Cleaned_Data!$L$2:$L${last_c},Cleaned_Data!$C$2:$C${last_c},A{idx},Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4),0)').number_format = "₹#,##0"
    ws_calc.cell(idx, 4, f'=IF(B{idx}=0,NA(),C{idx}/B{idx})').number_format = "0.00%"
    ws_calc.cell(idx, 5, f'=IF(F{idx}=0,NA(),COUNTIFS(Cleaned_Data!$C$2:$C${last_c},A{idx},Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4,Cleaned_Data!$I$2:$I${last_c},1)/F{idx})').number_format = "0.00%"
    ws_calc.cell(idx, 6, f'=IF(OR(Dashboard!$C$5="All",Dashboard!$C$5=A{idx}),COUNTIFS(Cleaned_Data!$C$2:$C${last_c},A{idx},Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4),0)').number_format = "#,##0"

# Category Profitability Table (Rows 19-23) — reacts to Month & Region filters (and Category)
ws_calc["A18"] = "Category"
ws_calc["B18"] = "Net Sales (₹)"
ws_calc["C18"] = "Gross Profit (₹)"
ws_calc["D18"] = "Gross Margin %"
ws_calc["E18"] = "Return Rate %"
ws_calc["F18"] = "Tx Count"
style_table_header(ws_calc, 18, 1, 6, fill_hex=TEAL)
for idx, cat in enumerate(["Accessories", "Electronics", "Home", "Office"], 19):
    ws_calc.cell(idx, 1, cat)
    ws_calc.cell(idx, 2, f'=IF(OR(Dashboard!$I$5="All",Dashboard!$I$5=A{idx}),SUMIFS(Cleaned_Data!$J$2:$J${last_c},Cleaned_Data!$E$2:$E${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3),0)').number_format = "₹#,##0"
    ws_calc.cell(idx, 3, f'=IF(OR(Dashboard!$I$5="All",Dashboard!$I$5=A{idx}),SUMIFS(Cleaned_Data!$L$2:$L${last_c},Cleaned_Data!$E$2:$E${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3),0)').number_format = "₹#,##0"
    ws_calc.cell(idx, 4, f'=IF(B{idx}=0,0,C{idx}/B{idx})').number_format = "0.00%"
    ws_calc.cell(idx, 5, f'=IF(F{idx}=0,0,COUNTIFS(Cleaned_Data!$E$2:$E${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3,Cleaned_Data!$I$2:$I${last_c},1)/F{idx})').number_format = "0.00%"
    ws_calc.cell(idx, 6, f'=IF(OR(Dashboard!$I$5="All",Dashboard!$I$5=A{idx}),COUNTIFS(Cleaned_Data!$E$2:$E${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$D$2:$D${last_c},Calc_Engine!$F$3),0)').number_format = "#,##0"

# Regional Comparison Table (Rows 26-30) — reacts to Month & Category filters (and Region)
ws_calc["A25"] = "Region"
ws_calc["B25"] = "Net Sales (₹)"
ws_calc["C25"] = "Gross Profit (₹)"
ws_calc["D25"] = "Gross Margin %"
ws_calc["E25"] = "Return Rate %"
ws_calc["F25"] = "Tx Count"
style_table_header(ws_calc, 25, 1, 6, fill_hex="4F46E5")
for idx, reg in enumerate(["East", "North", "South", "West"], 26):
    ws_calc.cell(idx, 1, reg)
    ws_calc.cell(idx, 2, f'=IF(OR(Dashboard!$F$5="All",Dashboard!$F$5=A{idx}),SUMIFS(Cleaned_Data!$J$2:$J${last_c},Cleaned_Data!$D$2:$D${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4),0)').number_format = "₹#,##0"
    ws_calc.cell(idx, 3, f'=IF(OR(Dashboard!$F$5="All",Dashboard!$F$5=A{idx}),SUMIFS(Cleaned_Data!$L$2:$L${last_c},Cleaned_Data!$D$2:$D${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4),0)').number_format = "₹#,##0"
    ws_calc.cell(idx, 4, f'=IF(B{idx}=0,0,C{idx}/B{idx})').number_format = "0.00%"
    ws_calc.cell(idx, 5, f'=IF(F{idx}=0,0,COUNTIFS(Cleaned_Data!$D$2:$D${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4,Cleaned_Data!$I$2:$I${last_c},1)/F{idx})').number_format = "0.00%"
    ws_calc.cell(idx, 6, f'=IF(OR(Dashboard!$F$5="All",Dashboard!$F$5=A{idx}),COUNTIFS(Cleaned_Data!$D$2:$D${last_c},A{idx},Cleaned_Data!$C$2:$C${last_c},Calc_Engine!$F$2,Cleaned_Data!$E$2:$E${last_c},Calc_Engine!$F$4),0)').number_format = "#,##0"

auto_fit_cols(ws_calc, col_overrides={"A": 18, "B": 16, "C": 16, "D": 15, "E": 15, "F": 15, "G": 4, "H": 22, "I": 18})

# ---- DESIGN DASHBOARD SHEET ----
col_widths = {
    "A": 2.5, "B": 16, "C": 16, "D": 2.5, "E": 16, "F": 16,
    "G": 2.5, "H": 16, "I": 16, "J": 2.5, "K": 16, "L": 16, "M": 2.5
}
for col_l, w in col_widths.items():
    ws_dash.column_dimensions[col_l].width = w

# Background fill
for r in range(1, 46):
    for c in range(1, 14):
        ws_dash.cell(r, c).fill = PatternFill("solid", fgColor=SLATE_BG)

# Header Banner (Rows 2-3, Cols B-L)
ws_dash.row_dimensions[1].height = 10
ws_dash.merge_cells("B2:I2")
ws_dash["B2"] = "SWYNEX TECHNOLOGIES  |  Management KPI Dashboard"
ws_dash["B2"].font = Font(name="Calibri", size=17, bold=True, color="FFFFFF")
ws_dash["B2"].fill = PatternFill("solid", fgColor=NAVY)
ws_dash["B2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)

ws_dash.merge_cells("J2:L2")
ws_dash["J2"] = "Date Range: 2026-01-01 to 2026-05-30"
ws_dash["J2"].font = Font(name="Calibri", size=10, bold=True, color="93C5FD")
ws_dash["J2"].fill = PatternFill("solid", fgColor=NAVY)
ws_dash["J2"].alignment = Alignment(horizontal="right", vertical="center", indent=1)
ws_dash.row_dimensions[2].height = 30

ws_dash.merge_cells("B3:I3")
ws_dash["B3"] = "Task 03 — Data Analyst Internship  •  Synthetic Retail Practice Dataset (525 Raw → 483 Valid Rows)"
ws_dash["B3"].font = Font(name="Calibri", size=9.5, color="CBD5E1")
ws_dash["B3"].fill = PatternFill("solid", fgColor=NAVY)
ws_dash["B3"].alignment = Alignment(horizontal="left", vertical="center", indent=1)

ws_dash.merge_cells("J3:L3")
ws_dash["J3"] = "Units: ₹ (display), %, tx  •  Reset: set filters to All"
ws_dash["J3"].font = Font(name="Calibri", size=9, color="CBD5E1")
ws_dash["J3"].fill = PatternFill("solid", fgColor=NAVY)
ws_dash["J3"].alignment = Alignment(horizontal="right", vertical="center", indent=1)
ws_dash.row_dimensions[3].height = 20

ws_dash.row_dimensions[4].height = 10

# Filter Control Row (Row 5)
ws_dash.row_dimensions[5].height = 26
for lbl_cell, val_cell, lbl, default in [
    ("B5", "C5", "MONTH FILTER:", "All"),
    ("E5", "F5", "REGION FILTER:", "All"),
    ("H5", "I5", "CATEGORY FILTER:", "All"),
]:
    ws_dash[lbl_cell] = lbl
    ws_dash[lbl_cell].font = Font(name="Calibri", size=9.5, bold=True, color=NAVY)
    ws_dash[lbl_cell].fill = PatternFill("solid", fgColor="E2E8F0")
    ws_dash[lbl_cell].alignment = Alignment(horizontal="right", vertical="center")
    ws_dash[lbl_cell].border = card_border

    ws_dash[val_cell] = default
    ws_dash[val_cell].font = Font(name="Calibri", size=10.5, bold=True, color=BLUE)
    ws_dash[val_cell].fill = PatternFill("solid", fgColor=CARD_BG)
    ws_dash[val_cell].alignment = Alignment(horizontal="center", vertical="center")
    ws_dash[val_cell].border = Border(left=med_blue, right=med_blue, top=med_blue, bottom=med_blue)

# Data Validation dropdowns
dv_m = DataValidation(type="list", formula1="=Calc_Engine!$A$2:$A$8", allow_blank=False)
dv_r = DataValidation(type="list", formula1="=Calc_Engine!$B$2:$B$6", allow_blank=False)
dv_c = DataValidation(type="list", formula1="=Calc_Engine!$C$2:$C$6", allow_blank=False)
ws_dash.add_data_validation(dv_m)
ws_dash.add_data_validation(dv_r)
ws_dash.add_data_validation(dv_c)
dv_m.add(ws_dash["C5"])
dv_r.add(ws_dash["F5"])
dv_c.add(ws_dash["I5"])

# Reconciliation badge in K5:L5
ws_dash.merge_cells("K5:L5")
ws_dash["K5"] = '=IF(ABS(Reconciliation!C22-Reconciliation!B22)<0.01,"✔ Reconciled to Task 02","⚠ Check Reconciliation")'
ws_dash["K5"].font = Font(name="Calibri", size=9.5, bold=True, color=GREEN_TXT)
ws_dash["K5"].fill = PatternFill("solid", fgColor=GREEN_BG)
ws_dash["K5"].alignment = Alignment(horizontal="center", vertical="center")
ws_dash["K5"].border = card_border

# Dynamic Status / No-Data Banner (Row 6)
ws_dash.row_dimensions[6].height = 20
ws_dash.merge_cells("B6:L6")
ws_dash["B6"] = (
    '=IF(Calc_Engine!I2=0,'
    '"NO DATA: 0 transactions match the selected filters. Select All to reset.",'
    '"Showing "&Calc_Engine!I2&" valid transactions  |  Month: "&C5&"  •  Region: "&F5&"  •  Category: "&I5&'
    '"  |  Currency convention: ₹ (source does not specify ISO code)")'
)
ws_dash["B6"].font = Font(name="Calibri", size=9.5, bold=True, color=SUB_TXT)
ws_dash["B6"].fill = PatternFill("solid", fgColor=BLUE_LIGHT)
ws_dash["B6"].alignment = Alignment(horizontal="center", vertical="center")
ws_dash.conditional_formatting.add(
    "B6:L6",
    FormulaRule(formula=["Calc_Engine!$I$2=0"], fill=PatternFill("solid", fgColor=RED_BG), font=Font(color=RED_TXT, bold=True))
)

ws_dash.row_dimensions[7].height = 10

# KPI Cards (Rows 8-10)
kpi_cards = [
    ("B", "C", "NET SALES (₹)", "=Calc_Engine!I4", "₹#,##0.00", '=IF(Calc_Engine!I2=0,"No matching rows",(Calc_Engine!I2-Calc_Engine!I3)&" non-returned orders")', med_blue, BLUE),
    ("E", "F", "GROSS PROFIT (₹)", "=Calc_Engine!I6", "₹#,##0.00", '="COGS: ₹"&TEXT(Calc_Engine!I5,"#,##0.00")', med_teal, TEAL),
    ("H", "I", "GROSS MARGIN (%)", "=Calc_Engine!I7", "0.00%", '=IF(Calc_Engine!I4=0,"N/A — zero net sales","Gross Profit ÷ Net Sales")', med_amber, "B45309"),
    ("K", "L", "RETURN RATE (%)", "=Calc_Engine!I8", "0.00%", '=IF(Calc_Engine!I2=0,"N/A — no transactions",Calc_Engine!I3&" of "&Calc_Engine!I2&" valid orders")', med_coral, "BE123C"),
]
ws_dash.row_dimensions[8].height = 18
ws_dash.row_dimensions[9].height = 30
ws_dash.row_dimensions[10].height = 18

for c1, c2, title, val_f, numfmt, sub_f, accent_side, txt_color in kpi_cards:
    ws_dash.merge_cells(f"{c1}8:{c2}8")
    ws_dash.merge_cells(f"{c1}9:{c2}9")
    ws_dash.merge_cells(f"{c1}10:{c2}10")
    ws_dash[f"{c1}8"] = title
    ws_dash[f"{c1}8"].font = Font(name="Calibri", size=9, bold=True, color=SUB_TXT)
    ws_dash[f"{c1}8"].alignment = Alignment(horizontal="left", vertical="bottom", indent=1)
    ws_dash[f"{c1}9"] = val_f
    ws_dash[f"{c1}9"].font = Font(name="Calibri", size=18, bold=True, color=NAVY)
    ws_dash[f"{c1}9"].number_format = numfmt
    ws_dash[f"{c1}9"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash[f"{c1}10"] = sub_f
    ws_dash[f"{c1}10"].font = Font(name="Calibri", size=8.5, color=txt_color)
    ws_dash[f"{c1}10"].alignment = Alignment(horizontal="left", vertical="top", indent=1)
    for r in (8, 9, 10):
        for col_l in (c1, c2):
            cell = ws_dash[f"{col_l}{r}"]
            cell.fill = PatternFill("solid", fgColor=CARD_BG)
            cell.border = Border(
                left=accent_side if col_l == c1 else None,
                right=thin_side if col_l == c2 else None,
                top=thin_side if r == 8 else None,
                bottom=thin_side if r == 10 else None,
            )

ws_dash.row_dimensions[11].height = 12

# Charts anchored neatly in two rows!
# Chart 1: Monthly Net Sales Trend (LineChart) -> B12:F25
ch_month = LineChart()
ch_month.title = "Monthly Net Sales Trend (₹)"
ch_month.style = 2
ch_month.y_axis.title = "Net Sales (₹)"
ch_month.y_axis.number_format = "₹#,##0"
ch_month.x_axis.title = "Month"
ch_month.legend = None
data_m = Reference(ws_calc, min_col=2, min_row=10, max_row=15)
cats_m = Reference(ws_calc, min_col=1, min_row=11, max_row=15)
ch_month.add_data(data_m, titles_from_data=True)
ch_month.set_categories(cats_m)
s_m = ch_month.series[0]
s_m.graphicalProperties.line.solidFill = BLUE
s_m.graphicalProperties.line.width = 28000
s_m.marker.symbol = "circle"
s_m.marker.size = 7
s_m.marker.graphicalProperties.solidFill = BLUE
ch_month.width = 14.2
ch_month.height = 7.6
ws_dash.add_chart(ch_month, "B12")

# Chart 2: Category Gross Margin % (BarChart) -> H12:L25
ch_cat = BarChart()
ch_cat.type = "bar"
ch_cat.title = "Category Gross Margin (%)"
ch_cat.style = 2
ch_cat.x_axis.title = "Category"
ch_cat.y_axis.title = "Gross Margin %"
ch_cat.y_axis.number_format = "0.0%"
ch_cat.legend = None
data_c = Reference(ws_calc, min_col=4, min_row=18, max_row=22)
cats_c = Reference(ws_calc, min_col=1, min_row=19, max_row=22)
ch_cat.add_data(data_c, titles_from_data=True)
ch_cat.set_categories(cats_c)
s_c = ch_cat.series[0]
s_c.graphicalProperties.solidFill = TEAL
s_c.graphicalProperties.line.solidFill = TEAL
ch_cat.dataLabels = DataLabelList()
ch_cat.dataLabels.showVal = True
ch_cat.dataLabels.numFmt = "0.00%"
ch_cat.width = 14.2
ch_cat.height = 7.6
ws_dash.add_chart(ch_cat, "H12")

# Chart 3: Regional Net Sales Comparison (BarChart) -> B27:F40
ch_reg = BarChart()
ch_reg.type = "col"
ch_reg.title = "Regional Net Sales Comparison (₹)"
ch_reg.style = 2
ch_reg.y_axis.title = "Net Sales (₹)"
ch_reg.y_axis.number_format = "₹#,##0"
ch_reg.legend = None
data_r = Reference(ws_calc, min_col=2, min_row=25, max_row=29)
cats_r = Reference(ws_calc, min_col=1, min_row=26, max_row=29)
ch_reg.add_data(data_r, titles_from_data=True)
ch_reg.set_categories(cats_r)
s_r = ch_reg.series[0]
s_r.graphicalProperties.solidFill = "4F46E5"
s_r.graphicalProperties.line.solidFill = "4F46E5"
ch_reg.dataLabels = DataLabelList()
ch_reg.dataLabels.showVal = True
ch_reg.dataLabels.numFmt = "₹#,##0"
ch_reg.width = 14.2
ch_reg.height = 7.4
ws_dash.add_chart(ch_reg, "B27")

# Live Category & Regional Summary Mini-Table at H27:L37
ws_dash.merge_cells("H27:L27")
ws_dash["H27"] = "Live Filtered Summary — Category & Region"
ws_dash["H27"].font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
ws_dash["H27"].fill = PatternFill("solid", fgColor=NAVY)
ws_dash["H27"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_dash.row_dimensions[27].height = 22

for c_off, h in enumerate(["Segment", "Tx", "Net Sales (₹)", "Gross Profit (₹)", "Margin %"], 8):
    cell = ws_dash.cell(28, c_off, h)
    cell.font = Font(name="Calibri", size=9, bold=True, color=NAVY)
    cell.fill = PatternFill("solid", fgColor="E2E8F0")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = card_border

for i in range(4):
    # Category rows 29-32
    r_d = 29 + i
    r_c = 19 + i
    ws_dash.cell(r_d, 8, f"=Calc_Engine!A{r_c}")
    ws_dash.cell(r_d, 9, f"=Calc_Engine!F{r_c}").number_format = "#,##0"
    ws_dash.cell(r_d, 10, f"=Calc_Engine!B{r_c}").number_format = "₹#,##0"
    ws_dash.cell(r_d, 11, f"=Calc_Engine!C{r_c}").number_format = "₹#,##0"
    ws_dash.cell(r_d, 12, f'=IF(Calc_Engine!B{r_c}=0,"N/A",Calc_Engine!D{r_c})').number_format = "0.00%"
    for c_i in range(8, 13):
        cell = ws_dash.cell(r_d, c_i)
        cell.font = Font(name="Calibri", size=9, color=NAVY)
        cell.fill = PatternFill("solid", fgColor=CARD_BG if i % 2 == 0 else SLATE_BG)
        cell.border = card_border
        cell.alignment = Alignment(horizontal="left" if c_i == 8 else "right", vertical="center")

ws_dash.merge_cells("H33:L33")
ws_dash["H33"] = "Regions"
ws_dash["H33"].font = Font(name="Calibri", size=9, bold=True, color="FFFFFF")
ws_dash["H33"].fill = PatternFill("solid", fgColor="4F46E5")
ws_dash["H33"].alignment = Alignment(horizontal="left", vertical="center", indent=1)

for i in range(4):
    r_d = 34 + i
    r_c = 26 + i
    ws_dash.cell(r_d, 8, f"=Calc_Engine!A{r_c}")
    ws_dash.cell(r_d, 9, f"=Calc_Engine!F{r_c}").number_format = "#,##0"
    ws_dash.cell(r_d, 10, f"=Calc_Engine!B{r_c}").number_format = "₹#,##0"
    ws_dash.cell(r_d, 11, f"=Calc_Engine!C{r_c}").number_format = "₹#,##0"
    ws_dash.cell(r_d, 12, f'=IF(Calc_Engine!B{r_c}=0,"N/A",Calc_Engine!D{r_c})').number_format = "0.00%"
    for c_i in range(8, 13):
        cell = ws_dash.cell(r_d, c_i)
        cell.font = Font(name="Calibri", size=9, color=NAVY)
        cell.fill = PatternFill("solid", fgColor=CARD_BG if i % 2 == 0 else SLATE_BG)
        cell.border = card_border
        cell.alignment = Alignment(horizontal="left" if c_i == 8 else "right", vertical="center")

# Footer note
ws_dash.merge_cells("B42:L42")
ws_dash["B42"] = (
    "Assumptions: Exact full-row duplicates removed (25); invalid dates/missing prices quarantined (17); non-positive quantity excluded (T03). "
    "Returned rows (returned=1) excluded from net sales & cost, retained in return rate. Synthetic practice data only."
)
ws_dash["B42"].font = Font(name="Calibri", size=8.5, italic=True, color=SUB_TXT)
ws_dash["B42"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
ws_dash.row_dimensions[42].height = 22

dash_xlsx_path = BASE_DIR / "management-kpi-dashboard.xlsx"
wb.calculation.fullCalcOnLoad = True
wb.save(dash_xlsx_path)
print("Saved:", dash_xlsx_path)
