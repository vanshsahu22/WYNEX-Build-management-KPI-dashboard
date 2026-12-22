from pathlib import Path
import json
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "retail-sales-raw.csv"
OUT_DIR = BASE_DIR / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TASK02_BENCHMARK = {
    "input_rows": 525,
    "exact_duplicates_removed": 25,
    "quarantined_rows": 17,
    "valid_rows": 483,
    "returned_transactions": 39,
    "net_sales": 699180.00,
    "cost_for_net_sales": 454517.12,
    "gross_profit": 244662.88,
    "gross_margin_pct": 244662.88 / 699180.00,
    "return_rate": 39 / 483,
}

CATEGORY_MAP = {
    "electronics": "Electronics",
    "home": "Home",
    "accessories": "Accessories",
    "office": "Office",
}


def prepare_data(df: pd.DataFrame):
    if df is None or df.empty:
        return pd.DataFrame(), pd.DataFrame(), {
            "original_rows": 0,
            "duplicate_copies_removed": 0,
            "after_dedup": 0,
            "invalid_dates": 0,
            "missing_unit_prices": 0,
            "non_positive_qty": 0,
            "overlap_date_price": 0,
            "quarantined_rows": 0,
            "valid_rows": 0,
            "returned_rows": 0,
            "non_returned_rows": 0,
        }

    orig_len = len(df)
    dup_mask = df.duplicated(keep="first")
    dup_count = int(dup_mask.sum())
    dedup = df.loc[~dup_mask].copy()

    parsed_dates = pd.to_datetime(dedup["date"], format="%Y-%m-%d", errors="coerce")
    inv_date = parsed_dates.isna()
    miss_price = pd.to_numeric(dedup["unit_price"], errors="coerce").isna()
    non_pos_qty = pd.to_numeric(dedup["quantity"], errors="coerce").le(0)
    bad = inv_date | miss_price | non_pos_qty

    quarantined = dedup.loc[bad].copy()
    reasons = []
    for idx in quarantined.index:
        r = []
        if inv_date.loc[idx]:
            r.append("invalid_date")
        if miss_price.loc[idx]:
            r.append("missing_unit_price")
        if non_pos_qty.loc[idx]:
            r.append("non_positive_quantity")
        reasons.append(" + ".join(r))
    quarantined["quarantine_reason"] = reasons

    valid = dedup.loc[~bad].copy()
    valid["date"] = pd.to_datetime(valid["date"], format="%Y-%m-%d")
    valid["month"] = valid["date"].dt.to_period("M").astype(str)
    valid["region"] = valid["region"].astype("string").str.strip()
    valid["category"] = (
        valid["category"].astype("string").str.strip().str.casefold().map(CATEGORY_MAP)
    )
    valid["quantity"] = pd.to_numeric(valid["quantity"], errors="raise").astype(int)
    valid["unit_price"] = pd.to_numeric(valid["unit_price"], errors="raise").astype(float)
    valid["unit_cost"] = pd.to_numeric(valid["unit_cost"], errors="raise").astype(float)
    valid["returned"] = pd.to_numeric(valid["returned"], errors="raise").astype(int)

    nonreturn = valid["returned"].eq(0)
    valid["net_sales"] = np.where(nonreturn, valid["quantity"] * valid["unit_price"], 0.0)
    valid["cost_for_net_sales"] = np.where(nonreturn, valid["quantity"] * valid["unit_cost"], 0.0)
    valid["gross_profit"] = np.round(valid["net_sales"] - valid["cost_for_net_sales"], 2)

    valid["net_sales"] = valid["net_sales"].round(2)
    valid["cost_for_net_sales"] = valid["cost_for_net_sales"].round(2)

    audit = {
        "original_rows": orig_len,
        "duplicate_copies_removed": dup_count,
        "after_dedup": len(dedup),
        "invalid_dates": int(inv_date.sum()),
        "missing_unit_prices": int(miss_price.sum()),
        "non_positive_qty": int(non_pos_qty.sum()),
        "overlap_date_price": int((inv_date & miss_price).sum()),
        "quarantined_rows": len(quarantined),
        "valid_rows": len(valid),
        "returned_rows": int(valid["returned"].sum()),
        "non_returned_rows": int(nonreturn.sum()),
    }
    return valid, quarantined, audit


def compute_kpis(df: pd.DataFrame):
    if df.empty:
        return {
            "transaction_count": 0,
            "returned_transactions": 0,
            "non_returned_transactions": 0,
            "net_sales": 0.0,
            "cost_for_net_sales": 0.0,
            "gross_profit": 0.0,
            "gross_margin_pct": None,
            "return_rate": None,
        }
    tx = int(len(df))
    ret = int(df["returned"].sum())
    ns = round(float(df["net_sales"].sum()), 2)
    cost = round(float(df["cost_for_net_sales"].sum()), 2)
    gp = round(float(df["gross_profit"].sum()), 2)
    return {
        "transaction_count": tx,
        "returned_transactions": ret,
        "non_returned_transactions": tx - ret,
        "net_sales": ns,
        "cost_for_net_sales": cost,
        "gross_profit": gp,
        "gross_margin_pct": (gp / ns) if ns != 0 else None,
        "return_rate": (ret / tx) if tx != 0 else None,
    }


def group_kpis(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    g = df.groupby(cols, as_index=False).agg(
        transaction_count=("order_id", "count"),
        returned_transactions=("returned", "sum"),
        net_sales=("net_sales", "sum"),
        cost_for_net_sales=("cost_for_net_sales", "sum"),
        gross_profit=("gross_profit", "sum"),
    )
    g["net_sales"] = g["net_sales"].round(2)
    g["cost_for_net_sales"] = g["cost_for_net_sales"].round(2)
    g["gross_profit"] = g["gross_profit"].round(2)
    g["gross_margin_pct"] = np.where(g["net_sales"].ne(0), g["gross_profit"] / g["net_sales"], np.nan)
    g["return_rate"] = np.where(g["transaction_count"].ne(0), g["returned_transactions"] / g["transaction_count"], np.nan)
    return g


def filter_df(df: pd.DataFrame, month="All", region="All", category="All") -> pd.DataFrame:
    out = df
    if month != "All":
        out = out[out["month"] == month]
    if region != "All":
        out = out[out["region"] == region]
    if category != "All":
        out = out[out["category"] == category]
    return out


def run_validations(raw_df: pd.DataFrame, valid_df: pd.DataFrame, audit: dict) -> list[dict]:
    results = []

    # T01: Normal input & Task 02 benchmark reconciliation
    all_k = compute_kpis(valid_df)
    recon_sum = audit["valid_rows"] + audit["quarantined_rows"] + audit["duplicate_copies_removed"]
    t01_pass = (
        recon_sum == TASK02_BENCHMARK["input_rows"]
        and audit["valid_rows"] == TASK02_BENCHMARK["valid_rows"]
        and audit["quarantined_rows"] == TASK02_BENCHMARK["quarantined_rows"]
        and audit["duplicate_copies_removed"] == TASK02_BENCHMARK["exact_duplicates_removed"]
        and abs(all_k["net_sales"] - TASK02_BENCHMARK["net_sales"]) < 0.01
        and abs(all_k["gross_profit"] - TASK02_BENCHMARK["gross_profit"]) < 0.01
        and all_k["returned_transactions"] == TASK02_BENCHMARK["returned_transactions"]
    )
    results.append({
        "test_id": "T01",
        "test_case": "Normal input & Task 02 reconciliation (All filters)",
        "expected": (
            "525 raw = 483 valid + 17 quarantined + 25 duplicates; "
            "Net Sales=₹699,180.00; Gross Profit=₹244,662.88; GM=34.99%; Return Rate=8.07% (39/483)"
        ),
        "observed": (
            f"{recon_sum} reconciled ({audit['valid_rows']} valid + {audit['quarantined_rows']} quarantined + "
            f"{audit['duplicate_copies_removed']} duplicates); Net Sales=₹{all_k['net_sales']:,.2f}; "
            f"Gross Profit=₹{all_k['gross_profit']:,.2f}; GM={all_k['gross_margin_pct']*100:.2f}%; "
            f"Return Rate={all_k['return_rate']*100:.2f}% ({all_k['returned_transactions']}/{all_k['transaction_count']})"
        ),
        "pass_fail": "PASS" if t01_pass else "FAIL",
        "evidence": "outputs/reconciliation-log.csv & dashboard-validation.xlsx [All row]",
    })

    # T02: Empty input & no-data filter state
    empty_v, empty_q, empty_audit = prepare_data(raw_df.iloc[0:0].copy())
    empty_k = compute_kpis(empty_v)
    nodata_slice = filter_df(valid_df, month="2026-05", region="West", category="Office")
    nodata_k = compute_kpis(nodata_slice)
    t02_pass = (
        empty_audit["valid_rows"] == 0
        and empty_k["net_sales"] == 0.0
        and empty_k["gross_margin_pct"] is None
        and empty_k["return_rate"] is None
        and nodata_k["transaction_count"] == 0
        and nodata_k["gross_margin_pct"] is None
    )
    results.append({
        "test_id": "T02",
        "test_case": "Missing/empty input & natural no-data filter state",
        "expected": "Zero exceptions; tx=0, Net Sales=₹0.00, GM=N/A, Return Rate=N/A for empty CSV and 2026-05+West+Office slice",
        "observed": (
            f"Empty input: tx={empty_k['transaction_count']}, Net Sales=₹{empty_k['net_sales']:.2f}, "
            f"GM={empty_k['gross_margin_pct'] or 'N/A'}, RR={empty_k['return_rate'] or 'N/A'} | "
            f"2026-05+West+Office: tx={nodata_k['transaction_count']}, GM={nodata_k['gross_margin_pct'] or 'N/A'}"
        ),
        "pass_fail": "PASS" if t02_pass else "FAIL",
        "evidence": "build_management_dashboard.py T02 check; Dashboard no-data banner & dashboard-validation.xlsx",
    })

    # T03: Constraint violation (quantity <= 0 synthetic rows)
    synthetic_bad = pd.DataFrame([
        {"order_id": "SYN-0001", "date": "2026-03-15", "region": "North", "category": "Home",
         "quantity": 0, "unit_price": 200.0, "unit_cost": 120.0, "returned": 0},
        {"order_id": "SYN-0002", "date": "2026-04-10", "region": "East", "category": "Office",
         "quantity": -3, "unit_price": 150.0, "unit_cost": 90.0, "returned": 0},
    ])
    combined = pd.concat([raw_df, synthetic_bad], ignore_index=True)
    cv, cq, caudit = prepare_data(combined)
    ck = compute_kpis(cv)
    t03_pass = (
        caudit["non_positive_qty"] == 2
        and caudit["quarantined_rows"] == 19
        and caudit["valid_rows"] == 483
        and abs(ck["net_sales"] - TASK02_BENCHMARK["net_sales"]) < 0.01
    )
    results.append({
        "test_id": "T03",
        "test_case": "Constraint violation (synthetic quantity <= 0 rows)",
        "expected": "Both synthetic rows (qty=0, qty=-3) quarantined; valid count stays 483 and Net Sales stays ₹699,180.00",
        "observed": (
            f"non_positive_qty quarantined={caudit['non_positive_qty']}; total quarantined={caudit['quarantined_rows']}; "
            f"valid={caudit['valid_rows']}; Net Sales=₹{ck['net_sales']:,.2f}"
        ),
        "pass_fail": "PASS" if t03_pass else "FAIL",
        "evidence": "Synthetic test rows SYN-0001 (qty=0) & SYN-0002 (qty=-3) executed in build_management_dashboard.py",
    })

    # T04: Manual subset filter reconciliation (North and 2026-03 + North)
    north = filter_df(valid_df, region="North")
    north_k = compute_kpis(north)
    manual_north_sales = round(float((north.loc[north["returned"] == 0, "quantity"] * north.loc[north["returned"] == 0, "unit_price"]).sum()), 2)
    mn = filter_df(valid_df, month="2026-03", region="North")
    mn_k = compute_kpis(mn)
    manual_mn_sales = round(float((mn.loc[mn["returned"] == 0, "quantity"] * mn.loc[mn["returned"] == 0, "unit_price"]).sum()), 2)
    manual_mn_gp = round(float(((mn.loc[mn["returned"] == 0, "quantity"] * (mn.loc[mn["returned"] == 0, "unit_price"] - mn.loc[mn["returned"] == 0, "unit_cost"]))).sum()), 2)
    t04_pass = (
        abs(north_k["net_sales"] - manual_north_sales) < 0.01
        and abs(mn_k["net_sales"] - manual_mn_sales) < 0.01
        and abs(mn_k["gross_profit"] - manual_mn_gp) < 0.01
    )
    results.append({
        "test_id": "T04",
        "test_case": "Filtered subset reconciliation vs manual calculation",
        "expected": f"North Net Sales=₹{manual_north_sales:,.2f}; 2026-03+North Net Sales=₹{manual_mn_sales:,.2f}, GP=₹{manual_mn_gp:,.2f}",
        "observed": (
            f"North: tx={north_k['transaction_count']}, Net Sales=₹{north_k['net_sales']:,.2f}, GM={north_k['gross_margin_pct']*100:.2f}% | "
            f"2026-03+North: tx={mn_k['transaction_count']}, Net Sales=₹{mn_k['net_sales']:,.2f}, GP=₹{mn_k['gross_profit']:,.2f}"
        ),
        "pass_fail": "PASS" if t04_pass else "FAIL",
        "evidence": "dashboard-validation.xlsx [North & 2026-03 | North rows] + manual row-sum check",
    })

    # T05: Zero-sales all-returned edge case (2026-02 + East + Accessories)
    edge = filter_df(valid_df, month="2026-02", region="East", category="Accessories")
    edge_k = compute_kpis(edge)
    t05_pass = (
        edge_k["transaction_count"] == 2
        and edge_k["returned_transactions"] == 2
        and edge_k["net_sales"] == 0.0
        and edge_k["gross_margin_pct"] is None
        and abs(edge_k["return_rate"] - 1.0) < 1e-9
    )
    results.append({
        "test_id": "T05",
        "test_case": "Zero net sales / 100% return edge case (2026-02+East+Accessories)",
        "expected": "tx=2, returned=2, Net Sales=₹0.00, Gross Margin=N/A (no divide-by-zero), Return Rate=100.00%",
        "observed": (
            f"tx={edge_k['transaction_count']}, returned={edge_k['returned_transactions']}, "
            f"Net Sales=₹{edge_k['net_sales']:.2f}, GM={'N/A' if edge_k['gross_margin_pct'] is None else edge_k['gross_margin_pct']}, "
            f"Return Rate={edge_k['return_rate']*100:.2f}%"
        ),
        "pass_fail": "PASS" if t05_pass else "FAIL",
        "evidence": "outputs/month-region-category-kpis.csv & dashboard-validation.xlsx",
    })

    # T06: Reset filters restores full baseline totals
    _ = filter_df(valid_df, month="2026-03", region="South", category="Home")
    reset_df = filter_df(valid_df, month="All", region="All", category="All")
    reset_k = compute_kpis(reset_df)
    t06_pass = (
        reset_k["transaction_count"] == 483
        and abs(reset_k["net_sales"] - 699180.00) < 0.01
        and abs(reset_k["gross_profit"] - 244662.88) < 0.01
    )
    results.append({
        "test_id": "T06",
        "test_case": "Reset filters restores exact baseline KPIs",
        "expected": "After filtering to 2026-03+South+Home and resetting to All/All/All: tx=483, Net Sales=₹699,180.00, GP=₹244,662.88",
        "observed": f"tx={reset_k['transaction_count']}, Net Sales=₹{reset_k['net_sales']:,.2f}, GP=₹{reset_k['gross_profit']:,.2f}",
        "pass_fail": "PASS" if t06_pass else "FAIL",
        "evidence": "Reset Filters control in management-kpi-dashboard.html & Excel Dashboard Reset instructions",
    })

    return results


def main():
    raw_df = pd.read_csv(RAW_PATH, dtype={"order_id": "string"})
    valid_df, quarantined_df, audit = prepare_data(raw_df)

    # Save CSV outputs
    valid_out = valid_df.copy()
    valid_out["date"] = valid_out["date"].dt.strftime("%Y-%m-%d")
    valid_out.to_csv(OUT_DIR / "kpi-transaction-detail.csv", index=False)
    quarantined_df.to_csv(OUT_DIR / "quarantined-records.csv", index=False)

    recon_rows = [
        ("Original raw rows", audit["original_rows"], "Starting rows in retail-sales-raw.csv"),
        ("Exact duplicate copies removed", audit["duplicate_copies_removed"], "Exact full-row duplicates; first copy retained"),
        ("Rows after exact deduplication", audit["after_dedup"], "Original raw rows minus duplicate copies"),
        ("Invalid dates after deduplication", audit["invalid_dates"], "Strict YYYY-MM-DD parse failures"),
        ("Missing unit prices after deduplication", audit["missing_unit_prices"], "Null unit_price values"),
        ("Non-positive quantities after deduplication", audit["non_positive_qty"], "Constraint check: quantity <= 0"),
        ("Overlap: invalid date and missing price", audit["overlap_date_price"], "Counted once in quarantined union"),
        ("Quarantined rows", audit["quarantined_rows"], "Total rows excluded before KPI calculation"),
        ("Valid cleaned rows", audit["valid_rows"], "Eligible for dashboard KPIs and filters"),
        ("Valid returned transactions", audit["returned_rows"], "Included in return rate; excluded from sales & cost"),
        ("Valid non-returned transactions", audit["non_returned_rows"], "Included in net sales, cost & gross profit"),
        ("Reconciliation check", audit["valid_rows"] + audit["quarantined_rows"] + audit["duplicate_copies_removed"], "Must equal original raw rows (525)"),
    ]
    pd.DataFrame(recon_rows, columns=["item", "count", "explanation"]).to_csv(
        OUT_DIR / "reconciliation-log.csv", index=False
    )

    for fname, cols in {
        "monthly-kpis.csv": ["month"],
        "region-kpis.csv": ["region"],
        "category-kpis.csv": ["category"],
        "month-region-kpis.csv": ["month", "region"],
        "month-category-kpis.csv": ["month", "category"],
        "month-region-category-kpis.csv": ["month", "region", "category"],
    }.items():
        group_kpis(valid_df, cols).to_csv(OUT_DIR / fname, index=False)

    val_results = run_validations(raw_df, valid_df, audit)
    pd.DataFrame(val_results).to_csv(OUT_DIR / "validation-results.csv", index=False)

    # Save JSON payload for offline HTML dashboard verification
    records = valid_out[
        ["order_id", "date", "month", "region", "category", "quantity",
         "unit_price", "unit_cost", "returned", "net_sales", "cost_for_net_sales", "gross_profit"]
    ].to_dict(orient="records")
    payload = {
        "records": records,
        "audit": audit,
        "date_min": valid_out["date"].min(),
        "date_max": valid_out["date"].max(),
        "task02_benchmark": TASK02_BENCHMARK,
        "validations": val_results,
    }
    (OUT_DIR / "dashboard-data.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    all_k = compute_kpis(valid_df)
    print(f"Input={audit['original_rows']} valid={audit['valid_rows']} quarantined={audit['quarantined_rows']} duplicates={audit['duplicate_copies_removed']}")
    print(f"Date range: {valid_out['date'].min()} to {valid_out['date'].max()}")
    print(f"Net Sales=₹{all_k['net_sales']:,.2f} | Cost=₹{all_k['cost_for_net_sales']:,.2f} | GP=₹{all_k['gross_profit']:,.2f} | GM={all_k['gross_margin_pct']*100:.2f}% | Return Rate={all_k['return_rate']*100:.2f}%")
    print("\nValidation Results:")
    for r in val_results:
        print(f"  {r['test_id']} [{r['pass_fail']}] {r['test_case']} -> {r['observed']}")


if __name__ == "__main__":
    main()
