-- Sample queries for data analysis and validation

-- Check data quality in Silver layer
SELECT 
    COUNT(*) AS total_records,
    SUM(CASE WHEN is_valid THEN 1 ELSE 0 END) AS valid_records,
    SUM(CASE WHEN NOT is_valid THEN 1 ELSE 0 END) AS invalid_records,
    ROUND(100.0 * SUM(CASE WHEN is_valid THEN 1 ELSE 0 END) / COUNT(*), 2) AS valid_percentage
FROM ${catalog}.${schema}.silver_clean_data;

-- Daily trend analysis
SELECT 
    date,
    SUM(record_count) AS total_records,
    SUM(total_amount) AS daily_total,
    AVG(avg_amount) AS average_amount
FROM ${catalog}.${schema}.gold_daily_metrics
WHERE date >= CURRENT_DATE - INTERVAL 30 DAYS
GROUP BY date
ORDER BY date DESC;

-- Category performance
SELECT 
    category,
    COUNT(DISTINCT date) AS days_active,
    SUM(record_count) AS total_records,
    SUM(total_amount) AS total_revenue,
    AVG(avg_amount) AS avg_transaction
FROM ${catalog}.${schema}.gold_daily_metrics
WHERE date >= CURRENT_DATE - INTERVAL 30 DAYS
GROUP BY category
ORDER BY total_revenue DESC;
