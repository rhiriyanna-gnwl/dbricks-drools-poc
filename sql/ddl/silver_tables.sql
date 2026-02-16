-- Create Silver Layer Tables

-- Create silver clean data table
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.silver_clean_data (
    id BIGINT,
    business_key STRING,
    column_name STRING,
    cleaned_column STRING,
    amount DECIMAL(18,2),
    is_valid BOOLEAN,
    timestamp TIMESTAMP,
    ingestion_timestamp TIMESTAMP,
    updated_timestamp TIMESTAMP
)
USING DELTA
PARTITIONED BY (DATE(timestamp))
COMMENT 'Silver layer - Cleaned and validated data';

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_business_key 
ON ${catalog}.${schema}.silver_clean_data (business_key);

-- Enable Change Data Feed
ALTER TABLE ${catalog}.${schema}.silver_clean_data 
SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
