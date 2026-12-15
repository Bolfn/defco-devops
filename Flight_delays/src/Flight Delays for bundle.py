# Databricks notebook source
# MAGIC %md
# MAGIC <div style="text-align: center; line-height: 0; padding-top: 9px;">
# MAGIC   <img class="only-on-light" src="https://paocontentstorage.blob.core.windows.net/geospatial/notebook_header.png" alt="Datapao Education" width="600">
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,Introduction
# MAGIC %md
# MAGIC # Flight Delays for bundle
# MAGIC In this notebook:
# MAGIC - Copy flight assignments from the Skyflow bronze layer into a bronze table in your catalog
# MAGIC - Clean them into a silver table
# MAGIC - Sum up the daily delays in a gold table

# COMMAND ----------

# MAGIC %md
# MAGIC Estimated time: part of Section 4 of notebook 02

# COMMAND ----------

# MAGIC %md
# MAGIC This is the Flight Delays notebook prepared for a bundle. The catalog, the schema and the table prefix are no longer fixed in the code: the notebook reads them from three widgets, and a job fills the widgets from its job parameters. The rest of the notebook is the same.

# COMMAND ----------

# DBTITLE 1,Read job parameters
from pyspark.sql import functions as F

# The job passes these values in as job parameters.
# For a run by hand, type your catalog into the catalog widget first.
dbutils.widgets.text("catalog", "")
dbutils.widgets.text("target_schema", "dev")
# manual_ for runs by hand and the clicked job; the bundle's job passes an empty value
dbutils.widgets.text("table_prefix", "manual_")
catalog = dbutils.widgets.get("catalog")

# COMMAND ----------

# DBTITLE 1,Set target schema
target_schema = dbutils.widgets.get("target_schema")
table_prefix = dbutils.widgets.get("table_prefix")

spark.sql(f"USE CATALOG `{catalog}`")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Copy flight assignments into a bronze table

# COMMAND ----------

# DBTITLE 1,Write bronze table
bronze = spark.table("skyflow.bronze.flight_assignments")
bronze.write.mode("overwrite").saveAsTable(f"{target_schema}.{table_prefix}bronze_flight_assignments")

print(f"{table_prefix}bronze_flight_assignments: {bronze.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Clean them into a silver table

# COMMAND ----------

# DBTITLE 1,Write silver table
silver = (
    spark.table(f"{target_schema}.{table_prefix}bronze_flight_assignments")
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
silver.write.mode("overwrite").saveAsTable(f"{target_schema}.{table_prefix}silver_flight_assignments")

print(f"{table_prefix}silver_flight_assignments: {silver.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Sum up the daily delays in a gold table

# COMMAND ----------

# DBTITLE 1,Write gold table
gold = (
    spark.table(f"{target_schema}.{table_prefix}silver_flight_assignments")
    .groupBy(F.to_date("scheduled_departure_time").alias("flight_date"))
    .agg(
        F.count("*").alias("flights"),
        F.round(F.avg("delay_minutes"), 1).alias("avg_delay_minutes"),
        # A flight counts as delayed after 15 minutes
        F.round(F.avg((F.col("delay_minutes") > 15).cast("int")), 3).alias("share_delayed"),
    )
)
gold.write.mode("overwrite").saveAsTable(f"{target_schema}.{table_prefix}gold_daily_delay_summary")

display(spark.table(f"{target_schema}.{table_prefix}gold_daily_delay_summary").orderBy("flight_date"))

# COMMAND ----------

# MAGIC %md
# MAGIC Instructor note: back to notebook 02, Section 4.
