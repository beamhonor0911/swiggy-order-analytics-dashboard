"""Generate clean Power BI-style static PNG reports from data/orders_analytics.csv."""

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

# Swiggy corporate light palette (matching Power BI Desktop defaults)
CANVAS = "#F3F4F6"
CARD = "#FFFFFF"
BORDER = "#E1E4EA"
SHADOW = "#E7EAF0"
ORANGE = "#FC8019"
ORANGE_TINT = "#FDE8D7"
CHARCOAL = "#282C3F"
SLATE = "#686B78"
MUTED = "#7E8290"
GRID = "#ECEEF2"
GREEN = "#1BA672"
RED = "#D94452"
BAR_NEUTRAL = "#C9CDD6"

plt.rcParams.update(
    {
        "font.family": "Segoe UI",
        "axes.facecolor": CARD,
        "figure.facecolor": CANVAS,
        "text.color": CHARCOAL,
        "axes.labelcolor": SLATE,
        "xtick.color": SLATE,
        "ytick.color": CHARCOAL,
    }
)


def draw_card(fig: plt.Figure, x: float, y: float, w: float, h: float, fc: str = CARD, ec: str = BORDER, lw: float = 0.85, r: float = 0.006, shadow: bool = True, z: int = 1) -> None:
    if shadow:
        sh = patches.FancyBboxPatch(
            (x + 0.0012, y - 0.0022), w, h,
            boxstyle=f"round,pad=0,rounding_size={r}",
            facecolor=SHADOW, edgecolor="none",
            transform=fig.transFigure, zorder=max(0, z - 1),
        )
        fig.add_artist(sh)
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw,
        transform=fig.transFigure, zorder=z,
    )
    fig.add_artist(box)


def clean_ax(ax: plt.Axes, title: str, right_note: str = "") -> None:
    ax.set_facecolor(CARD)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#D5D9E2")
        ax.spines[side].set_linewidth(0.75)
    ax.tick_params(length=0, pad=5)
    ax.set_title(title, loc="left", fontsize=10.2, fontweight="bold", color=CHARCOAL, pad=10)
    if right_note:
        ax.text(1.0, 1.03, right_note, transform=ax.transAxes, ha="right", va="bottom", fontsize=7.6, color=MUTED)


def draw_header_bar(fig: plt.Figure, title: str, subtitle: str, active_tab: str) -> None:
    # Full-width white top bar with thin Swiggy orange left rail
    fig.add_artist(patches.Rectangle((0, 0.905), 1.0, 0.095, facecolor=CARD, edgecolor="none", transform=fig.transFigure, zorder=2))
    fig.add_artist(patches.Rectangle((0, 0.905), 1.0, 0.002, facecolor=BORDER, edgecolor="none", transform=fig.transFigure, zorder=3))
    fig.add_artist(patches.Rectangle((0, 0.905), 0.006, 0.095, facecolor=ORANGE, edgecolor="none", transform=fig.transFigure, zorder=4))

    # Minimal Swiggy pin mark
    fig.text(0.024, 0.957, "Swiggy", fontsize=16, fontweight="bold", color=ORANGE, va="center", zorder=5)
    fig.add_artist(patches.Rectangle((0.088, 0.931), 0.0012, 0.050, facecolor="#D5D9E2", edgecolor="none", transform=fig.transFigure, zorder=5))
    fig.text(0.098, 0.962, title, fontsize=13.5, fontweight="bold", color=CHARCOAL, va="center", zorder=5)
    fig.text(0.098, 0.934, subtitle, fontsize=8.0, color=MUTED, va="center", zorder=5)

    # Power BI-style dropdown slicers along top right
    slicers = [("Year", "2025"), ("City", "All"), ("Cuisine", "All"), ("Status", "All")]
    sx = 0.618
    for lbl, val in slicers:
        draw_card(fig, sx, 0.927, 0.086, 0.050, fc="#FAFAFB", ec="#D5D9E2", lw=0.8, r=0.004, shadow=False, z=4)
        fig.text(sx + 0.008, 0.964, lbl, fontsize=6.4, color=MUTED, va="center", zorder=5)
        fig.text(sx + 0.008, 0.941, val, fontsize=8.0, fontweight="bold", color=CHARCOAL, va="center", zorder=5)
        # Small vector chevron (avoids missing Segoe UI triangle glyph)
        tri = patches.Polygon(
            [(sx + 0.070, 0.944), (sx + 0.078, 0.944), (sx + 0.074, 0.938)],
            closed=True, facecolor=SLATE, edgecolor="none", transform=fig.transFigure, zorder=5,
        )
        fig.add_artist(tri)
        sx += 0.092

    # Bottom Power BI page tab strip
    fig.add_artist(patches.Rectangle((0, 0), 1.0, 0.038, facecolor=CARD, edgecolor="none", transform=fig.transFigure, zorder=2))
    fig.add_artist(patches.Rectangle((0, 0.038), 1.0, 0.0015, facecolor=BORDER, edgecolor="none", transform=fig.transFigure, zorder=3))
    tabs = [("Overview", 0.022, 0.076), ("Delivery & SLA", 0.102, 0.102)]
    for name, tx, tw in tabs:
        is_active = name == active_tab
        if is_active:
            fig.add_artist(patches.Rectangle((tx, 0.002), tw, 0.035, facecolor="#F3F4F6", edgecolor="none", transform=fig.transFigure, zorder=3))
            fig.add_artist(patches.Rectangle((tx, 0.001), tw, 0.0038, facecolor=ORANGE, edgecolor="none", transform=fig.transFigure, zorder=4))
        fig.text(tx + tw / 2, 0.019, name, fontsize=7.8, fontweight="bold" if is_active else "normal",
                 color=CHARCOAL if is_active else MUTED, ha="center", va="center", zorder=5)
    fig.text(0.978, 0.019, "FY2025 synthetic dataset  •  24,000 orders  •  INR (₹)", fontsize=7.2, color=MUTED, ha="right", va="center", zorder=5)


def build_executive_dashboard(df: pd.DataFrame) -> None:
    deliv = df[df["order_status"] == "Delivered"]
    canc = df[df["order_status"] == "Cancelled"]
    total = len(df)
    net_rev = deliv["order_total_inr"].sum()
    gross_rev = df["order_total_inr"].sum()
    aov = deliv["order_total_inr"].mean()
    cancel_pct = len(canc) / total * 100
    on_time_pct = (deliv["delay_min"] <= 0).mean() * 100
    avg_rating = deliv["order_rating"].mean()

    fig = plt.figure(figsize=(16, 9.2), dpi=165, facecolor=CANVAS)
    draw_header_bar(fig, "Order & Revenue Overview", "Jan – Dec 2025  •  180 restaurants across 10 cities", "Overview")

    # KPI Cards
    kpis = [
        ("Net Revenue", f"₹{net_rev / 1e6:.2f}M", f"Gross ₹{gross_rev / 1e6:.2f}M incl. cancelled", CHARCOAL),
        ("Total Orders", f"{total:,}", f"{len(deliv):,} delivered ({len(deliv)/total*100:.1f}%)", CHARCOAL),
        ("Avg Order Value", f"₹{aov:.0f}", "Delivered net basket", CHARCOAL),
        ("Cancellation Rate", f"{cancel_pct:.2f}%", f"{len(canc):,} cancelled orders", RED),
        ("On-Time Delivery", f"{on_time_pct:.1f}%", f"Avg {deliv['actual_delivery_min'].mean():.1f} min actual", CHARCOAL),
        ("Customer Rating", f"{avg_rating:.2f} / 5", f"{int(deliv['order_rating'].notna().sum()):,} ratings submitted", GREEN),
    ]
    gap = 0.011
    cw = (0.956 - gap * 5) / 6
    for i, (lbl, val, sub, val_col) in enumerate(kpis):
        x0 = 0.022 + i * (cw + gap)
        draw_card(fig, x0, 0.774, cw, 0.110, r=0.005)
        fig.text(x0 + 0.014, 0.858, lbl, fontsize=8.0, color=SLATE, va="center", zorder=3)
        fig.text(x0 + 0.014, 0.822, val, fontsize=18.5, fontweight="bold", color=val_col, va="center", zorder=3)
        fig.text(x0 + 0.014, 0.790, sub, fontsize=7.0, color=MUTED, va="center", zorder=3)

    # Background white card containers for the 2x3 visual grid
    top_cards = [(0.022, 0.422, 0.340, 0.332), (0.373, 0.422, 0.305, 0.332), (0.689, 0.422, 0.289, 0.332)]
    bot_cards = [(0.022, 0.060, 0.305, 0.342), (0.338, 0.060, 0.340, 0.342), (0.689, 0.060, 0.289, 0.342)]
    for x, y, w, h in top_cards + bot_cards:
        draw_card(fig, x, y, w, h, r=0.005)

    # 1. Monthly Net Revenue (bar + slight line feel typical of Power BI)
    ax1 = fig.add_axes([0.056, 0.466, 0.290, 0.242], zorder=3)
    m_rev = deliv.groupby("order_month")["order_total_inr"].sum().reindex(range(1, 13)) / 1e5
    m_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    bar_c = [ORANGE if v == m_rev.max() else "#F6AD70" if m in (10, 11, 12) else BAR_NEUTRAL for m, v in zip(m_rev.index, m_rev.values)]
    bars = ax1.bar(m_labels, m_rev.values, color=bar_c, width=0.64, zorder=3)
    ax1.axhline(m_rev.mean(), color=SLATE, linestyle="--", linewidth=0.9, zorder=4)
    peak_i = int(np.argmax(m_rev.values))
    ax1.text(peak_i, m_rev.values[peak_i] + 0.14, f"₹{m_rev.values[peak_i]:.1f}L", fontsize=6.7, fontweight="bold", color=ORANGE, ha="center")
    ax1.set_ylim(0, m_rev.max() * 1.20)
    ax1.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    ax1.tick_params(axis="x", labelsize=7.0)
    ax1.tick_params(axis="y", labelsize=7.0)
    ax1.spines["left"].set_visible(False)
    clean_ax(ax1, "Net Revenue by Month", f"INR Lakhs  •  Avg ₹{m_rev.mean():.1f}L")

    # 2. Orders by Hour
    ax2 = fig.add_axes([0.404, 0.466, 0.256, 0.242], zorder=3)
    hourly = df.groupby("order_hour")["order_id"].count().reindex(range(24), fill_value=0)
    ax2.fill_between(hourly.index, hourly.values, color=ORANGE_TINT, alpha=0.85, zorder=2)
    ax2.plot(hourly.index, hourly.values, color=ORANGE, linewidth=2.0, zorder=3)
    ax2.scatter([13, 20], [hourly.loc[13], hourly.loc[20]], color=CHARCOAL, s=24, zorder=4)
    ax2.text(13, hourly.loc[13] + 130, f"{hourly.loc[13]:,}\n(1 PM)", fontsize=6.5, color=CHARCOAL, ha="center", va="bottom")
    ax2.text(20, hourly.loc[20] + 120, f"{hourly.loc[20]:,}\n(8 PM)", fontsize=6.5, color=CHARCOAL, ha="center", va="bottom")
    ax2.set_xticks(range(0, 24, 4), ["12 AM", "4 AM", "8 AM", "12 PM", "4 PM", "8 PM"], fontsize=6.6)
    ax2.set_ylim(0, hourly.max() * 1.28)
    ax2.tick_params(axis="y", labelsize=6.9)
    ax2.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    ax2.spines["left"].set_visible(False)
    clean_ax(ax2, "Orders by Hour of Day", "Peak: 1 PM & 8 PM")

    # 3. Revenue by Cuisine
    ax3 = fig.add_axes([0.768, 0.466, 0.192, 0.242], zorder=3)
    cuis = deliv.groupby("cuisine")["order_total_inr"].sum().sort_values(ascending=True) / 1e6
    cols3 = [ORANGE if i == len(cuis) - 1 else CHARCOAL if i >= len(cuis) - 2 else "#9EA4B3" for i in range(len(cuis))]
    ax3.barh(cuis.index, cuis.values, color=cols3, height=0.58, zorder=3)
    for i, v in enumerate(cuis.values):
        ax3.text(v + 0.06, i, f"₹{v:.2f}M", va="center", fontsize=7.0, color=CHARCOAL)
    ax3.set_xlim(0, cuis.max() * 1.32)
    ax3.set_xticks([])
    ax3.spines["bottom"].set_visible(False)
    ax3.tick_params(axis="y", labelsize=7.4)
    clean_ax(ax3, "Net Revenue by Cuisine", "Delivered")

    # 4. Orders by City
    ax4 = fig.add_axes([0.082, 0.095, 0.226, 0.258], zorder=3)
    city = df.groupby("city")["order_id"].count().sort_values(ascending=True)
    cols4 = [ORANGE if i == len(city) - 1 else "#5A5E70" if i >= len(city) - 3 else BAR_NEUTRAL for i in range(len(city))]
    ax4.barh(city.index, city.values, color=cols4, height=0.64, zorder=3)
    for i, v in enumerate(city.values):
        ax4.text(v + 65, i, f"{v:,}", va="center", fontsize=6.9, color=CHARCOAL)
    ax4.set_xlim(0, city.max() * 1.24)
    ax4.set_xticks([])
    ax4.spines["bottom"].set_visible(False)
    ax4.tick_params(axis="y", labelsize=7.4)
    clean_ax(ax4, "Orders by City", "All 10 markets")

    # 5. Top 8 Dishes
    ax5 = fig.add_axes([0.440, 0.095, 0.218, 0.258], zorder=3)
    dishes = df.groupby("dish_name")["order_id"].count().sort_values(ascending=False).head(8).sort_values(ascending=True)
    short_d = [
        d.replace("Boneless Chicken ", "Boneless Ch. ")
         .replace("Hyderabadi Dum ", "Hyd. Dum ")
         .replace("Malabar Parotta ", "Malabar ")
         .replace("Mumbai Vada Pav (2 pcs)", "Vada Pav (2 pcs)")
        for d in dishes.index
    ]
    cols5 = [ORANGE if i >= len(dishes) - 3 else "#8E94A4" for i in range(len(dishes))]
    ax5.barh(short_d, dishes.values, color=cols5, height=0.60, zorder=3)
    for i, v in enumerate(dishes.values):
        ax5.text(v + 30, i, f"{v:,}", va="center", fontsize=6.9, color=CHARCOAL)
    ax5.set_xlim(0, dishes.max() * 1.24)
    ax5.set_xticks([])
    ax5.spines["bottom"].set_visible(False)
    ax5.tick_params(axis="y", labelsize=7.0)
    clean_ax(ax5, "Top 8 Dishes by Orders", "Of 20 items")

    # 6. Weekday vs Weekend Donut + Legend
    ax6 = fig.add_axes([0.704, 0.125, 0.258, 0.215], zorder=3)
    wd = int((df["day_type"] == "Weekday").sum())
    we = int((df["day_type"] == "Weekend").sum())
    wd_days = df.loc[df["day_type"] == "Weekday", "order_date"].nunique()
    we_days = df.loc[df["day_type"] == "Weekend", "order_date"].nunique()
    ax6.pie(
        [wd, we], startangle=90, counterclock=False,
        colors=[CHARCOAL, ORANGE],
        wedgeprops={"width": 0.34, "edgecolor": CARD, "linewidth": 2.0},
        radius=0.92,
    )
    ax6.text(0, 0.06, f"{total:,}", ha="center", va="center", fontsize=12.5, fontweight="bold", color=CHARCOAL)
    ax6.text(0, -0.16, "orders", ha="center", va="center", fontsize=7.0, color=MUTED)
    ax6.set_aspect("equal")
    ax6.set_axis_off()
    fig.text(0.706, 0.373, "Weekday vs. Weekend", fontsize=10.2, fontweight="bold", color=CHARCOAL, va="center", zorder=5)
    fig.text(0.962, 0.373, f"{we/we_days/(wd/wd_days):.2f}× daily lift", fontsize=7.6, color=MUTED, ha="right", va="center", zorder=5)
    fig.text(0.716, 0.106, f"■  Weekday  {wd:,} ({wd/total*100:.1f}%)  •  {wd/wd_days:.0f}/day", fontsize=7.1, color=CHARCOAL, zorder=5)
    fig.text(0.716, 0.081, f"■  Weekend  {we:,} ({we/total*100:.1f}%)  •  {we/we_days:.0f}/day", fontsize=7.1, color=ORANGE, zorder=5)

    out = DOCS_DIR / "dashboard_preview.png"
    fig.savefig(out, dpi=165, facecolor=CANVAS)
    plt.close(fig)
    print(f"Wrote {out} ({out.stat().st_size / 1e3:.1f} KB)")


def build_operations_dashboard(df: pd.DataFrame) -> None:
    deliv = df[df["order_status"] == "Delivered"].copy()
    canc = df[df["order_status"] == "Cancelled"].copy()

    fig = plt.figure(figsize=(16, 9.2), dpi=165, facecolor=CANVAS)
    draw_header_bar(fig, "Delivery Operations & SLA", "Actual vs. expected delivery times, cancellations, and partner performance", "Delivery & SLA")

    # 4 white cards
    coords = [(0.022, 0.482, 0.470, 0.400), (0.506, 0.482, 0.472, 0.400), (0.022, 0.062, 0.470, 0.402), (0.506, 0.062, 0.472, 0.402)]
    for x, y, w, h in coords:
        draw_card(fig, x, y, w, h, r=0.005)

    # A. Delay Histogram
    ax1 = fig.add_axes([0.062, 0.538, 0.406, 0.296], zorder=3)
    vals = deliv["delay_min"].clip(-25, 40)
    ax1.hist(vals, bins=30, color="#6B7280", alpha=0.82, edgecolor=CARD, linewidth=0.5, zorder=3)
    ax1.axvline(0, color=GREEN, linestyle="--", linewidth=1.6, label="ETA (0 min)", zorder=4)
    ax1.axvline(deliv["delay_min"].mean(), color=ORANGE, linestyle="-", linewidth=1.5, label=f"Mean ({deliv['delay_min'].mean():+.1f} min)", zorder=4)
    ax1.set_xlabel("Minutes vs. Expected ETA", fontsize=7.8)
    ax1.set_ylabel("Orders", fontsize=7.8)
    ax1.tick_params(labelsize=7.2)
    ax1.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    ax1.spines["left"].set_visible(False)
    ax1.legend(loc="upper right", frameon=False, fontsize=7.4)
    clean_ax(ax1, "Delivery Delay Distribution", f"{(deliv['delay_min']<=0).mean()*100:.1f}% on time")

    # B. Monthly Late Rate
    ax2 = fig.add_axes([0.546, 0.538, 0.410, 0.296], zorder=3)
    m_late = deliv.groupby("order_month")["is_delayed"].mean() * 100
    m_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    colors = [RED if m in (6, 7, 8, 9) else "#9EA4B3" for m in m_late.index]
    bars = ax2.bar(m_labels, m_late.values, color=colors, width=0.60, zorder=3)
    for b, v in zip(bars, m_late.values):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.0f}%", ha="center", va="bottom", fontsize=6.9, color=CHARCOAL)
    ax2.set_ylim(0, m_late.max() * 1.24)
    ax2.set_ylabel("Late Rate (%)", fontsize=7.8)
    ax2.tick_params(labelsize=7.2)
    ax2.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    ax2.spines["left"].set_visible(False)
    clean_ax(ax2, "Monthly Late Rate (>ETA)", "Red = monsoon (Jun–Sep)")

    # C. Cancellation Reasons
    ax3 = fig.add_axes([0.155, 0.114, 0.312, 0.300], zorder=3)
    reasons = canc["cancel_reason"].value_counts().sort_values(ascending=True)
    ax3.barh(reasons.index, reasons.values, color=RED, height=0.56, zorder=3)
    for i, v in enumerate(reasons.values):
        ax3.text(v + 8, i, f"{v:,} ({v/len(canc)*100:.1f}%)", va="center", fontsize=7.2, color=CHARCOAL)
    ax3.set_xlim(0, reasons.max() * 1.34)
    ax3.set_xticks([])
    ax3.spines["bottom"].set_visible(False)
    ax3.tick_params(axis="y", labelsize=7.8)
    clean_ax(ax3, "Cancellation Reasons", f"{len(canc):,} cancelled ({len(canc)/len(df)*100:.2f}%)")

    # D. Top 10 Partners by Late Count
    ax4 = fig.add_axes([0.642, 0.114, 0.314, 0.300], zorder=3)
    pt = (
        deliv.groupby(["partner_id", "partner_name"])
        .agg(total=("order_id", "count"), late=("is_delayed", "sum"), avg_delay=("delay_min", "mean"))
        .reset_index()
        .sort_values(["late", "avg_delay"], ascending=[False, False])
        .head(10)
        .sort_values(["late", "avg_delay"], ascending=[True, True])
    )
    labels_p = [f"{r.partner_name} ({r.partner_id})" for r in pt.itertuples(index=False)]
    cols_p = [RED if i >= 7 else ORANGE for i in range(len(pt))]
    ax4.barh(labels_p, pt["late"], color=cols_p, height=0.62, zorder=3)
    for i, r in enumerate(pt.itertuples(index=False)):
        ax4.text(r.late + 0.6, i, f"{int(r.late)}/{int(r.total)} ({r.late/r.total*100:.0f}%)", va="center", fontsize=6.8, color=CHARCOAL)
    ax4.set_xlim(0, pt["late"].max() * 1.30)
    ax4.set_xticks([])
    ax4.spines["bottom"].set_visible(False)
    ax4.tick_params(axis="y", labelsize=7.1)
    clean_ax(ax4, "Top 10 Partners by Late Orders", "Late / Delivered")

    out = DOCS_DIR / "delivery_operations.png"
    fig.savefig(out, dpi=165, facecolor=CANVAS)
    plt.close(fig)
    print(f"Wrote {out} ({out.stat().st_size / 1e3:.1f} KB)")


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PATH)
    build_executive_dashboard(df)
    build_operations_dashboard(df)


if __name__ == "__main__":
    main()
