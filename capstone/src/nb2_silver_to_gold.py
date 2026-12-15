# Databricks notebook source
# MAGIC %md
# MAGIC # NB2: silver to gold
# MAGIC Reads `capstone_silver_flight_assignments`, which NB1 writes, and sums it up into two gold tables:
# MAGIC `capstone_gold_daily_delay_summary`, one row per day, and `capstone_gold_aircraft_delay_summary`,
# MAGIC one row per aircraft.
# MAGIC
# MAGIC To run it by hand, run NB1 first, then run the first cell of this notebook once, type your catalog
# MAGIC into the `catalog` widget and click **Run all**. A job fills the widgets from its job parameters.

# COMMAND ----------

# DBTITLE 1,Read job parameters
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "")
dbutils.widgets.text("target_schema", "dev")
catalog = dbutils.widgets.get("catalog")
target_schema = dbutils.widgets.get("target_schema")

spark.sql(f"USE CATALOG `{catalog}`")
silver = spark.table(f"{target_schema}.capstone_silver_flight_assignments")

# COMMAND ----------

# DBTITLE 1,Write daily gold table
daily = (
    silver.groupBy(F.to_date("scheduled_departure_time").alias("flight_date"))
    .agg(
        F.count("*").alias("flights"),
        F.round(F.avg("delay_minutes"), 1).alias("avg_delay_minutes"),
        # A flight counts as delayed after 15 minutes
        F.round(F.avg((F.col("delay_minutes") > 15).cast("int")), 3).alias("share_delayed"),
    )
)
daily.write.mode("overwrite").saveAsTable(f"{target_schema}.capstone_gold_daily_delay_summary")

print(f"capstone_gold_daily_delay_summary: {daily.count()} rows")

# COMMAND ----------

# DBTITLE 1,Write aircraft gold table
aircraft = (
    silver.groupBy("tail_number")
    .agg(
        F.count("*").alias("flights"),
        F.round(F.avg("delay_minutes"), 1).alias("avg_delay_minutes"),
        F.round(F.max("delay_minutes"), 1).alias("max_delay_minutes"),
    )
)
aircraft.write.mode("overwrite").saveAsTable(f"{target_schema}.capstone_gold_aircraft_delay_summary")

print(f"capstone_gold_aircraft_delay_summary: {aircraft.count()} rows")
