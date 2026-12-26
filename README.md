# Swiggy Order Analytics Dashboard

[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](scripts/)
[![Interactive Dashboard](https://img.shields.io/badge/Dashboard-Interactive%20HTML-2DD4BF.svg)](index.html)
[![Power BI Kit](https://img.shields.io/badge/Power%20BI-DAX%20%2B%20M%20%2B%20Theme-F59E0B.svg)](powerbi/build_guide.md)

End-to-end food delivery analytics covering **24,000 FY2025 orders**, **180 restaurants**, **1,200 customers**, and **420 delivery partners** across **10 Indian cities**. Includes a zero-dependency interactive web dashboard, Python EDA notebook, PostgreSQL/ANSI SQL query suite, static executive & operations reports, and a complete Power BI kit (DAX, Power Query M, JSON theme, and Star Schema guide).

![Swiggy Order Analytics Dashboard](docs/dashboard_preview.png)

> **Data Note:** All datasets in `data/` are synthetic FY2025 demo data generated reproducibly via `scripts/generate_data.py` with realistic lunch/dinner peaks, city-aligned logistics, weekend lift, festive Q4 demand, monsoon delivery drag, and rating sensitivity to delays. They do not represent actual Swiggy transactions or customer records.

---

## Executive Snapshot (FY2025)

| Metric | Value | Notes |
|---|---:|---|
| **Net Revenue (Delivered)** | **₹9.55M** | Gross ₹10.10M including cancelled orders |
| **Total Orders** | **24,000** | `22,666` Delivered (`94.44%`) / `1,334` Cancelled (`5.56%`) |
| **Average Order Value** | **₹421** | Net delivered basket after discounts & delivery fees |
| **Avg Delivery Time** | **32.1 min** | Peak late rate `55.3%` vs. off-peak `39.3%` |
| **On-Time SLA (`≤ ETA`)** | **53.2%** | Monsoon months (Jun–Sep) show noticeably higher late rates |
| **Average Order Rating** | **4.27 ★** | Drops sharply once delivery delay exceeds +10 min |

### Delivery Operations & SLA Deep-Dive
![Delivery Operations & SLA](docs/delivery_operations.png)

---

## Interactive Dashboard (`index.html`)

Open [index.html](index.html) directly in any browser—**no server, build step, or external CDN required** (works offline and deploys cleanly on GitHub Pages).

- Client-side cross-filtering across all **24,000 orders**: **Status**, **Weekday/Weekend**, **City**, **Cuisine**, **Month**, and **Payment Method**
- Toggle between **Revenue / Orders** on the monthly trend, **24h Curve / Meal Windows** on time-of-day demand, **Top Dishes / Top Restaurants**, and **Late Partners / Weekday Split / Payment Mix**
- Hover tooltips on every chart element

---

## Project Structure

```text
swiggy-order-analytics-dashboard/
├── index.html                      # Interactive offline web dashboard (GitHub Pages ready)
├── assets/
│   └── dashboard_data.js           # Compact 24K-row payload for instant browser filtering
├── data/
│   ├── orders.csv                  # 24,000 chronological orders (FY2025)
│   ├── customers.csv               # 1,200 customers (tier, city, signup date)
│   ├── restaurants.csv             # 180 unique restaurants (cuisine, city, rating, prep time)
│   ├── delivery_partners.csv       # 420 city-aligned delivery partners
│   └── orders_analytics.csv        # Enriched joined table for notebooks & charting
├── docs/
│   ├── dashboard_preview.png       # Executive dashboard overview PNG
│   ├── delivery_operations.png     # SLA, monsoon, cancellations & partner leaderboard PNG
│   └── data_dictionary.md          # Full schema & column definitions
├── notebooks/
│   └── swiggy_eda.ipynb            # Executed Jupyter EDA notebook with inline charts
├── powerbi/
│   ├── measures.dax                # Ready-to-use DAX measures (Net Revenue, SLA, Filter banner)
│   ├── power_query.m               # Parameterized Power Query (M) ETL scripts
│   ├── swiggy_theme.json           # Dark slate + Swiggy orange Power BI theme
│   └── build_guide.md              # Star Schema diagram & 2-page report blueprint
├── scripts/
│   ├── generate_data.py            # Reproducible FY2025 dataset & JS payload generator
│   ├── generate_dashboard.py       # Generates static PNG dashboards
│   └── build_notebook.py           # Builds & executes notebooks/swiggy_eda.ipynb
├── sql/
│   └── analysis_queries.sql        # 10 PostgreSQL / ANSI SQL queries for KPIs & deep-dives
└── LICENSE                         # MIT License
```

---

## Quick Start

```bash
# 1. Regenerate data, dashboards & executed EDA notebook
pip install pandas numpy matplotlib seaborn nbformat nbconvert ipykernel
python scripts/generate_data.py
python scripts/generate_dashboard.py
python scripts/build_notebook.py
```

- **Web Dashboard:** Open `index.html` or enable **GitHub Pages** (`Settings → Pages → main / root`).
- **SQL:** Load the 4 CSVs in `data/` into PostgreSQL and run [sql/analysis_queries.sql](sql/analysis_queries.sql).
- **Power BI:** Follow [powerbi/build_guide.md](powerbi/build_guide.md).

---

## License

Released under the [MIT License](LICENSE).
