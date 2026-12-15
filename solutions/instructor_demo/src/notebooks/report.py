# Databricks notebook source
# MAGIC %md
# MAGIC # Flight ops report
# MAGIC The last task of the demo job. The job passes `catalog`, `schema` and `run_date` as base parameters.

# COMMAND ----------

dbutils.widgets.text("catalog", "")
dbutils.widgets.text("schema", "dev")
dbutils.widgets.text("run_date", "")
catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")
spark.sql(f"USE CATALOG `{catalog}`")

print(f"Report for {dbutils.widgets.get('run_date')} in {catalog}.{schema}")

# COMMAND ----------

display(spark.table(f"{schema}.demo_gold_daily_delay_summary").orderBy("flight_date"))

# COMMAND ----------

display(spark.table(f"{schema}.demo_gold_aircraft_delay_summary").orderBy("avg_delay_minutes", ascending=False).limit(10))
