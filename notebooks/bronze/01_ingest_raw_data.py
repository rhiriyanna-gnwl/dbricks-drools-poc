# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze Layer - Raw Data Ingestion
# MAGIC 
# MAGIC This notebook ingests raw data from source systems into the Bronze layer.
# MAGIC 
# MAGIC **Purpose:** 
# MAGIC - Ingest raw data with minimal transformation
# MAGIC - Capture source metadata
# MAGIC - Store in Delta Lake format
# MAGIC 
# MAGIC **Medallion Layer:** Bronze (Raw)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------
# Import required modules
from src.utils.log_writer import get_logger
from src.config.config_manager import ConfigManager

# Initialize logger and config
logger = get_logger()
config = ConfigManager()

# COMMAND ----------
# MAGIC %md
# MAGIC ## Parameters

# COMMAND ----------
# Define notebook parameters
dbutils.widgets.text("source_path", "/mnt/raw/data", "Source Data Path")
dbutils.widgets.text("target_table", "bronze_raw_data", "Target Table Name")
dbutils.widgets.text("date", "", "Processing Date (YYYY-MM-DD)")

# Get parameter values
source_path = dbutils.widgets.get("source_path")
target_table = dbutils.widgets.get("target_table")
processing_date = dbutils.widgets.get("date")

logger.info(f"Parameters - Source: {source_path}, Target: {target_table}, Date: {processing_date}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------
# Get configuration
catalog = config.get('databricks.catalog')
schema = config.get('databricks.schema')
bronze_path = config.get('data_paths.bronze')

# Construct fully qualified table name
full_table_name = f"{catalog}.{schema}.{target_table}"

logger.info(f"Target table: {full_table_name}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Data Ingestion

# COMMAND ----------
# Read raw data
try:
    logger.info(f"Reading data from {source_path}")
    
    # Read data (adjust format as needed)
    raw_df = spark.read \
        .format("parquet") \
        .load(source_path)
    
    # Add metadata columns
    from pyspark.sql.functions import current_timestamp, lit
    
    bronze_df = raw_df \
        .withColumn("ingestion_timestamp", current_timestamp()) \
        .withColumn("source_path", lit(source_path)) \
        .withColumn("processing_date", lit(processing_date))
    
    logger.info(f"Data loaded successfully. Row count: {bronze_df.count()}")
    
    # Show sample
    display(bronze_df.limit(10))
    
except Exception as e:
    logger.error(f"Failed to read data: {str(e)}", exc_info=True)
    raise

# COMMAND ----------
# MAGIC %md
# MAGIC ## Write to Bronze Layer

# COMMAND ----------
# Write to Delta table
try:
    logger.info(f"Writing data to {full_table_name}")
    
    bronze_df.write \
        .format("delta") \
        .mode("append") \
        .option("mergeSchema", "true") \
        .saveAsTable(full_table_name)
    
    logger.info("Data written successfully to Bronze layer")
    
except Exception as e:
    logger.error(f"Failed to write data: {str(e)}", exc_info=True)
    raise

# COMMAND ----------
# MAGIC %md
# MAGIC ## Validation

# COMMAND ----------
# Validate the write
try:
    result_df = spark.table(full_table_name)
    result_count = result_df.count()
    
    logger.info(f"Validation - Total rows in table: {result_count}")
    
    # Display summary statistics
    display(result_df.describe())
    
except Exception as e:
    logger.error(f"Validation failed: {str(e)}", exc_info=True)
    raise

# COMMAND ----------
# Return success message
dbutils.notebook.exit(f"SUCCESS: Ingested data to {full_table_name}")
