# Swiggy Order Analytics Dashboard

[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](scripts/)
[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-GitHub%20Pages-1BA672.svg)](https://beamhonor0911.github.io/swiggy-order-analytics-dashboard/)
[![Power BI Kit](https://img.shields.io/badge/Power%20BI-DAX%20%2B%20M%20%2B%20Theme-FC8019.svg)](powerbi/build_guide.md)

End-to-end food delivery analytics covering **24,000 FY2025 orders**, **180 restaurants**, **1,200 customers**, and **420 delivery partners** across **10 Indian cities**. Includes a zero-dependency interactive web dashboard, Python EDA notebook, PostgreSQL/ANSI SQL query suite, static executive & operations reports, and a complete Power BI kit (DAX, Power Query M, JSON theme, and Star Schema guide).

![Swiggy Order Analytics Dashboard](docs/dashboard_preview.png)

> **Data Note:** All datasets in `data/` are synthetic FY2025 demo data generated reproducibly via `scripts/generate_data.py` (fixed seed `20250126`). Patterns such as lunch/dinner order peaks, weekend lift, Q4 volume growth, monsoon-season delay drag, and rating sensitivity to delays are explicitly modeled in the generator to provide realistic test cases for SQL, DAX, and SLA reporting. They do not represent actual Swiggy transactions or customer records.

---

## Key Highlights & Engineering Focus

- **Star Schema & Data Modeling:** Normalized 4-table model (`orders`, `customers`, `restaurants`, `delivery_partners`) with 100% city-level referential alignment and proper `NULL` handling for cancelled delivery timestamps.
- **SQL & DAX Engineering:** 10 PostgreSQL/ANSI SQL analytical queries covering KPIs, cohorts, SLA rates, and partner rankings, paired with reusable DAX measures separating **Gross Order Value** from **Net Delivered Revenue**.
- **Parameterized ETL:** Power Query (M) ingestion pipeline driven by a single `DataFolder` parameter for clean local refreshes.
- **Executive Dashboard Design:** 2-page light corporate layout (**Overview** and **Delivery & SLA**) implemented both as a Power BI kit and as a zero-dependency interactive HTML dashboard.

---

## Modeled Dataset Snapshot (FY2025)

| Metric | Value | Notes |
|---|---:|---|
| **Net Revenue (Delivered)** | **₹9.55M** | Gross ₹10.10M including cancelled orders |
| **Total Orders** | **24,000** | `22,666` Delivered (`94.44%`) / `1,334` Cancelled (`5.56%`) |
| **Average Order Value** | **₹421** | Net delivered basket after discounts & delivery fees |
| **Avg Delivery Time** | **32.1 min** | Peak (`55.3%`) vs. off-peak (`39.3%`) late rate *(modeled)* |
| **On-Time SLA (`≤ ETA`)** | **53.2%** | Jun–Sep monsoon drag included in simulation |
| **Average Order Rating** | **4.27 ★** | `16,316` optional customer ratings (72% response rate) |

### Delivery Operations & SLA Deep-Dive
![Delivery Operations & SLA](docs/delivery_operations.png)

---

## Interactive Dashboard (`index.html`)

**Live link:** [beamhonor0911.github.io/swiggy-order-analytics-dashboard](https://beamhonor0911.github.io/swiggy-order-analytics-dashboard/)

Also works offline by opening [index.html](index.html) directly in any browser—**no server, build step, or external CDN required**.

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
│   ├── measures.dax                # Reusable DAX measures (Net Revenue, AOV, SLA, Daily Avg)
│   ├── power_query.m               # Parameterized Power Query (M) ETL scripts
│   ├── swiggy_theme.json           # Swiggy light Power BI theme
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
