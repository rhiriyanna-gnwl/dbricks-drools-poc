-- Create Bronze Layer Schema and Tables

-- Create database/schema if not exists
CREATE SCHEMA IF NOT EXISTS ${catalog}.${schema}
COMMENT 'Bronze layer schema for raw data ingestion';

-- Example: Create bronze raw data table
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.bronze_raw_data (
    id BIGINT,
    column_name STRING,
    amount DECIMAL(18,2),
    timestamp TIMESTAMP,
    ingestion_timestamp TIMESTAMP,
    source_path STRING,
    processing_date STRING
)
USING DELTA
PARTITIONED BY (processing_date)
COMMENT 'Bronze layer - Raw data from source systems';

-- Enable Change Data Feed for CDC
ALTER TABLE ${catalog}.${schema}.bronze_raw_data 
SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
