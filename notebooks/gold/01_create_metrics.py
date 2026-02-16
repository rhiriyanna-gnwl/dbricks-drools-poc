# Databricks notebook source
# MAGIC %md
# MAGIC # Gold Layer - Business Aggregations
# MAGIC 
# MAGIC This notebook creates business-level aggregations from Silver layer data.
# MAGIC 
# MAGIC **Purpose:**
# MAGIC - Create business metrics
# MAGIC - Build aggregated dimensions
# MAGIC - Optimize for analytics
# MAGIC 
# MAGIC **Medallion Layer:** Gold (Aggregated)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------
from src.utils.log_writer import get_logger
from src.config.config_manager import ConfigManager
from pyspark.sql.functions import col, sum, count, avg, max, min, date_trunc

logger = get_logger()
config = ConfigManager()

# COMMAND ----------
# MAGIC %md
# MAGIC ## Parameters

# COMMAND ----------
dbutils.widgets.text("source_table", "silver_clean_data", "Source Table")
dbutils.widgets.text("target_table", "gold_daily_metrics", "Target Table")

source_table = dbutils.widgets.get("source_table")
target_table = dbutils.widgets.get("target_table")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Read Silver Data

# COMMAND ----------
catalog = config.get('databricks.catalog')
schema = config.get('databricks.schema')

source_table_name = f"{catalog}.{schema}.{source_table}"
target_table_name = f"{catalog}.{schema}.{target_table}"

logger.info(f"Reading from {source_table_name}")
silver_df = spark.table(source_table_name)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Business Aggregations

# COMMAND ----------
# Create daily aggregations (adjust based on your business logic)
logger.info("Creating business aggregations")

gold_df = silver_df \
    .groupBy(
        date_trunc("day", col("timestamp")).alias("date"),
        col("category")
    ) \
    .agg(
        count("*").alias("record_count"),
        sum(col("amount")).alias("total_amount"),
        avg(col("amount")).alias("avg_amount"),
        max(col("amount")).alias("max_amount"),
        min(col("amount")).alias("min_amount")
    ) \
    .orderBy("date", "category")

logger.info(f"Gold records: {gold_df.count()}")
display(gold_df)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Write to Gold Layer

# COMMAND ----------
logger.info(f"Writing to {target_table_name}")

gold_df.write \
    .format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable(target_table_name)

logger.info("Data written successfully to Gold layer")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Optimize Table

# COMMAND ----------
# Optimize Delta table for query performance
logger.info("Optimizing table")

spark.sql(f"OPTIMIZE {target_table_name}")
spark.sql(f"ANALYZE TABLE {target_table_name} COMPUTE STATISTICS")

logger.info("Optimization complete")

# COMMAND ----------
dbutils.notebook.exit(f"SUCCESS: Created {gold_df.count()} aggregated records in {target_table_name}")
