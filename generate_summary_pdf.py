import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"
EV = BASE / "evidence"
EV.mkdir(parents=True, exist_ok=True)

monthly = pd.read_csv(OUT / "monthly-kpis.csv")
category = pd.read_csv(OUT / "category-kpis.csv").sort_values("gross_margin_pct", ascending=True)
region = pd.read_csv(OUT / "region-kpis.csv").sort_values("net_sales", ascending=True)
tx = pd.read_csv(OUT / "kpi-transaction-detail.csv")

total_ns = tx["net_sales"].sum()
total_gp = tx["gross_profit"].sum()
total_cost = tx["cost_for_net_sales"].sum()
total_n = len(tx)
total_ret = int(tx["returned"].sum())
gm = total_gp / total_ns * 100
rr = total_ret / total_n * 100

plt.rcParams["font.family"] = "DejaVu Sans"
BG = "#F8FAFC"
CARD = "#FFFFFF"
NAVY = "#0F172A"
SLATE = "#475569"
MUTED = "#94A3B8"
BLUE = "#2563EB"
BLUE_L = "#93C5FD"
TEAL = "#0D9488"
TEAL_L = "#5EEAD4"
AMBER = "#D97706"
INDIGO = "#4F46E5"
INDIGO_L = "#A5B4FC"
CORAL = "#E11D48"
GREEN = "#15803D"
BORDER = "#CBD5E1"

fig = plt.figure(figsize=(16, 10), facecolor=BG)

# Header
h_ax = fig.add_axes([0.025, 0.875, 0.95, 0.095])
h_ax.set_xlim(0, 1); h_ax.set_ylim(0, 1); h_ax.axis("off")
h_ax.add_patch(patches.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.015", facecolor=NAVY, edgecolor="none"))
h_ax.text(0.022, 0.72, "TASK 03  |  DATA ANALYST INTERNSHIP  |  SWYNEX TECHNOLOGIES", color="#93C5FD", fontsize=9.8, fontweight="bold", va="center")
h_ax.text(0.022, 0.40, "Management KPI Dashboard — Result & Validation Summary", color="white", fontsize=19, fontweight="bold", va="center")
h_ax.text(0.022, 0.14, "Synthetic practice dataset (525 raw -> 483 valid rows)  •  Filters: Month = All  |  Region = All  |  Category = All", color="#CBD5E1", fontsize=9.8, va="center")
h_ax.text(0.978, 0.63, "Date Range: 2026-01-01 to 2026-05-30", color="#BFDBFE", fontsize=10.8, fontweight="bold", ha="right", va="center")
h_ax.text(0.978, 0.34, "Units: ₹ (display convention), %, tx count", color="#CBD5E1", fontsize=9.6, ha="right", va="center")
h_ax.text(0.978, 0.13, "Task 02 Reconciliation: PASS (₹0.00 diff)", color="#86EFAC", fontsize=9.6, fontweight="bold", ha="right", va="center")

# 4 KPI Cards
kpis = [
    ("NET SALES (₹)", f"₹{total_ns:,.2f}", f"{total_n - total_ret} non-returned valid orders", BLUE),
    ("GROSS PROFIT (₹)", f"₹{total_gp:,.2f}", f"COGS: ₹{total_cost:,.2f}", TEAL),
    ("GROSS MARGIN (%)", f"{gm:.2f}%", "Best month: 2026-02 (37.13%)", AMBER),
    ("RETURN RATE (%)", f"{rr:.2f}%", f"{total_ret} returned of {total_n} valid rows", CORAL),
]
cw, gap, sx = 0.2255, 0.016, 0.025
for i, (lbl, val, sub, acc) in enumerate(kpis):
    ax = fig.add_axes([sx + i * (cw + gap), 0.742, cw, 0.112])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(patches.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.035", facecolor=CARD, edgecolor=BORDER, linewidth=1.1))
    ax.add_patch(patches.FancyBboxPatch((0, 0), 0.026, 1, boxstyle="round,pad=0,rounding_size=0.02", facecolor=acc, edgecolor="none"))
    ax.text(0.075, 0.77, lbl, color=SLATE, fontsize=9.5, fontweight="bold", va="center")
    ax.text(0.075, 0.44, val, color=NAVY, fontsize=20, fontweight="bold", va="center")
    ax.text(0.075, 0.15, sub, color=SLATE, fontsize=8.8, va="center")

def panel(left, bottom, w, h):
    ax = fig.add_axes([left, bottom, w, h])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(patches.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.018", facecolor=CARD, edgecolor=BORDER, linewidth=1.1))
    return ax

# Panel 1: Monthly Net Sales & Gross Margin Trend
panel(0.025, 0.39, 0.465, 0.328)
fig.text(0.043, 0.688, "Monthly Net Sales & Gross Margin Trend", color=NAVY, fontsize=12.5, fontweight="bold")
fig.text(0.043, 0.668, "Peak net sales: 2026-03 (₹150.4K)  |  Lowest: 2026-01 (₹122.4K)  |  Peak GM: 2026-02 (37.13%)", color=SLATE, fontsize=8.8)

ax1 = fig.add_axes([0.078, 0.438, 0.358, 0.212])
ax1.set_facecolor(CARD)
months = monthly["month"].tolist()
sk = monthly["net_sales"] / 1000.0
gmp = monthly["gross_margin_pct"] * 100.0
bars = ax1.bar(months, sk, width=0.52, color=[BLUE if m == "2026-03" else BLUE_L for m in months], zorder=3)
ax1.set_ylim(0, 265)
ax1.set_yticks([0, 50, 100, 150, 200, 250])
ax1.set_ylabel("Net Sales (₹K)", color=SLATE, fontsize=9, fontweight="bold")
ax1.tick_params(axis="both", labelsize=8.7, colors=SLATE)
ax1.grid(axis="y", linestyle="--", alpha=0.4, color=MUTED, zorder=0)
ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)
ax1.spines["left"].set_color(BORDER); ax1.spines["bottom"].set_color(BORDER)
for b, v in zip(bars, sk):
    ax1.text(b.get_x() + b.get_width()/2, v + 5, f"₹{v:.1f}K", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=NAVY)

ax1r = ax1.twinx()
ax1r.plot(months, gmp, color=AMBER, marker="o", linewidth=2.3, markersize=6, zorder=4)
ax1r.set_ylim(14, 41.5)
ax1r.set_yticks([20, 25, 30, 35, 40])
ax1r.set_ylabel("Gross Margin (%)", color=AMBER, fontsize=9, fontweight="bold")
ax1r.tick_params(axis="y", labelsize=8.6, colors=AMBER)
ax1r.spines["top"].set_visible(False); ax1r.spines["left"].set_visible(False); ax1r.spines["bottom"].set_visible(False)
ax1r.spines["right"].set_color(BORDER)
for i, v in enumerate(gmp):
    ax1r.text(i, v + 1.35, f"{v:.2f}%", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#92400E",
              bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="#FDE68A", linewidth=0.7))

# Panel 2: Category Profitability (Gross Margin % sorted)
panel(0.51, 0.39, 0.465, 0.328)
fig.text(0.528, 0.688, "Category Profitability — Gross Margin & Net Sales", color=NAVY, fontsize=12.5, fontweight="bold")
fig.text(0.528, 0.668, "Home leads both Net Sales (₹190,450) and Gross Margin (36.02%)", color=SLATE, fontsize=8.8)

ax2 = fig.add_axes([0.59, 0.438, 0.35, 0.212])
ax2.set_facecolor(CARD)
yc = np.arange(len(category))
c_bars = ax2.barh(yc, category["gross_margin_pct"]*100, height=0.55,
                  color=[TEAL if c == "Home" else TEAL_L for c in category["category"]], zorder=3)
ax2.set_yticks(yc)
ax2.set_yticklabels(category["category"], fontsize=9.5, fontweight="bold", color=NAVY)
ax2.set_xlim(0, 56)
ax2.set_xlabel("Gross Margin (%)", color=SLATE, fontsize=9, fontweight="bold")
ax2.tick_params(axis="x", labelsize=8.7, colors=SLATE)
ax2.grid(axis="x", linestyle="--", alpha=0.4, color=MUTED, zorder=0)
ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)
ax2.spines["left"].set_color(BORDER); ax2.spines["bottom"].set_color(BORDER)
for b, (_, row) in zip(c_bars, category.iterrows()):
    ax2.text(b.get_width() + 0.9, b.get_y() + b.get_height()/2,
             f"{row['gross_margin_pct']*100:.2f}%  (₹{row['net_sales']:,.0f})",
             va="center", ha="left", fontsize=8.5, fontweight="bold", color=NAVY)

# Panel 3: Regional Comparison
panel(0.025, 0.052, 0.465, 0.315)
fig.text(0.043, 0.338, "Regional Comparison — Net Sales, Margin & Returns", color=NAVY, fontsize=12.5, fontweight="bold")
fig.text(0.043, 0.318, "West leads Net Sales (₹195,320)  |  North leads Margin (36.17%)  |  West lowest returns (6.54%)", color=SLATE, fontsize=8.6)

ax3 = fig.add_axes([0.088, 0.095, 0.368, 0.205])
ax3.set_facecolor(CARD)
yr = np.arange(len(region))
r_bars = ax3.barh(yr, region["net_sales"]/1000.0, height=0.55,
                  color=[INDIGO if r == "West" else INDIGO_L for r in region["region"]], zorder=3)
ax3.set_yticks(yr)
ax3.set_yticklabels(region["region"], fontsize=9.5, fontweight="bold", color=NAVY)
ax3.set_xlim(0, 358)
ax3.set_xlabel("Net Sales (₹K)", color=SLATE, fontsize=9, fontweight="bold")
ax3.tick_params(axis="x", labelsize=8.7, colors=SLATE)
ax3.grid(axis="x", linestyle="--", alpha=0.4, color=MUTED, zorder=0)
ax3.spines["top"].set_visible(False); ax3.spines["right"].set_visible(False)
ax3.spines["left"].set_color(BORDER); ax3.spines["bottom"].set_color(BORDER)
for b, (_, row) in zip(r_bars, region.iterrows()):
    ax3.text(b.get_width() + 5, b.get_y() + b.get_height()/2,
             f"₹{row['net_sales']:,.0f} ({row['gross_margin_pct']*100:.1f}% GM | {row['return_rate']*100:.1f}% Ret)",
             va="center", ha="left", fontsize=8.2, fontweight="bold", color=NAVY)

# Panel 4: Validation Evidence & Reconciliation Log (T01-T06)
p4 = panel(0.51, 0.052, 0.465, 0.315)
fig.text(0.528, 0.338, "Validation Evidence & Reconciliation Audit", color=NAVY, fontsize=12.5, fontweight="bold")
fig.text(0.528, 0.318, "Row audit: 483 valid + 17 quarantined + 25 duplicates = 525 original raw rows", color=SLATE, fontsize=8.6)

val_lines = [
    ("T01", "Normal input & Task 02 match: ₹699,180.00 | 34.99% GM | 8.07% RR", "PASS"),
    ("T02", "Empty input & 2026-05+West+Office no-data slice -> 0 rows, N/A", "PASS"),
    ("T03", "Constraint violation: qty=0 & qty=-3 synthetic rows quarantined", "PASS"),
    ("T04", "Manual subset: North ₹177,930 | 2026-03+North ₹57,480 / ₹18,981.36 GP", "PASS"),
    ("T05", "Zero-sales edge case (2026-02+East+Accessories): 2/2 ret, GM=N/A", "PASS"),
    ("T06", "Reset filters restores baseline: 483 tx, ₹699,180.00 net sales", "PASS"),
]
ys = [0.715, 0.59, 0.465, 0.34, 0.215, 0.09]
for (tid, desc, st), y in zip(val_lines, ys):
    p4.add_patch(patches.FancyBboxPatch((0.035, y - 0.04), 0.075, 0.088, boxstyle="round,pad=0,rounding_size=0.014", facecolor="#E0F2FE", edgecolor="none"))
    p4.text(0.0725, y + 0.004, tid, color=BLUE, fontsize=8.8, fontweight="bold", ha="center", va="center")
    p4.text(0.128, y + 0.004, desc, color=NAVY, fontsize=8.45, va="center")
    p4.add_patch(patches.FancyBboxPatch((0.885, y - 0.04), 0.082, 0.088, boxstyle="round,pad=0,rounding_size=0.014", facecolor="#DCFCE7", edgecolor="none"))
    p4.text(0.926, y + 0.004, st, color=GREEN, fontsize=8.2, fontweight="bold", ha="center", va="center")

# Bottom footer across figure
fig.text(0.025, 0.022,
         "Assumptions: Exact duplicates removed (first kept); invalid dates (10) & missing unit prices (8; 1 overlap) quarantined; "
         "returned rows excluded from sales/cost, retained in return rate.  Synthetic practice data only — no real customer data.",
         color=SLATE, fontsize=8.2)

pdf_path = EV / "Task03_Dashboard_Result_Summary.pdf"
png_path = EV / "task03-dashboard-screenshot.png"
fig.savefig(pdf_path, dpi=300, facecolor=BG)
fig.savefig(png_path, dpi=200, facecolor=BG)
print("Generated:", pdf_path, "and", png_path)
