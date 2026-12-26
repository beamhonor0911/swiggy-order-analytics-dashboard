"""Generate a realistic, fully original synthetic food-delivery dataset (2025).

Produces:
    data/customers.csv            (1,200 rows)
    data/restaurants.csv          (180 rows)
    data/delivery_partners.csv    (420 rows)
    data/orders.csv               (24,000 rows, full year 2025)
    data/orders_analytics.csv     (enriched analytical view, 24,000 rows)
    assets/dashboard_data.js      (compact payload for offline index.html)

Usage:
    python scripts/generate_data.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20250126
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"

CITIES = [
    ("Bengaluru", 0.19, True),
    ("Mumbai", 0.16, True),
    ("Delhi", 0.15, False),
    ("Hyderabad", 0.12, True),
    ("Pune", 0.09, True),
    ("Chennai", 0.08, True),
    ("Kolkata", 0.07, True),
    ("Ahmedabad", 0.06, False),
    ("Jaipur", 0.04, False),
    ("Chandigarh", 0.04, False),
]

CITY_AREAS = {
    "Bengaluru": ["Indiranagar", "Koramangala", "HSR Layout", "Whitefield", "Jayanagar", "Malleshwaram"],
    "Mumbai": ["Andheri West", "Bandra", "Powai", "Lower Parel", "Dadar", "Malad"],
    "Delhi": ["Connaught Place", "Hauz Khas", "Saket", "Dwarka", "Rajouri Garden", "Lajpat Nagar"],
    "Hyderabad": ["Banjara Hills", "Madhapur", "Gachibowli", "Jubilee Hills", "Begumpet", "Kondapur"],
    "Pune": ["Koregaon Park", "Viman Nagar", "Kothrud", "Hinjewadi", "Baner", "Aundh"],
    "Chennai": ["T. Nagar", "Adyar", "Anna Nagar", "Velachery", "Mylapore", "OMR"],
    "Kolkata": ["Park Street", "Salt Lake", "Ballygunge", "New Town", "Behala", "Gariahat"],
    "Ahmedabad": ["Navrangpura", "SG Highway", "Prahlad Nagar", "Vastrapur", "Maninagar", "Satellite"],
    "Jaipur": ["Malviya Nagar", "C-Scheme", "Vaishali Nagar", "Mansarovar", "Raja Park", "Bani Park"],
    "Chandigarh": ["Sector 17", "Sector 22", "Sector 35", "Sector 43", "Mohali Phase 7", "Panchkula"],
}

FIRST_NAMES = [
    "Aarav", "Ananya", "Rohan", "Priya", "Vikram", "Sneha", "Karthik", "Meera",
    "Siddharth", "Divya", "Aditya", "Neha", "Nikhil", "Kavya", "Arjun", "Pooja",
    "Rahul", "Shreya", "Varun", "Ishita", "Pranav", "Ritika", "Surya", "Nandini",
    "Harsh", "Tanvi", "Kunal", "Aditi", "Manish", "Rhea", "Deepak", "Swati",
    "Akash", "Bhavna", "Gaurav", "Pallavi", "Sandeep", "Nidhi", "Yash", "Aishwarya",
    "Rajesh", "Sonia", "Vivek", "Komal", "Dev", "Mansi", "Tushar", "Simran",
]

LAST_NAMES = [
    "Sharma", "Verma", "Nair", "Menon", "Reddy", "Rao", "Patel", "Shah",
    "Iyer", "Subramanian", "Kulkarni", "Joshi", "Deshmukh", "Gupta", "Agarwal",
    "Banerjee", "Chatterjee", "Sen", "Das", "Singh", "Kapoor", "Malhotra",
    "Bhat", "Hegde", "Shetty", "Choudhary", "Mehta", "Mishra", "Pandey", "Pillai",
]

REST_PREFIXES = [
    "Deccan", "Malabar", "Saffron", "Copper", "Royal", "Urban", "Spice",
    "Coastal", "Nizam", "Golden", "Clay", "Velvet", "Mint", "Zaffran",
    "Tandoor", "Bistro", "Pepper", "Banyan", "Masala", "Charcoal",
]

CUISINE_CONFIG = {
    "North Indian": {
        "suffixes": ["Rasoi", "Haveli", "Darbar", "Kitchen", "Tandoor"],
        "dishes": [
            ("Butter Chicken Bowl", 290, 420),
            ("Dal Makhani Combo", 220, 320),
            ("Garlic Naan Platter", 180, 270),
            ("Kadai Paneer Meal", 240, 350),
        ],
        "weight": 0.24,
    },
    "Hyderabadi": {
        "suffixes": ["Biryani House", "Handi", "Nizami Kitchen", "Flame"],
        "dishes": [
            ("Hyderabadi Dum Biryani", 260, 390),
            ("Boneless Chicken Biryani", 290, 420),
            ("Veg Zafrani Biryani", 210, 310),
        ],
        "weight": 0.19,
    },
    "South Indian": {
        "suffixes": ["Tiffin Co.", "Cafe", "Bhavan", "Express"],
        "dishes": [
            ("Mysore Masala Dosa", 110, 190),
            ("Ghee Podi Idli", 95, 165),
            ("Malabar Parotta Curry", 160, 250),
        ],
        "weight": 0.16,
    },
    "Street Food": {
        "suffixes": ["Chaat Corner", "Junction", "Bites", "Gali"],
        "dishes": [
            ("Mumbai Vada Pav (2 pcs)", 70, 120),
            ("Punjabi Samosa Box", 80, 140),
            ("Cheese Pav Bhaji", 130, 210),
            ("Kulhad Chole Bhature", 140, 220),
        ],
        "weight": 0.15,
    },
    "Indo-Chinese": {
        "suffixes": ["Wok", "Noodle Bar", "Bowl Co.", "Pan"],
        "dishes": [
            ("Hakka Noodles Combo", 190, 290),
            ("Chilli Paneer Bowl", 210, 320),
            ("Schezwan Fried Rice", 180, 275),
        ],
        "weight": 0.14,
    },
    "Desserts & Drinks": {
        "suffixes": ["Creamery", "Bakehouse", "Sweets", "Parlour"],
        "dishes": [
            ("Belgian Choco Brownie", 150, 240),
            ("Mango Lassi Bottle", 85, 145),
            ("Gulab Jamun Tub", 120, 195),
        ],
        "weight": 0.12,
    },
}

# Realistic hourly order weights (0..23): breakfast dip, lunch peak, snack bump, dinner peak
HOUR_WEIGHTS = np.array(
    [
        1.6, 0.9, 0.5, 0.3, 0.3, 0.4,   # 00-05
        0.7, 1.8, 3.4, 3.8, 2.8, 3.6,   # 06-11
        8.2, 9.6, 6.2, 3.5, 3.8, 5.2,   # 12-17
        7.0, 10.2, 11.4, 9.2, 5.6, 2.8, # 18-23
    ],
    dtype=float,
)
HOUR_WEIGHTS /= HOUR_WEIGHTS.sum()

CANCEL_REASONS = [
    ("Customer Changed Mind", 0.34),
    ("Restaurant Prep Delay", 0.27),
    ("Item Out of Stock", 0.18),
    ("Payment Failed", 0.12),
    ("Address Unreachable", 0.09),
]


def assign_meal_window(hour: int) -> str:
    if 6 <= hour <= 11:
        return "Morning"
    if 12 <= hour <= 16:
        return "Afternoon"
    if 17 <= hour <= 21:
        return "Evening"
    return "Late Night"


def make_customers(rng: np.random.Generator, n: int = 1200) -> pd.DataFrame:
    city_names = [c[0] for c in CITIES]
    city_probs = [c[1] for c in CITIES]
    chosen_cities = rng.choice(city_names, size=n, p=city_probs)
    rows = []
    for i in range(1, n + 1):
        fn = str(rng.choice(FIRST_NAMES))
        ln = str(rng.choice(LAST_NAMES))
        city = str(chosen_cities[i - 1])
        area = str(rng.choice(CITY_AREAS[city]))
        tier = str(rng.choice(["Regular", "Plus"], p=[0.68, 0.32]))
        signup_day = int(rng.integers(0, 730))
        signup_date = (pd.Timestamp("2023-01-01") + pd.Timedelta(days=signup_day)).strftime("%Y-%m-%d")
        phone = f"+91-{int(rng.integers(6, 10))}{int(rng.integers(100000000, 999999999))}"
        email = f"{fn.lower()}.{ln.lower()}{i}@example.in"
        rows.append(
            {
                "customer_id": f"CUST-{i:04d}",
                "customer_name": f"{fn} {ln}",
                "city": city,
                "area": area,
                "membership_tier": tier,
                "signup_date": signup_date,
                "email": email,
                "phone": phone,
            }
        )
    return pd.DataFrame(rows)


def make_restaurants(rng: np.random.Generator, n: int = 180) -> pd.DataFrame:
    city_names = [c[0] for c in CITIES]
    city_probs = [c[1] for c in CITIES]
    cuisines = list(CUISINE_CONFIG.keys())
    cuisine_probs = [CUISINE_CONFIG[c]["weight"] for c in cuisines]

    chosen_cities = rng.choice(city_names, size=n, p=city_probs)
    chosen_cuisines = rng.choice(cuisines, size=n, p=cuisine_probs)
    used_names: set[str] = set()
    rows = []
    for i in range(1, n + 1):
        city = str(chosen_cities[i - 1])
        area = str(rng.choice(CITY_AREAS[city]))
        cuisine = str(chosen_cuisines[i - 1])
        suffixes = CUISINE_CONFIG[cuisine]["suffixes"]
        # Guarantee distinct readable restaurant names
        for attempt in range(50):
            base = f"{rng.choice(REST_PREFIXES)} {rng.choice(suffixes)}"
            candidate = base if base not in used_names else f"{base} - {area}"
            if candidate not in used_names or attempt == 49:
                name = candidate if candidate not in used_names else f"{base} #{i}"
                used_names.add(name)
                break
        rating = round(float(np.clip(rng.normal(4.15, 0.36), 3.1, 4.9)), 1)
        review_count = int(np.clip(rng.lognormal(6.3, 0.85), 45, 14000))
        prep_min = int(np.clip(rng.normal(17 if cuisine != "Hyderabadi" else 22, 4.0), 10, 34))
        rows.append(
            {
                "restaurant_id": f"REST-{i:03d}",
                "restaurant_name": name,
                "cuisine": cuisine,
                "city": city,
                "area": area,
                "rating": rating,
                "review_count": review_count,
                "avg_prep_min": prep_min,
            }
        )
    return pd.DataFrame(rows)


def make_partners(rng: np.random.Generator, n: int = 420) -> pd.DataFrame:
    city_names = [c[0] for c in CITIES]
    city_probs = [c[1] for c in CITIES]
    chosen_cities = rng.choice(city_names, size=n, p=city_probs)
    rows = []
    for i in range(1, n + 1):
        fn = str(rng.choice(FIRST_NAMES))
        ln = str(rng.choice(LAST_NAMES))
        city = str(chosen_cities[i - 1])
        vehicle = str(rng.choice(["Bike", "Scooter", "EV Scooter"], p=[0.46, 0.31, 0.23]))
        exp_months = int(rng.integers(2, 54))
        join_date = (pd.Timestamp("2025-01-01") - pd.Timedelta(days=exp_months * 30)).strftime("%Y-%m-%d")
        speed_bias = round(float(rng.normal(0.0, 2.8)), 2)  # internal realism factor
        rows.append(
            {
                "partner_id": f"DP-{i:03d}",
                "partner_name": f"{fn} {ln}",
                "city": city,
                "vehicle_type": vehicle,
                "experience_months": exp_months,
                "join_date": join_date,
                "_speed_bias": speed_bias,
            }
        )
    return pd.DataFrame(rows)


def make_orders(
    rng: np.random.Generator,
    customers: pd.DataFrame,
    restaurants: pd.DataFrame,
    partners: pd.DataFrame,
    n: int = 24000,
) -> pd.DataFrame:
    # Build per-city pools for 100% geographic consistency
    city_monsoon = {c[0]: c[2] for c in CITIES}
    cust_by_city = {c: g.reset_index(drop=True) for c, g in customers.groupby("city")}
    rest_by_city = {c: g.reset_index(drop=True) for c, g in restaurants.groupby("city")}
    part_by_city = {c: g.reset_index(drop=True) for c, g in partners.groupby("city")}

    # Pre-build date pool with realistic weekend (+30%) and festive Q4 (+18%) weights
    dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    date_w = np.ones(len(dates), dtype=float)
    date_w[dates.dayofweek >= 5] *= 1.32
    date_w[dates.month.isin([10, 11, 12])] *= 1.18
    date_w[dates.month.isin([7, 8])] *= 1.07  # monsoon comfort-food bump
    date_w /= date_w.sum()

    city_names = [c[0] for c in CITIES]
    city_probs = [c[1] for c in CITIES]
    reason_labels = [x[0] for x in CANCEL_REASONS]
    reason_probs = [x[1] for x in CANCEL_REASONS]

    order_dates = rng.choice(dates, size=n, p=date_w)
    order_hours = rng.choice(np.arange(24), size=n, p=HOUR_WEIGHTS)
    order_mins = rng.integers(0, 60, size=n)
    order_secs = rng.integers(0, 60, size=n)
    chosen_cities = rng.choice(city_names, size=n, p=city_probs)

    # Sort timestamps chronologically for clean sequential ORDER IDs
    ts = [
        pd.Timestamp(d) + pd.Timedelta(hours=int(h), minutes=int(m), seconds=int(s))
        for d, h, m, s in zip(order_dates, order_hours, order_mins, order_secs)
    ]
    order_idx_sorted = np.argsort(ts)

    rows = []
    for seq, raw_i in enumerate(order_idx_sorted, start=1):
        t = ts[raw_i]
        city = str(chosen_cities[raw_i])
        cg = cust_by_city[city]
        rg = rest_by_city[city]
        pg = part_by_city[city]

        # Weight restaurant choice subtly by rating so higher ratings earn more orders
        r_w = np.power(rg["rating"].to_numpy(), 3.2)
        r_w /= r_w.sum()
        cust = cg.iloc[int(rng.integers(0, len(cg)))]
        rest = rg.iloc[int(rng.choice(len(rg), p=r_w))]
        part = pg.iloc[int(rng.integers(0, len(pg)))]

        dish_list = CUISINE_CONFIG[rest["cuisine"]]["dishes"]
        dish_name, p_low, p_high = dish_list[int(rng.integers(0, len(dish_list)))]
        unit_price = round(float(rng.uniform(p_low, p_high)) / 5) * 5.0
        qty = int(rng.choice([1, 2, 3, 4], p=[0.44, 0.34, 0.15, 0.07]))
        subtotal = round(unit_price * qty, 2)

        is_plus = cust["membership_tier"] == "Plus"
        distance_km = round(float(np.clip(rng.gamma(2.6, 1.5), 0.8, 11.5)), 1)
        delivery_fee = 0.0 if (is_plus and subtotal >= 199) else round(float(18 + distance_km * 4.5), 0)

        promo_applied = bool(rng.random() < (0.48 if is_plus else 0.30))
        discount_amt = round(min(subtotal * rng.uniform(0.10, 0.25), 140.0), 2) if promo_applied else 0.0
        order_total = round(subtotal - discount_amt + delivery_fee, 2)

        payment = str(rng.choice(["UPI", "Card", "Wallet", "COD"], p=[0.62, 0.19, 0.11, 0.08]))

        is_peak = t.hour in (12, 13, 19, 20, 21)
        is_monsoon_heavy = city_monsoon[city] and t.month in (6, 7, 8, 9)
        is_weekend = t.dayofweek >= 5

        expected_min = int(round(rest["avg_prep_min"] + distance_km * 3.1 + (4 if is_peak else 0)))
        cancel_prob = 0.048 + (0.015 if is_peak else 0.0) + (0.012 if is_monsoon_heavy else 0.0)
        is_cancelled = bool(rng.random() < cancel_prob)

        expected_dt = t + pd.Timedelta(minutes=expected_min)
        if is_cancelled:
            status = "Cancelled"
            cancel_reason = str(rng.choice(reason_labels, p=reason_probs))
            delivery_dt_str = None
            actual_min = None
            delay_min = None
            cust_rating = None
        else:
            status = "Delivered"
            cancel_reason = None
            noise = float(rng.normal(-2.8, 6.4))
            peak_drag = float(rng.exponential(3.2)) if is_peak else 0.0
            rain_drag = float(rng.exponential(4.5)) if is_monsoon_heavy else 0.0
            wknd_drag = 1.6 if is_weekend else 0.0
            actual_min = max(12, int(round(expected_min + noise + peak_drag + rain_drag + wknd_drag + part["_speed_bias"])))
            delay_min = actual_min - expected_min
            delivery_dt_str = (t + pd.Timedelta(minutes=actual_min)).strftime("%Y-%m-%d %H:%M:%S")
            # Customer rating drops realistically with delivery delay
            base_r = rest["rating"] - max(0, delay_min - 5) * 0.045 + float(rng.normal(0.1, 0.45))
            cust_rating = int(np.clip(round(base_r), 1, 5)) if rng.random() < 0.72 else None

        rows.append(
            {
                "order_id": f"ORD-{seq:05d}",
                "order_time": t.strftime("%Y-%m-%d %H:%M:%S"),
                "expected_delivery_time": expected_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "delivery_time": delivery_dt_str,
                "order_status": status,
                "cancel_reason": cancel_reason,
                "customer_id": cust["customer_id"],
                "restaurant_id": rest["restaurant_id"],
                "partner_id": part["partner_id"],
                "dish_name": dish_name,
                "quantity": qty,
                "unit_price_inr": unit_price,
                "item_subtotal_inr": subtotal,
                "discount_inr": discount_amt,
                "delivery_fee_inr": delivery_fee,
                "order_total_inr": order_total,
                "payment_method": payment,
                "distance_km": distance_km,
                "expected_delivery_min": expected_min,
                "actual_delivery_min": actual_min,
                "delay_min": delay_min,
                "order_rating": cust_rating,
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(SEED)
    customers = make_customers(rng, n=1200)
    restaurants = make_restaurants(rng, n=180)
    partners_raw = make_partners(rng, n=420)
    orders = make_orders(rng, customers, restaurants, partners_raw, n=24000)

    # Drop internal simulation column before saving
    partners = partners_raw.drop(columns=["_speed_bias"])

    customers.to_csv(DATA_DIR / "customers.csv", index=False)
    restaurants.to_csv(DATA_DIR / "restaurants.csv", index=False)
    partners.to_csv(DATA_DIR / "delivery_partners.csv", index=False)
    orders.to_csv(DATA_DIR / "orders.csv", index=False)

    # Build enriched analytics table
    odt = pd.to_datetime(orders["order_time"])
    enriched = (
        orders.assign(
            order_date=odt.dt.strftime("%Y-%m-%d"),
            order_month=odt.dt.month,
            order_month_name=odt.dt.strftime("%b"),
            order_hour=odt.dt.hour,
            day_of_week=odt.dt.strftime("%a"),
            day_type=np.where(odt.dt.dayofweek >= 5, "Weekend", "Weekday"),
            meal_window=odt.dt.hour.map(assign_meal_window),
            is_delayed=orders["delay_min"].fillna(-1) > 0,
            net_revenue_inr=np.where(orders["order_status"] == "Delivered", orders["order_total_inr"], 0.0),
        )
        .merge(
            customers[["customer_id", "customer_name", "city", "membership_tier"]].rename(
                columns={"city": "customer_city"}
            ),
            on="customer_id",
            how="left",
        )
        .merge(
            restaurants[["restaurant_id", "restaurant_name", "cuisine", "city", "rating"]].rename(
                columns={"city": "city", "rating": "restaurant_rating"}
            ),
            on="restaurant_id",
            how="left",
        )
        .merge(
            partners[["partner_id", "partner_name", "vehicle_type"]],
            on="partner_id",
            how="left",
        )
    )
    enriched.to_csv(DATA_DIR / "orders_analytics.csv", index=False)

    # Build compact payload for offline interactive index.html
    cities = sorted(restaurants["city"].unique().tolist())
    cuisines = sorted(restaurants["cuisine"].unique().tolist())
    dishes = sorted(orders["dish_name"].unique().tolist())
    payments = sorted(orders["payment_method"].unique().tolist())
    rest_sorted = restaurants.sort_values("restaurant_id").reset_index(drop=True)
    rest_id_to_idx = {rid: i for i, rid in enumerate(rest_sorted["restaurant_id"])}
    part_sorted = partners.sort_values("partner_id").reset_index(drop=True)
    part_id_to_idx = {pid: i for i, pid in enumerate(part_sorted["partner_id"])}

    city_idx = {c: i for i, c in enumerate(cities)}
    cuisine_idx = {c: i for i, c in enumerate(cuisines)}
    dish_idx = {d: i for i, d in enumerate(dishes)}
    pay_idx = {p: i for i, p in enumerate(payments)}

    # Row tuple:
    # [is_canc(0/1), rest_idx, city_idx, cuisine_idx, dish_idx, part_idx, pay_idx,
    #  month(1..12), hour(0..23), dow(0..6), qty, order_total_int, delay_min_or_null, rating_or_null]
    dow_num = odt.dt.dayofweek.to_numpy()
    rows = []
    for i, r in enumerate(enriched.itertuples(index=False)):
        rows.append(
            [
                1 if r.order_status == "Cancelled" else 0,
                rest_id_to_idx[r.restaurant_id],
                city_idx[r.city],
                cuisine_idx[r.cuisine],
                dish_idx[r.dish_name],
                part_id_to_idx[r.partner_id],
                pay_idx[r.payment_method],
                int(r.order_month),
                int(r.order_hour),
                int(dow_num[i]),
                int(r.quantity),
                int(round(r.order_total_inr)),
                None if pd.isna(r.delay_min) else int(round(r.delay_min)),
                None if pd.isna(r.order_rating) else int(r.order_rating),
            ]
        )

    payload = {
        "meta": {
            "cities": cities,
            "cuisines": cuisines,
            "dishes": dishes,
            "payments": payments,
            "restaurants": [
                [r.restaurant_id, r.restaurant_name, cuisine_idx[r.cuisine], city_idx[r.city], float(r.rating)]
                for r in rest_sorted.itertuples(index=False)
            ],
            "partners": [
                [r.partner_id, r.partner_name, city_idx[r.city], r.vehicle_type]
                for r in part_sorted.itertuples(index=False)
            ],
            "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        },
        "rows": rows,
    }
    js_path = ASSETS_DIR / "dashboard_data.js"
    js_path.write_text(
        "window.ORDER_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )

    deliv = enriched[enriched["order_status"] == "Delivered"]
    canc = enriched[enriched["order_status"] == "Cancelled"]
    print(f"Generated customers.csv: {len(customers):,} | restaurants.csv: {len(restaurants):,} | delivery_partners.csv: {len(partners):,}")
    print(f"Generated orders.csv: {len(orders):,} | orders_analytics.csv: {len(enriched):,} | dashboard_data.js: {js_path.stat().st_size/1e3:.1f} KB")
    print(f"Delivered: {len(deliv):,} ({len(deliv)/len(orders)*100:.2f}%) | Cancelled: {len(canc):,} ({len(canc)/len(orders)*100:.2f}%)")
    print(f"Net Revenue (Delivered): INR {deliv['order_total_inr'].sum():,.2f} | Gross: INR {orders['order_total_inr'].sum():,.2f}")
    print(f"Avg Order Value (Net): INR {deliv['order_total_inr'].mean():,.2f} | Late Rate (>ETA): {(deliv['delay_min']>0).mean()*100:.2f}%")
    print(f"Avg Actual Delivery: {deliv['actual_delivery_min'].mean():.1f} min | City Match Rate: {(enriched['customer_city']==enriched['city']).mean()*100:.1f}%")
    print(f"Avg Order Rating: {deliv['order_rating'].mean():.2f} | Peak vs Off-Peak late rate: {(deliv[deliv['order_hour'].isin([12,13,19,20,21])]['delay_min']>0).mean()*100:.1f}% vs {(deliv[~deliv['order_hour'].isin([12,13,19,20,21])]['delay_min']>0).mean()*100:.1f}%")


if __name__ == "__main__":
    main()
