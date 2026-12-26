"""Build and execute notebooks/swiggy_eda.ipynb from data/orders_analytics.csv.

Usage:
    python scripts/build_notebook.py
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"


def build_notebook() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    nb.cells = [
        nbf.v4.new_markdown_cell(
            """# Swiggy Order Analytics — Exploratory Data Analysis (FY2025)

End-to-end exploratory analysis of **24,000 synthetic orders** across **180 restaurants**, **420 delivery partners**, and **10 Indian cities** (`2025-01-01` to `2025-12-31`)."""
        ),
        nbf.v4.new_code_cell(
            """from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 4.0)
plt.rcParams["figure.dpi"] = 120

DATA = Path("..") / "data"
orders = pd.read_csv(DATA / "orders.csv")
customers = pd.read_csv(DATA / "customers.csv")
restaurants = pd.read_csv(DATA / "restaurants.csv")
partners = pd.read_csv(DATA / "delivery_partners.csv")
df = pd.read_csv(DATA / "orders_analytics.csv")

for label, frame in [("orders", orders), ("customers", customers), ("restaurants", restaurants), ("partners", partners)]:
    print(f"{label:12s}: rows={len(frame):6,}, cols={frame.shape[1]:2d}, dup_rows={int(frame.duplicated().sum())}")
print("\\nNulls in orders.csv (expected only on cancelled deliveries / optional ratings):")
print(orders.isna().sum()[orders.isna().sum() > 0].to_string())"""
        ),
        nbf.v4.new_markdown_cell("## 1. Executive KPIs"),
        nbf.v4.new_code_cell(
            """deliv = df[df["order_status"] == "Delivered"]
canc = df[df["order_status"] == "Cancelled"]

kpis = pd.DataFrame({
    "Metric": [
        "Total Orders", "Delivered Orders", "Cancelled Orders",
        "Net Revenue (INR)", "Gross Order Value (INR)", "Avg Order Value (Net)",
        "Avg Delivery Time (min)", "On-Time SLA (<=ETA)", "Avg Order Rating"
    ],
    "Value": [
        f"{len(df):,}",
        f"{len(deliv):,} ({len(deliv)/len(df)*100:.2f}%)",
        f"{len(canc):,} ({len(canc)/len(df)*100:.2f}%)",
        f"₹{deliv['order_total_inr'].sum():,.2f}",
        f"₹{df['order_total_inr'].sum():,.2f}",
        f"₹{deliv['order_total_inr'].mean():,.2f}",
        f"{deliv['actual_delivery_min'].mean():.1f}",
        f"{(deliv['delay_min'] <= 0).mean()*100:.2f}%",
        f"{deliv['order_rating'].mean():.2f} / 5.0",
    ]
})
kpis"""
        ),
        nbf.v4.new_markdown_cell("## 2. Seasonality & Hourly Demand"),
        nbf.v4.new_code_cell(
            """fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.8))

monthly = deliv.groupby("order_month")["order_total_inr"].sum() / 1e5
axes[0].plot(monthly.index, monthly.values, marker="o", color="#FC8019", linewidth=2)
axes[0].set_title("Monthly Net Revenue (INR Lakhs)")
axes[0].set_xticks(range(1, 13))
axes[0].set_xlabel("Month (2025)")
axes[0].set_ylabel("INR Lakhs")

hourly = df.groupby("order_hour")["order_id"].count()
axes[1].fill_between(hourly.index, hourly.values, color="#2DD4BF", alpha=0.22)
axes[1].plot(hourly.index, hourly.values, marker="o", color="#2DD4BF", linewidth=2)
axes[1].set_title("Hourly Order Volume (Lunch & Dinner Peaks)")
axes[1].set_xlabel("Hour of Day (24h)")
axes[1].set_ylabel("Orders")

plt.tight_layout()
plt.show()"""
        ),
        nbf.v4.new_markdown_cell("## 3. Cuisine, City & Menu Performance"),
        nbf.v4.new_code_cell(
            """print("=== Net Revenue by Cuisine ===")
print(deliv.groupby("cuisine").agg(orders=("order_id", "count"), net_rev=("order_total_inr", "sum"), avg_rating=("order_rating", "mean")).sort_values("net_rev", ascending=False).round(2).to_string())

print("\\n=== City Summary ===")
city_tbl = df.groupby("city").agg(
    orders=("order_id", "count"),
    net_rev=("net_revenue_inr", "sum"),
    cancel_pct=("order_status", lambda s: round((s=="Cancelled").mean()*100, 2)),
    on_time_pct=("delay_min", lambda s: round((s.dropna()<=0).mean()*100, 2)),
).sort_values("orders", ascending=False)
print(city_tbl.round(2).to_string())

print("\\n=== Top 10 Dishes ===")
print(df.groupby("dish_name").agg(orders=("order_id", "count"), units=("quantity", "sum"), net_rev=("net_revenue_inr", "sum")).sort_values("orders", ascending=False).head(10).round(2).to_string())"""
        ),
        nbf.v4.new_markdown_cell("## 4. Delivery Operations, Monsoon Impact & Cancellations"),
        nbf.v4.new_code_cell(
            """print("=== Cancellation Reasons ===")
print(canc["cancel_reason"].value_counts().to_frame("count").assign(pct=lambda x: (x["count"]/len(canc)*100).round(2)).to_string())

print("\\n=== Late Rate: Peak vs Off-Peak ===")
peak_mask = deliv["order_hour"].isin([12, 13, 19, 20, 21])
print(f"Peak hours (12-13, 19-21): {(deliv.loc[peak_mask, 'delay_min']>0).mean()*100:.1f}% late | avg delay {deliv.loc[peak_mask, 'delay_min'].mean():+.1f} min")
print(f"Off-peak hours:            {(deliv.loc[~peak_mask, 'delay_min']>0).mean()*100:.1f}% late | avg delay {deliv.loc[~peak_mask, 'delay_min'].mean():+.1f} min")

print("\\n=== Membership Tier Comparison ===")
print(df.groupby("membership_tier").agg(orders=("order_id", "count"), aov=("order_total_inr", "mean"), avg_discount=("discount_inr", "mean"), avg_fee=("delivery_fee_inr", "mean")).round(2).to_string())

fig, ax = plt.subplots(figsize=(9.5, 3.5))
m_late = deliv.groupby("order_month")["is_delayed"].mean() * 100
colors = ["#F87171" if m in (6, 7, 8, 9) else "#2DD4BF" for m in m_late.index]
ax.bar(m_late.index, m_late.values, color=colors, width=0.62)
ax.set_xticks(range(1, 13))
ax.set_title("Monthly Late Delivery Rate (>ETA) — Red = Monsoon (Jun–Sep)")
ax.set_xlabel("Month (2025)")
ax.set_ylabel("Late Rate (%)")
plt.tight_layout()
plt.show()"""
        ),
        nbf.v4.new_markdown_cell(
            """## 5. Rating vs. Delivery Delay"""
        ),
        nbf.v4.new_code_cell(
            """delay_bins = pd.cut(deliv["delay_min"], bins=[-30, -5, 0, 5, 10, 20, 100], labels=["<-5m", "-5 to 0m", "1 to 5m", "6 to 10m", "11 to 20m", ">20m"])
rating_by_delay = deliv.groupby(delay_bins, observed=False)["order_rating"].agg(["count", "mean"]).round(2)
print(rating_by_delay.to_string())
print("\\nTop 5 Delivery Partners by Late Order Count:")
print(deliv.groupby(["partner_id", "partner_name"]).agg(delivered=("order_id", "count"), late=("is_delayed", "sum"), avg_delay=("delay_min", "mean")).sort_values(["late", "avg_delay"], ascending=[False, False]).head(5).round(1).to_string())"""
        ),
    ]
    return nb


def main() -> None:
    NB_DIR.mkdir(parents=True, exist_ok=True)
    nb = build_notebook()
    ep = ExecutePreprocessor(timeout=120, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": str(NB_DIR)}})
    out = NB_DIR / "swiggy_eda.ipynb"
    nbf.write(nb, out)
    print(f"Wrote executed notebook: {out} ({out.stat().st_size / 1e3:.1f} KB)")


if __name__ == "__main__":
    main()
