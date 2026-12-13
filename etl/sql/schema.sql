CREATE TABLE dim_users_uas (
    user_id INTEGER PRIMARY KEY, age INTEGER NOT NULL CHECK(age BETWEEN 0 AND 120),
    gender TEXT NOT NULL CHECK(length(trim(gender)) > 0)
);
CREATE TABLE dim_restaurants_uas (
    restaurant_id INTEGER PRIMARY KEY, name TEXT, city TEXT, rating TEXT
);
CREATE TABLE fact_orders_uas (
    order_date TEXT NOT NULL, sales_qty INTEGER NOT NULL,
    sales_amount INTEGER NOT NULL, currency TEXT NOT NULL CHECK(currency='INR'),
    user_id INTEGER NOT NULL REFERENCES dim_users_uas(user_id), restaurant_id REAL
);
-- Katalog restoran dapat belum mencakup ID tertentu pada fakta.
