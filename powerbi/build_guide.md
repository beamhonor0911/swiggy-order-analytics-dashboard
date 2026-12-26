# Power BI Setup

Steps to rebuild the 2-page report in Power BI Desktop using the files in this folder.

1. Import `swiggy_theme.json` (**View → Themes → Browse for themes**).
2. Add a text parameter named `DataFolder` pointing to your local `data\` folder (include the trailing backslash).
3. Load the 4 queries from `power_query.m` as `Orders`, `Customers`, `Restaurants`, and `DeliveryPartners`.
4. Add a calendar table (`DimDate = CALENDAR(DATE(2025, 1, 1), DATE(2025, 12, 31))`) and mark it as the Date table.
5. Wire single-direction many-to-one relationships into `Orders` on `customer_id`, `restaurant_id`, `partner_id`, and `OrderDate → Date`.
6. Create a blank `_Measures` table and paste the measures from `measures.dax`.

## Pages
- **Overview:** Top dropdown slicers (`Year`, `City`, `Cuisine`, `Status`), 6 KPI cards (`Net Revenue`, `Total Orders`, `Avg Order Value`, `Cancellation Rate`, `On-Time Delivery`, `Customer Rating`), monthly revenue bar chart, hourly demand area chart, cuisine bar chart, city bar chart, top 8 dishes, and weekday/weekend donut.
- **Delivery & SLA:** Delay histogram (`delay_min`), monthly late rate column chart, cancellation reasons bar chart, and top 10 partners by `Late Orders` (with `Delivered Orders` and `Avg Delay Min` in tooltips).
