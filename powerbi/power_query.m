// ============================================================================
// Swiggy Order Analytics Dashboard — Power Query (M) ETL Scripts
// Parameter: create a Text parameter named `DataFolder` pointing to your
// local `swiggy-order-analytics-dashboard\data\` directory (trailing backslash).
// ============================================================================

// ---------- Query 1: Orders ----------
let
    Source = Csv.Document(
        File.Contents(DataFolder & "orders.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"order_id", type text},
            {"order_time", type datetime},
            {"expected_delivery_time", type datetime},
            {"delivery_time", type datetime},
            {"order_status", type text},
            {"cancel_reason", type text},
            {"customer_id", type text},
            {"restaurant_id", type text},
            {"partner_id", type text},
            {"dish_name", type text},
            {"quantity", Int64.Type},
            {"unit_price_inr", type number},
            {"item_subtotal_inr", type number},
            {"discount_inr", type number},
            {"delivery_fee_inr", type number},
            {"order_total_inr", type number},
            {"payment_method", type text},
            {"distance_km", type number},
            {"expected_delivery_min", Int64.Type},
            {"actual_delivery_min", Int64.Type},
            {"delay_min", Int64.Type},
            {"order_rating", Int64.Type}
        }
    ),
    AddDate = Table.AddColumn(Types, "OrderDate", each DateTime.Date([order_time]), type date),
    AddHour = Table.AddColumn(AddDate, "OrderHour", each Time.Hour(DateTime.Time([order_time])), Int64.Type),
    AddDayType = Table.AddColumn(
        AddHour,
        "DayType",
        each if Date.DayOfWeek([OrderDate], Day.Monday) >= 5 then "Weekend" else "Weekday",
        type text
    ),
    AddMealWindow = Table.AddColumn(
        AddDayType,
        "MealWindow",
        each
            if [OrderHour] >= 6 and [OrderHour] <= 11 then "Morning"
            else if [OrderHour] >= 12 and [OrderHour] <= 16 then "Afternoon"
            else if [OrderHour] >= 17 and [OrderHour] <= 21 then "Evening"
            else "Late Night",
        type text
    )
in
    AddMealWindow

// ---------- Query 2: Customers ----------
let
    Source = Csv.Document(
        File.Contents(DataFolder & "customers.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"customer_id", type text},
            {"customer_name", type text},
            {"city", type text},
            {"area", type text},
            {"membership_tier", type text},
            {"signup_date", type date},
            {"email", type text},
            {"phone", type text}
        }
    )
in
    Types

// ---------- Query 3: Restaurants ----------
let
    Source = Csv.Document(
        File.Contents(DataFolder & "restaurants.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"restaurant_id", type text},
            {"restaurant_name", type text},
            {"cuisine", type text},
            {"city", type text},
            {"area", type text},
            {"rating", type number},
            {"review_count", Int64.Type},
            {"avg_prep_min", Int64.Type}
        }
    )
in
    Types

// ---------- Query 4: DeliveryPartners ----------
let
    Source = Csv.Document(
        File.Contents(DataFolder & "delivery_partners.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"partner_id", type text},
            {"partner_name", type text},
            {"city", type text},
            {"vehicle_type", type text},
            {"experience_months", Int64.Type},
            {"join_date", type date}
        }
    )
in
    Types
