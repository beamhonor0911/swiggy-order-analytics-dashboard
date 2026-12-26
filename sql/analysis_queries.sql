-- ============================================================================
-- Swiggy Order Analytics Dashboard — SQL Query Suite (PostgreSQL / ANSI SQL)
-- Tables: orders, customers, restaurants, delivery_partners (FY2025, 24K rows)
-- ============================================================================

-- 1. EXECUTIVE KPI SUMMARY
SELECT
    COUNT(*)                                                                 AS total_orders,
    COUNT(*) FILTER (WHERE order_status = 'Delivered')                       AS delivered_orders,
    COUNT(*) FILTER (WHERE order_status = 'Cancelled')                       AS cancelled_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE order_status = 'Cancelled') / COUNT(*), 2) AS cancellation_rate_pct,
    ROUND(SUM(order_total_inr) FILTER (WHERE order_status = 'Delivered'), 2) AS net_revenue_inr,
    ROUND(SUM(order_total_inr), 2)                                           AS gross_order_value_inr,
    ROUND(AVG(order_total_inr) FILTER (WHERE order_status = 'Delivered'), 2) AS avg_order_value_inr,
    ROUND(AVG(actual_delivery_min) FILTER (WHERE order_status = 'Delivered'), 1) AS avg_delivery_min,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_status = 'Delivered' AND delay_min <= 0)
        / NULLIF(COUNT(*) FILTER (WHERE order_status = 'Delivered'), 0),
        2
    )                                                                        AS on_time_sla_pct,
    ROUND(AVG(order_rating), 2)                                              AS avg_order_rating
FROM orders;


-- 2. MONTHLY REVENUE, ORDER VOLUME & MONSOON LATE RATE
SELECT
    DATE_TRUNC('month', order_time)::date                                    AS order_month,
    COUNT(*)                                                                 AS total_orders,
    ROUND(SUM(order_total_inr) FILTER (WHERE order_status = 'Delivered'), 2) AS net_revenue_inr,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_status = 'Delivered' AND delay_min > 0)
        / NULLIF(COUNT(*) FILTER (WHERE order_status = 'Delivered'), 0),
        2
    )                                                                        AS late_rate_pct
FROM orders
GROUP BY order_month
ORDER BY order_month;


-- 3. HOURLY ORDER DEMAND (MEAL-TIME PEAK ANALYSIS)
SELECT
    EXTRACT(HOUR FROM order_time)::int                                       AS order_hour,
    COUNT(*)                                                                 AS total_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)                       AS order_share_pct,
    ROUND(AVG(actual_delivery_min) FILTER (WHERE order_status = 'Delivered'), 1) AS avg_delivery_min
FROM orders
GROUP BY order_hour
ORDER BY order_hour;


-- 4. NET REVENUE & AVG RATING BY CUISINE
SELECT
    r.cuisine,
    COUNT(DISTINCT r.restaurant_id)                                          AS restaurant_count,
    COUNT(o.order_id)                                                        AS total_orders,
    ROUND(SUM(o.order_total_inr) FILTER (WHERE o.order_status = 'Delivered'), 2) AS net_revenue_inr,
    ROUND(AVG(o.order_total_inr) FILTER (WHERE o.order_status = 'Delivered'), 2) AS avg_order_value_inr,
    ROUND(AVG(o.order_rating), 2)                                            AS avg_customer_rating
FROM orders o
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
GROUP BY r.cuisine
ORDER BY net_revenue_inr DESC;


-- 5. CITY-WISE PERFORMANCE
SELECT
    r.city,
    COUNT(o.order_id)                                                        AS total_orders,
    ROUND(SUM(o.order_total_inr) FILTER (WHERE o.order_status = 'Delivered'), 2) AS net_revenue_inr,
    ROUND(100.0 * COUNT(*) FILTER (WHERE o.order_status = 'Cancelled') / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE o.order_status = 'Delivered' AND o.delay_min <= 0)
        / NULLIF(COUNT(*) FILTER (WHERE o.order_status = 'Delivered'), 0),
        2
    )                                                                        AS on_time_sla_pct
FROM orders o
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
GROUP BY r.city
ORDER BY total_orders DESC;


-- 6. TOP 10 RESTAURANTS BY NET REVENUE
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.cuisine,
    r.rating,
    COUNT(o.order_id)                                                        AS total_orders,
    ROUND(SUM(o.order_total_inr) FILTER (WHERE o.order_status = 'Delivered'), 2) AS net_revenue_inr
FROM orders o
JOIN restaurants r ON o.restaurant_id = r.restaurant_id
GROUP BY r.restaurant_id, r.restaurant_name, r.city, r.cuisine, r.rating
ORDER BY net_revenue_inr DESC
LIMIT 10;


-- 7. TOP 10 DISHES BY ORDER COUNT
SELECT
    dish_name,
    COUNT(*)                                                                 AS order_count,
    SUM(quantity)                                                            AS units_sold,
    ROUND(SUM(order_total_inr) FILTER (WHERE order_status = 'Delivered'), 2) AS net_revenue_inr
FROM orders
GROUP BY dish_name
ORDER BY order_count DESC
LIMIT 10;


-- 8. WEEKDAY VS. WEEKEND DAILY INTENSITY
WITH day_buckets AS (
    SELECT
        order_id,
        order_time::date AS order_date,
        CASE WHEN EXTRACT(ISODOW FROM order_time) IN (6, 7) THEN 'Weekend' ELSE 'Weekday' END AS day_type
    FROM orders
)
SELECT
    day_type,
    COUNT(*)                                                                 AS total_orders,
    COUNT(DISTINCT order_date)                                               AS calendar_days,
    ROUND(COUNT(*)::numeric / COUNT(DISTINCT order_date), 2)                 AS avg_orders_per_day
FROM day_buckets
GROUP BY day_type
ORDER BY avg_orders_per_day DESC;


-- 9. DELIVERY PARTNER DELAY LEADERBOARD
SELECT
    dp.partner_id,
    dp.partner_name,
    dp.city,
    dp.vehicle_type,
    COUNT(o.order_id)                                                        AS delivered_orders,
    COUNT(*) FILTER (WHERE o.delay_min > 0)                                  AS late_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE o.delay_min > 0) / COUNT(o.order_id), 1) AS late_rate_pct,
    ROUND(AVG(o.delay_min), 2)                                               AS avg_delay_min
FROM orders o
JOIN delivery_partners dp ON o.partner_id = dp.partner_id
WHERE o.order_status = 'Delivered'
GROUP BY dp.partner_id, dp.partner_name, dp.city, dp.vehicle_type
ORDER BY late_orders DESC, avg_delay_min DESC
LIMIT 10;


-- 10. CANCELLATION REASONS & MEMBERSHIP IMPACT
SELECT
    cancel_reason,
    COUNT(*)                                                                 AS cancelled_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)                       AS share_pct
FROM orders
WHERE order_status = 'Cancelled'
GROUP BY cancel_reason
ORDER BY cancelled_orders DESC;

SELECT
    c.membership_tier,
    COUNT(o.order_id)                                                        AS total_orders,
    ROUND(AVG(o.order_total_inr) FILTER (WHERE o.order_status = 'Delivered'), 2) AS aov_inr,
    ROUND(AVG(o.discount_inr), 2)                                            AS avg_discount_inr,
    ROUND(AVG(o.delivery_fee_inr), 2)                                        AS avg_delivery_fee_inr
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.membership_tier;
