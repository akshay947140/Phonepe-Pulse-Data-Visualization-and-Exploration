"""Phase 1-2: inspect, clean, validate and build processed PhonePe Pulse datasets.

Run:  python src/data_cleaning.py
Outputs: data/processed/*.csv and reports/dataset_inspection_report.md
"""
import json
import sys
import pandas as pd
from config import RAW_FILES, PROCESSED, REPORTS, STATE_TO_REGION

PROCESSED.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)


def load_raw() -> dict:
    """Load every raw CSV; fail loudly if a file or expected column is missing."""
    data = {}
    for name, path in RAW_FILES.items():
        try:
            data[name] = pd.read_csv(path)
        except FileNotFoundError:
            sys.exit(f"Missing raw file: {path}")
    return data


def inspect(data: dict) -> str:
    """Build a markdown inspection report (rows, cols, dtypes, nulls, duplicates, uniques)."""
    lines = ["# Dataset Inspection Report\n"]
    for name, df in data.items():
        lines.append(f"## {name}\n")
        lines.append(f"- Rows: {len(df):,} | Columns: {df.shape[1]}")
        lines.append(f"- Missing values: {int(df.isna().sum().sum())} | Fully duplicated rows: {int(df.duplicated().sum())}")
        lines.append(f"- Years: {sorted(df.year.unique().tolist())} | Quarters: {sorted(df.quarter.unique().tolist())}"
                     f" | Year-quarter periods: {df[['year','quarter']].drop_duplicates().shape[0]}")
        lines.append("\n| Column | Dtype | Unique values |\n|---|---|---|")
        for c in df.columns:
            lines.append(f"| {c} | {df[c].dtype} | {df[c].nunique():,} |")
        lines.append("")
    return "\n".join(lines)


def clean_state(s: pd.Series) -> pd.Series:
    """'andaman-&-nicobar-islands' -> 'Andaman & Nicobar Islands'."""
    return (s.str.strip().str.replace("-&-", " & ", regex=False)
             .str.replace("-", " ", regex=False).str.title()
             .str.replace(" And ", " and ", regex=False))


def clean_district(s: pd.Series) -> pd.Series:
    """Remove the ' district' suffix used by map_* files and title-case names."""
    s = s.str.strip().str.lower().str.replace(r"\s+district$", "", regex=True)
    return s.str.title()


# Delhi districts are named differently in top_transaction/top_user ('central delhi')
# than in map_* ('central district'); align to the map_* spelling.
DISTRICT_ALIASES = {("Delhi", "Central Delhi"): "Central"}


def base_clean(df: pd.DataFrame, has_district: bool) -> pd.DataFrame:
    df = df.drop(columns=["Unnamed: 0"], errors="ignore").copy()  # redundant exported index
    df["state"] = clean_state(df.pop("states"))
    df["year"] = df["year"].astype("int16")
    df["quarter"] = df["quarter"].astype("int8")
    df["period"] = df["year"].astype(str) + "-Q" + df["quarter"].astype(str)
    df["period_end"] = pd.PeriodIndex(df["year"].astype(str) + "Q" + df["quarter"].astype(str), freq="Q").to_timestamp(how="end").normalize()
    df["region"] = df["state"].map(STATE_TO_REGION)
    if has_district:
        df["district"] = clean_district(df["district"])
        df["district"] = [DISTRICT_ALIASES.get((s, d), d) for s, d in zip(df["state"], df["district"])]
    return df


def main():
    raw = load_raw()
    (REPORTS / "dataset_inspection_report.md").write_text(inspect(raw), encoding="utf-8")

    at = base_clean(raw["aggregated_transaction"], False).rename(columns={"trans_type": "transaction_type", "trans_counts": "transaction_count", "amount": "transaction_amount"})
    au = base_clean(raw["aggregated_user"], False).rename(columns={"brand": "device_brand", "user_counts": "brand_user_count", "percentage": "brand_share"})
    mt = base_clean(raw["map_transaction"], True).rename(columns={"trans_counts": "transaction_count", "amount": "transaction_amount"})
    mu = base_clean(raw["map_user"], True)
    tt = base_clean(raw["top_transaction"], True).rename(columns={"trans_counts": "transaction_count", "amount": "transaction_amount"})
    tu = base_clean(raw["top_user"], True)

    unmapped = sorted(set(at.state[at.region.isna()]))
    assert not unmapped, f"States without region mapping: {unmapped}"

    # ---- Validation (no double counting; levels reconcile) ----
    checks = {}
    key = ["state", "year", "quarter"]
    a = at.groupby(key)[["transaction_count", "transaction_amount"]].sum()
    m = mt.groupby(key)[["transaction_count", "transaction_amount"]].sum()
    checks["agg_vs_map_txn_count_equal"] = bool((a.transaction_count == m.transaction_count).all())
    checks["agg_vs_map_txn_amount_max_rel_diff"] = float(((a.transaction_amount - m.transaction_amount).abs() / a.transaction_amount).max())
    u1 = au.groupby(key).brand_user_count.sum()
    u2 = mu.groupby(key).registered_user_counts.sum()
    common = u1.index.intersection(u2.index)
    checks["agg_user_vs_map_user_equal_on_common_periods"] = bool((u1.loc[common] == u2.loc[common]).all())
    checks["periods_missing_in_aggregated_user"] = sorted({f"{y}-Q{q}" for y, q in set(zip(mu.year, mu.quarter)) - set(zip(au.year, au.quarter))})
    # top_* are top-10 subsets of map_* -> verify they match the map_* values
    tm = tt.merge(mt, on=key + ["district"], how="left", suffixes=("", "_map"))
    checks["top_txn_rows_unmatched_to_map"] = int(tm.transaction_count_map.isna().sum())
    checks["top_txn_value_mismatch"] = int((tm.transaction_count != tm.transaction_count_map).sum())
    um = tu.merge(mu, on=key + ["district"], how="left", suffixes=("", "_map"))
    checks["top_user_rows_unmatched_to_map"] = int(um.registered_user_counts_map.isna().sum())
    checks["top_user_value_mismatch"] = int((um.registered_user_counts != um.registered_user_counts_map).sum())
    # users are cumulative: state totals must never decrease over time
    st = mu.groupby(key).registered_user_counts.sum().unstack(["year", "quarter"])
    checks["registered_users_monotonic_non_decreasing"] = bool((st.diff(axis=1).iloc[:, 1:] >= 0).all().all())
    ex = set(zip(mu.state, mu.year, mu.quarter, mu.district)) - set(zip(mt.state, mt.year, mt.quarter, mt.district))
    checks["map_user_rows_without_map_txn"] = len(ex)

    # ---- Processed master tables ----
    mu = mu.rename(columns={"registered_user_counts": "registered_users"})
    tu = tu.rename(columns={"registered_user_counts": "registered_users"})
    state_q = (at.groupby(key + ["region", "period", "period_end"], as_index=False)[["transaction_count", "transaction_amount"]].sum()
                 .merge(mu.groupby(key, as_index=False).registered_users.sum(), on=key, how="left"))
    state_q["avg_transaction_value"] = state_q.transaction_amount / state_q.transaction_count
    district_q = mt.merge(mu[key + ["district", "registered_users"]], on=key + ["district"], how="outer")
    district_q["region"] = district_q["state"].map(STATE_TO_REGION)
    district_q["period"] = district_q.year.astype(str) + "-Q" + district_q.quarter.astype(str)
    district_q["avg_transaction_value"] = district_q.transaction_amount / district_q.transaction_count

    out = {
        "agg_transaction_clean": at, "agg_user_clean": au, "map_transaction_clean": mt,
        "map_user_clean": mu, "top_transaction_clean": tt, "top_user_clean": tu,
        "master_state_quarter": state_q, "master_district_quarter": district_q,
    }
    for name, df in out.items():
        df.to_csv(PROCESSED / f"{name}.csv", index=False)
        print(f"saved {name}.csv  {df.shape}")
    (PROCESSED / "validation_checks.json").write_text(json.dumps(checks, indent=2))
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
