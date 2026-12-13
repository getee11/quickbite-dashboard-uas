CREATE VIEW view_executive_sales AS 
        WITH monthly AS (
            SELECT date(order_date, 'start of month') AS month_start,
                   SUM(sales_amount) AS total_revenue, COUNT(*) AS order_volume
            FROM fact_orders_uas GROUP BY 1
        )
        SELECT m.*, 1.0*m.total_revenue/m.order_volume AS aov,
               p.total_revenue AS prior_month_revenue,
               1.0*(m.total_revenue-p.total_revenue)/NULLIF(p.total_revenue,0) AS monthly_growth,
               y.total_revenue AS prior_year_revenue
        FROM monthly m
        LEFT JOIN monthly p ON p.month_start=date(m.month_start,'-1 month')
        LEFT JOIN monthly y ON y.month_start=date(m.month_start,'-1 year');

CREATE VIEW view_merchant_performance AS 
        WITH sales AS (
            SELECT restaurant_id, COUNT(*) AS order_volume, SUM(sales_amount) AS merchant_sales
            FROM fact_orders_uas GROUP BY restaurant_id
        ), ranked AS (
            SELECT restaurant_id, DENSE_RANK() OVER (ORDER BY merchant_sales DESC) AS merchant_rank
            FROM sales WHERE restaurant_id IS NOT NULL
        )
        SELECT s.*, r.name AS restaurant_name, r.city,
               CASE WHEN r.restaurant_id IS NULL THEN 'Tanpa profil' ELSE 'Ada profil' END AS profile_status,
               CASE WHEN trim(r.rating) GLOB '[0-5].[0-9]' OR trim(r.rating) GLOB '[0-5]'
                    THEN CASE WHEN CAST(r.rating AS REAL)<=5 THEN CAST(r.rating AS REAL) END
               END AS average_rating,
               CAST(NULL AS REAL) AS delivery_time_index, k.merchant_rank
        FROM sales s LEFT JOIN dim_restaurants_uas r ON r.restaurant_id=s.restaurant_id
        LEFT JOIN ranked k ON k.restaurant_id=s.restaurant_id;

CREATE VIEW view_customer_demographics AS 
        WITH segments AS (
            SELECT o.user_id, o.sales_amount,
                   CASE WHEN u.Age<18 THEN '<18' WHEN u.Age<25 THEN '18-24'
                        WHEN u.Age<35 THEN '25-34' ELSE '35+' END AS age_group,
                   trim(u.Gender) AS gender
            
    FROM fact_orders_uas o
    INNER JOIN dim_users_uas u ON u.user_id = o.user_id
    WHERE typeof(u.Age) = 'integer' AND u.Age BETWEEN 0 AND 120
      AND lower(trim(u.Gender)) NOT IN ('', 'unknown', 'tidak diketahui', 'n/a', 'null', '-')

        ), cells AS (
            SELECT age_group, gender, COUNT(DISTINCT user_id) AS customer_count,
                   COUNT(*) AS order_volume, SUM(sales_amount) AS segment_sales
            FROM segments GROUP BY age_group,gender
        )
        SELECT cells.*, SUM(segment_sales) OVER (PARTITION BY age_group) AS age_group_spend,
               1.0*SUM(segment_sales) OVER (PARTITION BY gender)/
               NULLIF(SUM(segment_sales) OVER (),0) AS gender_sales_distribution
        FROM cells;

