"""Generate static PNG dashboards from data/orders_analytics.csv.

Outputs:
    docs/dashboard_preview.png    - Executive overview dashboard (2025, 24K orders)
    docs/delivery_operations.png  - Delivery SLA, cancellations & partner performance

Usage:
    python scripts/generate_dashboard.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "orders_analytics.csv"
DOCS_DIR = ROOT / "docs"

BG = "#0F1117"
CARD = "#171A23"
BORDER = "#272B38"
ORANGE = "#FC8019"
ORANGE_SOFT = "#FFA14D"
TEAL = "#2DD4BF"
BLUE = "#60A5FA"
AMBER = "#F59E0B"
RED = "#F87171"
SLATE = "#4A5268"
TEXT = "#F3F4F6"
MUTED = "#9CA3AF"
DIM = "#6B7280"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.facecolor": CARD,
        "figure.facecolor": BG,
        "text.color": TEXT,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": TEXT,
    }
)


def rounded_box(fig: plt.Figure, x: float, y: float, w: float, h: float, fc: str = CARD, ec: str = BORDER, lw: float = 1.0, r: float = 0.011) -> None:
    patch = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        transform=fig.transFigure,
        clip_on=False,
    )
    fig.add_artist(patch)


def style_ax(ax: plt.Axes, title: str, subtitle: str = "") -> None:
    ax.set_facecolor(CARD)
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
        spine.set_linewidth(0.9)
    ax.tick_params(length=0)
    ax.set_title(title, loc="left", fontsize=11.0, fontweight="bold", color=TEXT, pad=19 if subtitle else 10)
    if subtitle:
        ax.text(0.0, 1.025, subtitle, transform=ax.transAxes, fontsize=7.6, color=MUTED, va="bottom")


def build_executive_dashboard(df: pd.DataFrame) -> None:
    deliv = df[df["order_status"] == "Delivered"]
    canc = df[df["order_status"] == "Cancelled"]
    total_orders = len(df)
    net_rev = deliv["order_total_inr"].sum()
    aov = deliv["order_total_inr"].mean()
    cancel_rate = len(canc) / total_orders * 100
    on_time_rate = (deliv["delay_min"] <= 0).mean() * 100
    avg_rating = deliv["order_rating"].mean()

    fig = plt.figure(figsize=(16, 9.8), dpi=180, facecolor=BG)

    # Header
    rounded_box(fig, 0.025, 0.895, 0.95, 0.082, fc="#181B25", ec=BORDER, lw=1.1, r=0.012)
    rounded_box(fig, 0.04, 0.913, 0.030, 0.046, fc=ORANGE, ec=ORANGE, lw=0, r=0.008)
    fig.text(0.055, 0.936, "S", fontsize=20, fontweight="bold", color="#FFFFFF", ha="center", va="center")
    fig.text(0.082, 0.946, "Swiggy Order Analytics Dashboard", fontsize=19, fontweight="bold", color=TEXT, va="center")
    fig.text(
        0.082,
        0.916,
        "Full-Year 2025 Performance  •  24,000 Orders  •  180 Restaurants  •  10 Indian Cities  •  Currency: INR (₹)",
        fontsize=9.2,
        color=MUTED,
        va="center",
    )
    rounded_box(fig, 0.785, 0.920, 0.172, 0.034, fc="#162825", ec="#245C54", lw=0.9, r=0.010)
    fig.text(0.871, 0.937, "SYNTHETIC DEMO DATA • FY2025", fontsize=7.6, fontweight="bold", color=TEAL, ha="center", va="center")

    # KPI Row
    kpis = [
        ("NET REVENUE (DELIVERED)", f"₹{net_rev / 1e6:.2f}M", f"Gross ₹{df['order_total_inr'].sum()/1e6:.2f}M incl. cancelled", ORANGE),
        ("TOTAL ORDERS", f"{total_orders:,}", f"{len(deliv):,} delivered ({len(deliv)/total_orders*100:.1f}%)", TEXT),
        ("AVG ORDER VALUE", f"₹{aov:.0f}", "Net total after discounts + fees", TEAL),
        ("CANCELLATION RATE", f"{cancel_rate:.2f}%", f"{len(canc):,} cancelled orders", RED),
        ("ON-TIME SLA (≤ETA)", f"{on_time_rate:.1f}%", f"Avg delivery {deliv['actual_delivery_min'].mean():.1f} min", BLUE),
        ("AVG ORDER RATING", f"{avg_rating:.2f} ★", f"{int(deliv['order_rating'].notna().sum()):,} customer ratings", AMBER),
    ]

    gap = 0.012
    cw = (0.95 - gap * 5) / 6
    for i, (lbl, val, sub, accent) in enumerate(kpis):
        x0 = 0.025 + i * (cw + gap)
        rounded_box(fig, x0, 0.778, cw, 0.098, fc=CARD, ec=BORDER, lw=0.9, r=0.010)
        fig.add_artist(patches.Rectangle((x0 + 0.012, 0.873), cw - 0.024, 0.003, facecolor=accent, edgecolor="none", transform=fig.transFigure))
        fig.text(x0 + cw / 2, 0.852, lbl, fontsize=6.9, fontweight="bold", color=MUTED, ha="center", va="center")
        fig.text(x0 + cw / 2, 0.819, val, fontsize=18.2, fontweight="bold", color=accent if accent != TEXT else TEXT, ha="center", va="center")
        fig.text(x0 + cw / 2, 0.793, sub, fontsize=6.9, color=DIM, ha="center", va="center")

    gs = gridspec.GridSpec(2, 3, left=0.070, right=0.972, top=0.722, bottom=0.085, wspace=0.36, hspace=0.45)

    # 1. Monthly Net Revenue Trend
    ax1 = fig.add_subplot(gs[0, 0])
    monthly = deliv.groupby("order_month").agg(rev=("order_total_inr", "sum"), orders=("order_id", "count"))
    m_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    xs = np.arange(1, 13)
    y_m = monthly["rev"].reindex(xs).to_numpy() / 1e5
    ax1.fill_between(xs, y_m, color=ORANGE, alpha=0.16)
    ax1.plot(xs, y_m, color=ORANGE, linewidth=2.2, marker="o", markersize=4.5)
    peak_m = int(np.argmax(y_m)) + 1
    ax1.annotate(
        f"Peak ₹{y_m.max():.1f}L",
        xy=(peak_m, y_m.max()),
        xytext=(peak_m - 2.3, y_m.max() + 0.55),
        fontsize=7.0,
        color=ORANGE_SOFT,
        fontweight="bold",
        arrowprops={"arrowstyle": "->", "color": ORANGE_SOFT, "lw": 0.9},
    )
    ax1.set_xticks(xs, m_labels, fontsize=7.0)
    ax1.set_ylim(min(y_m) * 0.78, y_m.max() * 1.18)
    ax1.tick_params(axis="y", labelsize=7.0)
    ax1.grid(axis="y", color=BORDER, linewidth=0.5, alpha=0.6)
    style_ax(ax1, "Monthly Net Revenue (INR Lakhs)", "Festive Q4 lift & steady Jul–Aug monsoon orders")

    # 2. Hourly Order Demand Curve (Real Lunch & Dinner Peaks)
    ax2 = fig.add_subplot(gs[0, 1])
    hourly = df.groupby("order_hour")["order_id"].count().reindex(range(24), fill_value=0)
    ax2.fill_between(hourly.index, hourly.values, color=TEAL, alpha=0.14)
    ax2.plot(hourly.index, hourly.values, color=TEAL, linewidth=2.2, marker="o", markersize=3.5)
    ax2.annotate("Lunch\n(13h)", xy=(13, hourly.loc[13]), xytext=(9.2, hourly.loc[13] + 150), fontsize=6.8, color=TEXT, ha="center", arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 0.8})
    ax2.annotate("Dinner\n(20h)", xy=(20, hourly.loc[20]), xytext=(20.2, hourly.loc[20] + 240), fontsize=6.8, color=TEXT, ha="center", arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 0.8})
    ax2.set_xticks(range(0, 24, 4), [f"{h:02d}h" for h in range(0, 24, 4)], fontsize=7.0)
    ax2.set_ylim(0, hourly.max() * 1.24)
    ax2.tick_params(axis="y", labelsize=7.0)
    ax2.grid(axis="y", color=BORDER, linewidth=0.5, alpha=0.6)
    style_ax(ax2, "Hourly Order Demand (24h)", "Strong lunch (12–14h) and dinner (19–21h) peaks")

    # 3. Revenue by Cuisine
    ax3 = fig.add_subplot(gs[0, 2])
    cuis = deliv.groupby("cuisine")["order_total_inr"].sum().sort_values(ascending=True) / 1e6
    cols3 = [ORANGE if i == len(cuis) - 1 else ORANGE_SOFT if i >= len(cuis) - 3 else SLATE for i in range(len(cuis))]
    ax3.barh(cuis.index, cuis.values, color=cols3, height=0.62)
    for i, v in enumerate(cuis.values):
        ax3.text(v + 0.04, i, f"₹{v:.2f}M", va="center", fontsize=7.2, color=TEXT)
    ax3.set_xlim(0, cuis.max() * 1.28)
    ax3.set_xticks([])
    ax3.tick_params(axis="y", labelsize=7.5)
    style_ax(ax3, "Net Revenue by Cuisine", "Delivered order totals across 6 cuisine categories")

    # 4. Orders by City (All 10)
    ax4 = fig.add_subplot(gs[1, 0])
    city = df.groupby("city")["order_id"].count().sort_values(ascending=True)
    cols4 = [ORANGE if i == len(city) - 1 else ORANGE_SOFT if i >= len(city) - 3 else SLATE for i in range(len(city))]
    ax4.barh(city.index, city.values, color=cols4, height=0.66)
    for i, v in enumerate(city.values):
        ax4.text(v + 60, i, f"{v:,} ({v/total_orders*100:.1f}%)", va="center", fontsize=6.8, color=TEXT)
    ax4.set_xlim(0, city.max() * 1.36)
    ax4.set_xticks([])
    ax4.tick_params(axis="y", labelsize=7.4)
    style_ax(ax4, "Orders by City (All 10)", "Matched customer, restaurant & partner geography")

    # 5. Top 8 Dishes by Order Count
    ax5 = fig.add_subplot(gs[1, 1])
    dishes = df.groupby("dish_name")["order_id"].count().sort_values(ascending=False).head(8).sort_values(ascending=True)
    short_d = [d.replace("Boneless Chicken ", "Boneless Ch. ").replace("Hyderabadi Dum ", "Hyd. Dum ").replace("Malabar Parotta ", "Malabar ").replace("Mumbai Vada Pav (2 pcs)", "Vada Pav (2 pcs)") for d in dishes.index]
    cols5 = [TEAL if i >= len(dishes) - 3 else SLATE for i in range(len(dishes))]
    ax5.barh(short_d, dishes.values, color=cols5, height=0.64)
    for i, v in enumerate(dishes.values):
        ax5.text(v + 25, i, f"{v:,}", va="center", fontsize=7.0, color=TEXT)
    ax5.set_xlim(0, dishes.max() * 1.22)
    ax5.set_xticks([])
    ax5.tick_params(axis="y", labelsize=6.9)
    style_ax(ax5, "Top 8 Dishes by Order Volume", "Order frequency across 20 menu items")

    # 6. Weekday vs Weekend & Payment Split (Donut + Payments inline)
    ax6 = fig.add_subplot(gs[1, 2])
    wd = int((df["day_type"] == "Weekday").sum())
    we = int((df["day_type"] == "Weekend").sum())
    wd_days = df.loc[df["day_type"] == "Weekday", "order_date"].nunique()
    we_days = df.loc[df["day_type"] == "Weekend", "order_date"].nunique()
    ax6.pie(
        [wd, we],
        startangle=90,
        counterclock=False,
        colors=[ORANGE, TEAL],
        wedgeprops={"width": 0.36, "edgecolor": CARD, "linewidth": 2.4},
        radius=0.88,
    )
    ax6.text(0, 0.05, f"{we/we_days/(wd/wd_days):.2f}x", ha="center", va="center", fontsize=14.5, fontweight="bold", color=TEAL)
    ax6.text(0, -0.15, "WEEKEND LIFT", ha="center", va="center", fontsize=6.0, fontweight="bold", color=MUTED)
    ax6.text(-0.98, -1.08, f"● Weekday  {wd:,} ({wd/total_orders*100:.1f}%)  •  {wd/wd_days:.1f}/day", fontsize=7.1, color=ORANGE, fontweight="bold", ha="left", va="center")
    ax6.text(-0.98, -1.26, f"● Weekend  {we:,} ({we/total_orders*100:.1f}%)  •  {we/we_days:.1f}/day", fontsize=7.1, color=TEAL, fontweight="bold", ha="left", va="center")
    ax6.set_ylim(-1.38, 1.00)
    ax6.set_aspect("equal")
    style_ax(ax6, "Weekday vs. Weekend Demand", "Daily order intensity comparison (Sat–Sun vs Mon–Fri)")

    fig.text(0.025, 0.022, "Built from data/orders_analytics.csv  •  Synthetic FY2025 demo dataset generated via scripts/generate_data.py", fontsize=7.6, color=DIM)
    fig.text(0.975, 0.022, "swiggy-order-analytics-dashboard", fontsize=7.6, color=MUTED, ha="right", fontweight="bold")

    out = DOCS_DIR / "dashboard_preview.png"
    fig.savefig(out, dpi=180, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {out} ({out.stat().st_size / 1e3:.1f} KB)")


def build_operations_dashboard(df: pd.DataFrame) -> None:
    deliv = df[df["order_status"] == "Delivered"].copy()
    canc = df[df["order_status"] == "Cancelled"].copy()

    fig = plt.figure(figsize=(15.5, 9.0), dpi=170, facecolor=BG)
    fig.text(0.035, 0.948, "Delivery Operations, SLA & Cancellation Analysis (FY2025)", fontsize=17.5, fontweight="bold", color=TEXT)
    fig.text(0.035, 0.916, "Actual vs. expected delivery times, peak & monsoon impacts, cancellation drivers, and partner delay leaderboard", fontsize=9.2, color=MUTED)

    gs = gridspec.GridSpec(2, 2, left=0.128, right=0.962, top=0.840, bottom=0.100, wspace=0.33, hspace=0.45)

    # A. Delay Distribution
    ax1 = fig.add_subplot(gs[0, 0])
    vals = deliv["delay_min"].clip(-25, 40)
    ax1.hist(vals, bins=32, color=BLUE, alpha=0.82, edgecolor=BG, linewidth=0.5)
    ax1.axvline(0, color=TEAL, linestyle="--", linewidth=1.8, label="On-time threshold (0 min)")
    ax1.axvline(deliv["delay_min"].mean(), color=ORANGE, linestyle=":", linewidth=1.8, label=f"Mean: {deliv['delay_min'].mean():+.1f} min")
    ax1.set_xlabel("Delivery Delay (Actual − Expected, minutes)", fontsize=8.0)
    ax1.set_ylabel("Delivered Orders", fontsize=8.0)
    ax1.legend(loc="upper right", frameon=False, fontsize=7.6, labelcolor=TEXT)
    style_ax(ax1, "A. Delivery Delay Distribution", f"{(deliv['delay_min']<=0).mean()*100:.1f}% delivered on time or early")

    # B. Late Rate by Month & Monsoon
    ax2 = fig.add_subplot(gs[0, 1])
    m_late = deliv.groupby("order_month")["is_delayed"].mean() * 100
    m_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    bar_cols = [RED if m in (6, 7, 8, 9) else TEAL for m in m_late.index]
    bars = ax2.bar(m_labels, m_late.values, color=bar_cols, width=0.60)
    for b, v in zip(bars, m_late.values):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.0f}%", ha="center", va="bottom", fontsize=6.8, color=TEXT)
    ax2.set_ylim(0, m_late.max() * 1.24)
    ax2.set_ylabel("Late Delivery Rate (%)", fontsize=8.0)
    ax2.tick_params(axis="x", labelsize=7.2)
    style_ax(ax2, "B. Monthly Late Rate (>ETA)", "Red bars mark monsoon season (Jun–Sep)")

    # C. Cancellation Reasons
    ax3 = fig.add_subplot(gs[1, 0])
    reasons = canc["cancel_reason"].value_counts().sort_values(ascending=True)
    ax3.barh(reasons.index, reasons.values, color=RED, alpha=0.88, height=0.58)
    for i, v in enumerate(reasons.values):
        ax3.text(v + 8, i, f"{v:,} ({v/len(canc)*100:.1f}%)", va="center", fontsize=7.4, color=TEXT)
    ax3.set_xlim(0, reasons.max() * 1.32)
    ax3.set_xticks([])
    ax3.tick_params(axis="y", labelsize=7.8)
    style_ax(ax3, "C. Cancellation Drivers", f"{len(canc):,} cancelled orders ({len(canc)/len(df)*100:.2f}% overall; delivery_time = NULL)")

    # D. Top 10 Partners by Delayed Orders
    ax4 = fig.add_subplot(gs[1, 1])
    pt = (
        deliv.groupby(["partner_id", "partner_name"])
        .agg(total=("order_id", "count"), late=("is_delayed", "sum"), avg_delay=("delay_min", "mean"))
        .reset_index()
        .sort_values(["late", "avg_delay"], ascending=[False, False])
        .head(10)
        .sort_values(["late", "avg_delay"], ascending=[True, True])
    )
    labels_p = [f"{r.partner_name} ({r.partner_id})" for r in pt.itertuples(index=False)]
    cols_p = [RED if i >= 7 else ORANGE_SOFT for i in range(len(pt))]
    ax4.barh(labels_p, pt["late"], color=cols_p, height=0.64)
    for i, r in enumerate(pt.itertuples(index=False)):
        ax4.text(r.late + 0.5, i, f"{int(r.late)}/{int(r.total)} ({r.late/r.total*100:.0f}%)", va="center", fontsize=6.9, color=TEXT)
    ax4.set_xlim(0, pt["late"].max() * 1.30)
    ax4.set_xticks([])
    ax4.tick_params(axis="y", labelsize=7.1)
    style_ax(ax4, "D. Top 10 Partners by Late Deliveries", "Exact count of orders exceeding expected delivery time")

    fig.text(0.035, 0.024, "Built from data/orders_analytics.csv  •  Synthetic FY2025 demo dataset", fontsize=7.6, color=DIM)
    fig.text(0.962, 0.024, "swiggy-order-analytics-dashboard", fontsize=7.6, color=MUTED, ha="right", fontweight="bold")

    out = DOCS_DIR / "delivery_operations.png"
    fig.savefig(out, dpi=170, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {out} ({out.stat().st_size / 1e3:.1f} KB)")


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PATH)
    build_executive_dashboard(df)
    build_operations_dashboard(df)


if __name__ == "__main__":
    main()
