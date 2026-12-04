"""Phase 3: KPI calculations (no double counting).

Rules
- Transactions/amounts are FLOWS: summing across quarters is valid.
- Registered users are a cumulative STOCK: use the latest quarter of the period, never sum quarters.
Run: python src/kpi_calculations.py
"""
import json
import pandas as pd
from config import PROCESSED


def load():
    sq = pd.read_csv(PROCESSED / "master_state_quarter.csv")
    dq = pd.read_csv(PROCESSED / "master_district_quarter.csv")
    return sq, dq


def pct(new, old):
    return (new / old - 1) * 100 if old else float("nan")


def national_quarterly(sq: pd.DataFrame) -> pd.DataFrame:
    """National totals per quarter + QoQ / YoY growth. YoY = (value_t / value_t-4 - 1)."""
    n = (sq.groupby(["year", "quarter", "period"], as_index=False)
           .agg(transaction_count=("transaction_count", "sum"),
                transaction_amount=("transaction_amount", "sum"),
                registered_users=("registered_users", "sum")).sort_values(["year", "quarter"]))
    n["avg_transaction_value"] = n.transaction_amount / n.transaction_count
    for c in ["transaction_count", "transaction_amount", "registered_users"]:
        n[f"{c}_qoq_pct"] = n[c].pct_change(1) * 100
        n[f"{c}_yoy_pct"] = n[c].pct_change(4) * 100
    n["txn_per_registered_user"] = n.transaction_count / n.registered_users
    return n


def national_yearly(nq: pd.DataFrame) -> pd.DataFrame:
    """Annual flows are summed; users use the Q4 (year-end) stock."""
    y = nq.groupby("year").agg(transaction_count=("transaction_count", "sum"),
                               transaction_amount=("transaction_amount", "sum"),
                               registered_users=("registered_users", "last")).reset_index()
    y["avg_transaction_value"] = y.transaction_amount / y.transaction_count
    for c in ["transaction_count", "transaction_amount", "registered_users"]:
        y[f"{c}_yoy_pct"] = y[c].pct_change() * 100
    return y


def cagr(first, last, years):
    return ((last / first) ** (1 / years) - 1) * 100


def compute_kpis():
    sq, dq = load()
    nq, ny = national_quarterly(sq), None
    ny = national_yearly(nq)
    first_y, last_y = int(ny.year.min()), int(ny.year.max())
    span = last_y - first_y
    latest = nq.iloc[-1]
    state_tot = sq.groupby("state").agg(transaction_count=("transaction_count", "sum"),
                                        transaction_amount=("transaction_amount", "sum")).sort_values("transaction_count", ascending=False)
    kpis = {
        "period_covered": f"{nq.period.iloc[0]} to {nq.period.iloc[-1]}",
        "total_transaction_count": int(sq.transaction_count.sum()),
        "total_transaction_amount_inr": float(sq.transaction_amount.sum()),
        "average_transaction_value_inr": float(sq.transaction_amount.sum() / sq.transaction_count.sum()),
        "total_registered_users_latest_quarter": int(latest.registered_users),
        "latest_quarter": latest.period,
        "yoy_transaction_count_latest_full_year_pct": float(ny.transaction_count_yoy_pct.iloc[-1]),
        "yoy_transaction_amount_latest_full_year_pct": float(ny.transaction_amount_yoy_pct.iloc[-1]),
        "yoy_registered_users_latest_full_year_pct": float(ny.registered_users_yoy_pct.iloc[-1]),
        "qoq_transaction_count_latest_pct": float(latest.transaction_count_qoq_pct),
        "qoq_transaction_amount_latest_pct": float(latest.transaction_amount_qoq_pct),
        "qoq_registered_users_latest_pct": float(latest.registered_users_qoq_pct),
        "cagr_years": f"{first_y}-{last_y} ({span} compounding periods, full calendar years)",
        "cagr_transaction_count_pct": float(cagr(ny.transaction_count.iloc[0], ny.transaction_count.iloc[-1], span)),
        "cagr_transaction_amount_pct": float(cagr(ny.transaction_amount.iloc[0], ny.transaction_amount.iloc[-1], span)),
        "cagr_registered_users_year_end_pct": float(cagr(ny.registered_users.iloc[0], ny.registered_users.iloc[-1], span)),
        "top_state_by_count": state_tot.index[0],
        "top_state_by_amount": state_tot.sort_values("transaction_amount", ascending=False).index[0],
        "latest_txn_per_registered_user_per_quarter": float(latest.txn_per_registered_user),
    }
    return kpis, nq, ny, sq, dq


def main():
    kpis, nq, ny, _, _ = compute_kpis()
    nq.to_csv(PROCESSED / "kpi_national_quarterly.csv", index=False)
    ny.to_csv(PROCESSED / "kpi_national_yearly.csv", index=False)
    (PROCESSED / "kpi_summary.json").write_text(json.dumps(kpis, indent=2))
    print(json.dumps(kpis, indent=2))


if __name__ == "__main__":
    main()
