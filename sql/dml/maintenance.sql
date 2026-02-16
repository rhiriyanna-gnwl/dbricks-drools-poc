-- DML Operations for Data Management

-- Refresh statistics for query optimization
ANALYZE TABLE ${catalog}.${schema}.bronze_raw_data COMPUTE STATISTICS;
ANALYZE TABLE ${catalog}.${schema}.silver_clean_data COMPUTE STATISTICS;
ANALYZE TABLE ${catalog}.${schema}.gold_daily_metrics COMPUTE STATISTICS;

-- Vacuum old files (run periodically)
-- Note: Adjust retention period based on requirements
VACUUM ${catalog}.${schema}.bronze_raw_data RETAIN 168 HOURS;
VACUUM ${catalog}.${schema}.silver_clean_data RETAIN 168 HOURS;
VACUUM ${catalog}.${schema}.gold_daily_metrics RETAIN 168 HOURS;

-- Optimize tables with Z-ordering
OPTIMIZE ${catalog}.${schema}.bronze_raw_data;
OPTIMIZE ${catalog}.${schema}.silver_clean_data ZORDER BY (business_key);
OPTIMIZE ${catalog}.${schema}.gold_daily_metrics ZORDER BY (date, category);
