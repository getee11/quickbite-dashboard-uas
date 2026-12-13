-- Tiap baris berisi nama pemeriksaan, hasil aktual, serta nilai acuan sampel UAS.
SELECT 'pesanan', COUNT(*), 3000 FROM fact_orders_uas
UNION ALL SELECT 'omzet INR', SUM(sales_amount), 18714798 FROM fact_orders_uas
UNION ALL SELECT 'pesanan Juni 2020', COUNT(*), 54 FROM fact_orders_uas WHERE order_date LIKE '2020-06-%'
UNION ALL SELECT 'omzet Juni 2020', SUM(sales_amount), 105370 FROM fact_orders_uas WHERE order_date LIKE '2020-06-%'
UNION ALL SELECT 'pesanan tanpa ID restoran', COUNT(*), 29 FROM fact_orders_uas WHERE restaurant_id IS NULL
UNION ALL SELECT 'omzet tanpa ID restoran', SUM(sales_amount), 290276 FROM fact_orders_uas WHERE restaurant_id IS NULL
UNION ALL SELECT 'omzet mart penjualan', SUM(total_revenue), 18714798 FROM view_executive_sales
UNION ALL SELECT 'omzet mart merchant', SUM(merchant_sales), 18714798 FROM view_merchant_performance
UNION ALL SELECT 'omzet mart demografi', SUM(segment_sales), 18714798 FROM view_customer_demographics
UNION ALL SELECT 'pesanan berprofil', SUM(order_volume), 3000 FROM view_customer_demographics;
