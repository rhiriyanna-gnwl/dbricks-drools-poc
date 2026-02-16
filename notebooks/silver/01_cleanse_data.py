# Databricks notebook source
# MAGIC %md
# MAGIC # Silver Layer - Data Cleansing and Validation
# MAGIC 
# MAGIC This notebook transforms Bronze layer data into clean, validated Silver layer data.
# MAGIC 
# MAGIC **Purpose:**
# MAGIC - Cleanse and standardize data
# MAGIC - Validate data quality
# MAGIC - Remove duplicates
# MAGIC - Apply business rules
# MAGIC 
# MAGIC **Medallion Layer:** Silver (Cleaned)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------
from src.utils.log_writer import get_logger
from src.config.config_manager import ConfigManager
from pyspark.sql.functions import col, trim, upper, when, row_number
from pyspark.sql.window import Window

logger = get_logger()
config = ConfigManager()

# COMMAND ----------
# MAGIC %md
# MAGIC ## Parameters

# COMMAND ----------
dbutils.widgets.text("source_table", "bronze_raw_data", "Source Table")
dbutils.widgets.text("target_table", "silver_clean_data", "Target Table")

source_table = dbutils.widgets.get("source_table")
target_table = dbutils.widgets.get("target_table")

logger.info(f"Processing {source_table} -> {target_table}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Read Bronze Data

# COMMAND ----------
catalog = config.get('databricks.catalog')
schema = config.get('databricks.schema')

source_table_name = f"{catalog}.{schema}.{source_table}"
target_table_name = f"{catalog}.{schema}.{target_table}"

logger.info(f"Reading from {source_table_name}")

bronze_df = spark.table(source_table_name)
logger.info(f"Bronze records: {bronze_df.count()}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Data Transformation

# COMMAND ----------
# Apply transformations
logger.info("Applying transformations")

# Example transformations (adjust based on your schema)
silver_df = bronze_df \
    .filter(col("column_name").isNotNull()) \
    .withColumn("cleaned_column", trim(upper(col("column_name")))) \
    .withColumn("is_valid", when(col("amount") > 0, True).otherwise(False))

logger.info(f"Transformed records: {silver_df.count()}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Deduplication

# COMMAND ----------
# Remove duplicates based on business key
logger.info("Removing duplicates")

window_spec = Window.partitionBy("business_key").orderBy(col("ingestion_timestamp").desc())

deduplicated_df = silver_df \
    .withColumn("row_num", row_number().over(window_spec)) \
    .filter(col("row_num") == 1) \
    .drop("row_num")

logger.info(f"Deduplicated records: {deduplicated_df.count()}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Data Quality Checks

# COMMAND ----------
# Perform quality checks
total_records = deduplicated_df.count()
valid_records = deduplicated_df.filter(col("is_valid") == True).count()
invalid_records = total_records - valid_records

logger.info(f"Total: {total_records}, Valid: {valid_records}, Invalid: {invalid_records}")

if invalid_records > 0:
    logger.warning(f"Found {invalid_records} invalid records")
    # Optionally display invalid records
    display(deduplicated_df.filter(col("is_valid") == False).limit(10))

# COMMAND ----------
# MAGIC %md
# MAGIC ## Write to Silver Layer

# COMMAND ----------
logger.info(f"Writing to {target_table_name}")

deduplicated_df.write \
    .format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable(target_table_name)

logger.info("Data written successfully to Silver layer")

# COMMAND ----------
dbutils.notebook.exit(f"SUCCESS: Processed {total_records} records to {target_table_name}")
