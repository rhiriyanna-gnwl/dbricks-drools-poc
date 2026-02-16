-- Create Gold Layer Tables and Views

-- Create gold daily metrics table
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.gold_daily_metrics (
    date DATE,
    category STRING,
    record_count BIGINT,
    total_amount DECIMAL(18,2),
    avg_amount DECIMAL(18,2),
    max_amount DECIMAL(18,2),
    min_amount DECIMAL(18,2),
    created_timestamp TIMESTAMP
)
USING DELTA
PARTITIONED BY (date)
COMMENT 'Gold layer - Daily business metrics aggregations';

-- Create optimized view for reporting
CREATE OR REPLACE VIEW ${catalog}.${schema}.vw_daily_summary AS
SELECT 
    date,
    category,
    record_count,
    total_amount,
    avg_amount,
    ROUND(avg_amount, 2) AS avg_amount_rounded,
    max_amount,
    min_amount
FROM ${catalog}.${schema}.gold_daily_metrics
WHERE date >= CURRENT_DATE - INTERVAL 90 DAYS
ORDER BY date DESC, category;

-- Set table properties for optimization
ALTER TABLE ${catalog}.${schema}.gold_daily_metrics
SET TBLPROPERTIES (
    'delta.autoOptimize.optimizeWrite' = 'true',
    'delta.autoOptimize.autoCompact' = 'true'
);
