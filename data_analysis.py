"""Phase 3-4: EDA tables + branded charts (PNG) saved to /visualizations and /data/processed/eda.
Run: python src/data_analysis.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import seaborn as sns
import pandas as pd
from config import PROCESSED, VIS, PURPLE, NAVY, LIGHT_GREY, PALETTE, MID_GREY, ACCENT
from kpi_calculations import compute_kpis

EDA = PROCESSED / "eda"
EDA.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.facecolor": "white", "figure.facecolor": "white",
                     "axes.edgecolor": MID_GREY, "axes.titleweight": "bold", "axes.titlecolor": NAVY,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12, "axes.titlelocation": "left"})
fmt_b = mt.FuncFormatter(lambda v, _: f"{v/1e9:.1f}B")
fmt_m = mt.FuncFormatter(lambda v, _: f"{v/1e6:.1f}M")
fmt_cr = mt.FuncFormatter(lambda v, _: f"{v/1e12:.1f}T")


def save(fig, name):
    fig.tight_layout(); fig.savefig(VIS / name, dpi=150); plt.close(fig); print("chart:", name)


def hbar(df, col, label, title, xlabel, name, formatter, color=PURPLE):
    fig, ax = plt.subplots(figsize=(8, 5))
    d = df.sort_values(col)
    ax.barh(d[label], d[col], color=color)
    ax.xaxis.set_major_formatter(formatter); ax.set_xlabel(xlabel); ax.set_ylabel("District" if label == "label" else label.title()); ax.set_title(title, loc="left")
    for i, v in enumerate(d[col]): ax.text(v, i, f" {formatter(v, None)}", va="center", fontsize=8, color=NAVY)
    save(fig, name)


def main():
    k, nq, ny, sq, dq = compute_kpis()
    at = pd.read_csv(PROCESSED / "agg_transaction_clean.csv"); au = pd.read_csv(PROCESSED / "agg_user_clean.csv")
    latest_p = nq.period.iloc[-1]; ly = int(ny.year.max())

    # ---- tables ----
    state = sq.groupby(["state", "region"], as_index=False).agg(transaction_count=("transaction_count", "sum"), transaction_amount=("transaction_amount", "sum"))
    state["avg_transaction_value"] = state.transaction_amount / state.transaction_count
    users_latest = sq[sq.period == latest_p][["state", "registered_users"]]
    state = state.merge(users_latest, on="state")
    state["txn_per_registered_user"] = state.transaction_count / state.registered_users
    state.sort_values("transaction_count", ascending=False).to_csv(EDA / "state_summary.csv", index=False)
    dist = dq.groupby(["state", "district"], as_index=False).agg(transaction_count=("transaction_count", "sum"), transaction_amount=("transaction_amount", "sum"))
    dist = dist.merge(dq[dq.period == latest_p][["state", "district", "registered_users"]], on=["state", "district"], how="left")
    dist.to_csv(EDA / "district_summary.csv", index=False)
    ttype = at.groupby("transaction_type", as_index=False).agg(transaction_count=("transaction_count", "sum"), transaction_amount=("transaction_amount", "sum"))
    ttype["count_share_pct"] = ttype.transaction_count / ttype.transaction_count.sum() * 100
    ttype["amount_share_pct"] = ttype.transaction_amount / ttype.transaction_amount.sum() * 100
    ttype["avg_transaction_value"] = ttype.transaction_amount / ttype.transaction_count
    ttype.to_csv(EDA / "transaction_type_summary.csv", index=False)
    tt_year = at.groupby(["year", "transaction_type"], as_index=False).transaction_count.sum()
    tt_year.to_csv(EDA / "transaction_type_by_year.csv", index=False)
    region = state.groupby("region", as_index=False).agg(transaction_count=("transaction_count", "sum"), transaction_amount=("transaction_amount", "sum"), registered_users=("registered_users", "sum"))
    region["count_share_pct"] = region.transaction_count / region.transaction_count.sum() * 100
    region.to_csv(EDA / "region_summary.csv", index=False)
    season = nq.assign(annual_share=lambda d: d.transaction_count / d.groupby("year").transaction_count.transform("sum") * 100)
    season.pivot(index="year", columns="quarter", values="annual_share").round(2).to_csv(EDA / "quarter_share_of_year_pct.csv")
    brand = au.groupby(["device_brand"], as_index=False).brand_user_count.sum()
    brand_latest = au[au.period == au.period.iloc[-1] if False else au.period == sorted(au.period.unique())[-1]]
    brand_latest.groupby("device_brand", as_index=False).brand_user_count.sum().sort_values("brand_user_count", ascending=False).to_csv(EDA / "device_brand_latest_available.csv", index=False)
    # state YoY (full year 2022 vs 2021) to find growth leaders / laggards
    sy = sq.groupby(["state", "year"]).transaction_count.sum().unstack()
    sg = ((sy[ly] / sy[ly - 1] - 1) * 100).rename("yoy_txn_growth_pct").reset_index()
    sg = sg.merge(state[["state", "region", "transaction_count", "registered_users", "txn_per_registered_user"]], on="state")
    sg.sort_values("yoy_txn_growth_pct", ascending=False).to_csv(EDA / "state_yoy_growth.csv", index=False)

    # ---- charts ----
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(nq.period, nq.transaction_count, color=PURPLE); ax.yaxis.set_major_formatter(fmt_b)
    ax.set_title("Quarterly Transaction Count (India)"); ax.set_xlabel("Quarter"); ax.set_ylabel("Transactions (billions)")
    ax.tick_params(axis="x", rotation=60); save(fig, "01_quarterly_transaction_count.png")

    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(nq.period, nq.transaction_amount, color=NAVY, marker="o"); ax.yaxis.set_major_formatter(fmt_cr)
    ax.set_title("Quarterly Transaction Amount (India)"); ax.set_xlabel("Quarter"); ax.set_ylabel("Amount (INR trillion)")
    ax.tick_params(axis="x", rotation=60); save(fig, "02_quarterly_transaction_amount.png")

    fig, ax = plt.subplots(figsize=(6, 6))
    w, _, at_ = ax.pie(ttype.transaction_count, labels=ttype.transaction_type, autopct="%1.1f%%", colors=PALETTE, pctdistance=0.82, wedgeprops=dict(width=0.38, edgecolor="white"), textprops={"fontsize": 8})
    ax.set_title("Transaction Count by Type (2018-2022)"); save(fig, "03_transaction_type_donut.png")

    top = state.nlargest(10, "transaction_count"); hbar(top, "transaction_count", "state", "Top 10 States by Transaction Count", "Transactions (billions)", "04_top10_states_count.png", fmt_b)
    top = state.nlargest(10, "transaction_amount"); hbar(top, "transaction_amount", "state", "Top 10 States by Transaction Amount", "Amount (INR trillion)", "05_top10_states_amount.png", fmt_cr, NAVY)
    d = dist.assign(label=lambda x: x.district + " (" + x.state + ")")
    hbar(d.nlargest(10, "transaction_count"), "transaction_count", "label", "Top 10 Districts by Transaction Count", "Transactions (billions)", "06_top10_districts_count.png", fmt_b)
    hbar(d.dropna(subset=["registered_users"]).nlargest(10, "registered_users"), "registered_users", "label", f"Top 10 Districts by Registered Users ({latest_p})", "Registered users (millions)", "07_top10_districts_users.png", fmt_m, ACCENT)

    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(nq.period, nq.registered_users, color=PURPLE, marker="o"); ax.yaxis.set_major_formatter(fmt_m)
    ax.set_title("Registered Users - Cumulative (India)"); ax.set_xlabel("Quarter"); ax.set_ylabel("Registered users (millions)")
    ax.tick_params(axis="x", rotation=60); save(fig, "08_registered_users_growth.png")

    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    sns.heatmap(season.pivot(index="year", columns="quarter", values="annual_share"), annot=True, fmt=".1f", cmap="Purples", cbar_kws={"label": "% of annual transactions"}, ax=ax)
    ax.set_title("Quarter Share of Annual Transactions (%)"); ax.set_xlabel("Quarter"); ax.set_ylabel("Year"); save(fig, "09_quarter_share_heatmap.png")

    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.bar(region.region, region.transaction_count, color=PURPLE); ax.yaxis.set_major_formatter(fmt_b)
    ax.set_title("Transactions by Region (analyst-defined grouping)"); ax.set_xlabel("Region"); ax.set_ylabel("Transactions (billions)"); save(fig, "10_region_transactions.png")

    p = tt_year.pivot(index="year", columns="transaction_type", values="transaction_count")
    fig, ax = plt.subplots(figsize=(8, 4.6)); p.plot(kind="bar", stacked=True, ax=ax, color=PALETTE[:p.shape[1]])
    ax.yaxis.set_major_formatter(fmt_b); ax.set_title("Transaction Count by Type and Year"); ax.set_xlabel("Year"); ax.set_ylabel("Transactions (billions)"); ax.legend(title="Type", fontsize=8, frameon=False); plt.setp(ax.get_xticklabels(), rotation=0)
    save(fig, "11_type_by_year_stacked.png")

    bl = pd.read_csv(EDA / "device_brand_latest_available.csv").head(10)
    hbar(bl, "brand_user_count", "device_brand", f"Top 10 Device Brands ({sorted(au.period.unique())[-1]})", "Registered users (millions)", "12_device_brands.png", fmt_m, NAVY)

    yy = ny.dropna(subset=["transaction_count_yoy_pct"])
    fig, ax = plt.subplots(figsize=(7.5, 4.6)); x = range(len(yy)); wd = 0.27
    ax.bar([i - wd for i in x], yy.transaction_count_yoy_pct, wd, label="Transactions", color=PURPLE)
    ax.bar(list(x), yy.transaction_amount_yoy_pct, wd, label="Amount", color=NAVY)
    ax.bar([i + wd for i in x], yy.registered_users_yoy_pct, wd, label="Registered users", color=ACCENT)
    ax.set_xticks(list(x)); ax.set_xticklabels(yy.year); ax.set_title("Year-over-Year Growth (%)"); ax.set_xlabel("Year"); ax.set_ylabel("YoY growth (%)"); ax.legend(frameon=False)
    save(fig, "13_yoy_growth.png")

    s = state.nlargest(15, "transaction_count"); fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.scatter(s.registered_users, s.transaction_count, s=80, color=PURPLE)
    for _, r in s.iterrows(): ax.annotate(r.state, (r.registered_users, r.transaction_count), fontsize=7, xytext=(4, 3), textcoords="offset points")
    ax.xaxis.set_major_formatter(fmt_m); ax.yaxis.set_major_formatter(fmt_b); ax.set_title(f"Users vs Transactions - Top 15 States"); ax.set_xlabel(f"Registered users ({latest_p}, millions)"); ax.set_ylabel("Transactions 2018-2022 (billions)")
    save(fig, "14_users_vs_transactions.png")
    print("EDA tables saved to", EDA)


if __name__ == "__main__":
    main()
