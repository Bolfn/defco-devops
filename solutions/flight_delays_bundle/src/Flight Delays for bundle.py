# Databricks notebook source
# MAGIC %md
# MAGIC # Flight Delays for bundle
# MAGIC The job's notebook in the complete bundle. It does the same as the Flight Delays notebook of
# MAGIC notebook 01, but takes the steps from the package `flight_delays` next to it, so the unit
# MAGIC tests in `tests/` check the same code that the job runs.

# COMMAND ----------

# DBTITLE 1,Read job parameters
# The job passes these values in as job parameters.
# For a run by hand, type your catalog into the catalog widget first.
dbutils.widgets.text("catalog", "")
dbutils.widgets.text("target_schema", "dev")
# manual_ for runs by hand; the bundle's job passes an empty value
dbutils.widgets.text("table_prefix", "manual_")
catalog = dbutils.widgets.get("catalog")
target_schema = dbutils.widgets.get("target_schema")
table_prefix = dbutils.widgets.get("table_prefix")

spark.sql(f"USE CATALOG `{catalog}`")

# COMMAND ----------

# DBTITLE 1,Import the job's steps
# The notebook's own folder, src/, is on the Python path, so the package next to it imports directly
from flight_delays.cleaning import clean
from flight_delays.ingestion import read_flight_assignments
from flight_delays.transformation import daily_delay_summary

# COMMAND ----------

# DBTITLE 1,Write bronze table
bronze_table = f"{target_schema}.{table_prefix}bronze_flight_assignments"
read_flight_assignments(spark).write.mode("overwrite").saveAsTable(bronze_table)

print(f"{bronze_table}: {spark.table(bronze_table).count()} rows")

# COMMAND ----------

# DBTITLE 1,Write silver table
silver_table = f"{target_schema}.{table_prefix}silver_flight_assignments"
clean(spark.table(bronze_table)).write.mode("overwrite").saveAsTable(silver_table)

print(f"{silver_table}: {spark.table(silver_table).count()} rows")

# COMMAND ----------

# DBTITLE 1,Write gold table
gold_table = f"{target_schema}.{table_prefix}gold_daily_delay_summary"
daily_delay_summary(spark.table(silver_table)).write.mode("overwrite").saveAsTable(gold_table)

display(spark.table(gold_table).orderBy("flight_date"))
