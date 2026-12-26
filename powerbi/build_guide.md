# Power BI Build Guide

This folder contains the theme, Power Query ETL scripts, DAX measures, and Star Schema specification to build the report natively in **Power BI Desktop**.

## 1. Star Schema

```mermaid
erDiagram
    Orders }o--|| Customers : "customer_id (M:1)"
    Orders }o--|| Restaurants : "restaurant_id (M:1)"
    Orders }o--|| DeliveryPartners : "partner_id (M:1)"
    Orders }o--|| DimDate : "OrderDate -> Date (M:1)"
```

- All relationships: **Many-to-One (`*:1`)**, **Single cross-filter direction** (Dimensions → `Orders`).
- Create `DimDate` in DAX: `CALENDAR(DATE(2025, 1, 1), DATE(2025, 12, 31))` and mark as the Date table.

## 2. Setup Steps
1. Open **Power BI Desktop** → **View → Themes → Browse for themes** → choose `powerbi/swiggy_theme.json`.
2. **Transform data → Manage Parameters → New Parameter**:
   - Name: `DataFolder` (Text)
   - Value: `<local path>\swiggy-order-analytics-dashboard\data\`
3. Paste each section from `powerbi/power_query.m` into blank queries named `Orders`, `Customers`, `Restaurants`, and `DeliveryPartners`.
4. **Close & Apply**, verify the 4 single-direction relationships, and load a blank `_Measures` table containing `powerbi/measures.dax`.

## 3. Recommended 2-Page Report Layout

### Page 1 — Executive Overview
- **Slicers:** `Orders[order_status]`, `Orders[DayType]`, `Restaurants[city]`, `Restaurants[cuisine]`, `DimDate[Month]`
- **KPI Strip:** `[Net Revenue]`, `[Total Orders]`, `[Avg Order Value]`, `[Cancellation Rate %]`, `[On-Time SLA %]`, `[Avg Order Rating]`
- **Visuals:** Monthly Net Revenue Area Chart, 24h Hourly Demand Line Chart, Net Revenue by Cuisine Bar Chart, Orders by City Bar Chart, Top 8 Dishes Bar Chart, Weekday vs. Weekend Donut Chart

### Page 2 — Delivery Operations & SLA
- **Visuals:** Delay Distribution Histogram (`Orders[delay_min]` bins), Monthly Late Rate Column Chart, Cancellation Reasons Bar Chart, Top 10 Partners by `[Late Orders]` (tooltip: `[Delivered Orders]`, `[Late Delivery Rate %]`, `[Avg Delay (Min)]`), Membership Tier Summary Table

## 4. Pre-Export Checklist
- Clear all slicers (or include a **Reset Filters** bookmark button).
- Confirm `[Active Filter Summary]` displays `All Cities • All Cuisines • All Statuses`.
- Verify `Weekday + Weekend` orders equals `[Total Orders]` (`24,000`).
