# Databricks notebook source
# MAGIC %md
# MAGIC # NB1: bronze to silver
# MAGIC Copies the flight assignments from Skyflow into `capstone_bronze_flight_assignments` and cleans them
# MAGIC into `capstone_silver_flight_assignments`, in the catalog and schema the two widgets name.
# MAGIC
# MAGIC To run it by hand, run the first cell once, type your catalog into the `catalog` widget, then click
# MAGIC **Run all**. A job fills the widgets from its job parameters.

# COMMAND ----------

# DBTITLE 1,Read job parameters
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "")
dbutils.widgets.text("target_schema", "dev")
catalog = dbutils.widgets.get("catalog")
target_schema = dbutils.widgets.get("target_schema")

spark.sql(f"USE CATALOG `{catalog}`")

# COMMAND ----------

# DBTITLE 1,Write bronze table
bronze = spark.table("skyflow.bronze.flight_assignments")
bronze.write.mode("overwrite").saveAsTable(f"{target_schema}.capstone_bronze_flight_assignments")

print(f"capstone_bronze_flight_assignments: {bronze.count()} rows")

# COMMAND ----------

# DBTITLE 1,Write silver table
silver = (
    spark.table(f"{target_schema}.capstone_bronze_flight_assignments")
    # Drop rows that cannot be used: no flight ID or no departure times
    .filter(
        F.col("flight_id").isNotNull()
        & F.col("scheduled_departure_time").isNotNull()
        & F.col("actual_departure_time").isNotNull()
    )
    # Same format for every ID, so " FL1" and "FL1" count as one flight
    .withColumn("flight_id", F.trim("flight_id"))
    .withColumn("tail_number", F.upper(F.trim("tail_number")))
    .dropDuplicates(["flight_id"])
    .withColumn(
        "delay_minutes",
        (F.unix_timestamp("actual_departure_time")
         - F.unix_timestamp("scheduled_departure_time")) / 60,
    )
)
silver.write.mode("overwrite").saveAsTable(f"{target_schema}.capstone_silver_flight_assignments")

print(f"capstone_silver_flight_assignments: {silver.count()} rows")
