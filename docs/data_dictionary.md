# Data Dictionary

All tables in `data/` are generated reproducibly by `scripts/generate_data.py` (fixed seed `20250126`, synthetic FY2025 demo data).

## `data/orders.csv` (24,000 rows)
| Column | Type | Description |
|---|---|---|
| `order_id` | string | Unique identifier (`ORD-00001` – `ORD-24000`, chronological) |
| `order_time` | datetime | Timestamp when the order was placed (`2025-01-01` – `2025-12-31`) |
| `expected_delivery_time` | datetime | Estimated delivery ETA based on prep time, distance, and peak load |
| `delivery_time` | datetime / null | Actual delivery timestamp (`NULL` for cancelled orders) |
| `order_status` | string | `Delivered` or `Cancelled` |
| `cancel_reason` | string / null | Cancellation driver (`NULL` for delivered orders) |
| `customer_id` | string | FK → `customers.customer_id` |
| `restaurant_id` | string | FK → `restaurants.restaurant_id` |
| `partner_id` | string | FK → `delivery_partners.partner_id` |
| `dish_name` | string | Menu item ordered (20 dishes across 6 cuisines) |
| `quantity` | int | Units ordered (1–4) |
| `unit_price_inr` | float | Dish unit price in INR (₹) |
| `item_subtotal_inr` | float | `unit_price_inr × quantity` |
| `discount_inr` | float | Promotional discount applied (₹) |
| `delivery_fee_inr` | float | Delivery fee (waived for `Plus` members on orders ≥ ₹199) |
| `order_total_inr` | float | `item_subtotal_inr − discount_inr + delivery_fee_inr` |
| `payment_method` | string | `UPI`, `Card`, `Wallet`, or `COD` |
| `distance_km` | float | Delivery distance (0.8–11.5 km) |
| `expected_delivery_min` | int | Expected duration in minutes |
| `actual_delivery_min` | int / null | Actual duration in minutes (`NULL` if cancelled) |
| `delay_min` | int / null | `actual_delivery_min − expected_delivery_min` (positive = late) |
| `order_rating` | int / null | Customer rating 1–5 (72% response rate on delivered orders) |

## `data/customers.csv` (1,200 rows)
`customer_id`, `customer_name`, `city`, `area`, `membership_tier` (`Regular` / `Plus`), `signup_date`, `email`, `phone` (`+91-XXXXXXXXXX`).

## `data/restaurants.csv` (180 rows)
`restaurant_id`, `restaurant_name` (unique), `cuisine`, `city`, `area`, `rating` (3.1–4.9), `review_count`, `avg_prep_min`.

## `data/delivery_partners.csv` (420 rows)
`partner_id`, `partner_name`, `city`, `vehicle_type` (`Bike` / `Scooter` / `EV Scooter`), `experience_months`, `join_date`.

## `data/orders_analytics.csv` (24,000 rows)
Denormalized analytical join of all four tables with precomputed calendar and SLA fields (`order_date`, `order_month`, `order_month_name`, `order_hour`, `day_of_week`, `day_type`, `meal_window`, `is_delayed`, `net_revenue_inr`) used directly by `scripts/generate_dashboard.py` and `notebooks/swiggy_eda.ipynb`.
