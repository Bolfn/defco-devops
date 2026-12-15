"""Entry points of the job's wheel tasks. Each reads its arguments, does one step and writes one table.
All tables start with demo_, so they stay apart from the course's own tables."""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from flight_ops import transforms

SOURCE_TABLE = "skyflow.bronze.flight_assignments"


def _args(*extra: str) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", required=True)
    parser.add_argument("--schema", required=True)
    for name in extra:
        parser.add_argument(f"--{name}", required=True)
    return parser.parse_args()


def _spark(catalog: str) -> SparkSession:
    # On serverless compute, getOrCreate returns the session the task already runs in
    spark = SparkSession.builder.getOrCreate()
    spark.sql(f"USE CATALOG `{catalog}`")
    return spark


def ingest() -> None:
    """Copy the source into demo_bronze, stamped with the run that wrote it."""
    a = _args("run-date", "run-id")
    spark = _spark(a.catalog)
    bronze = (
        spark.table(SOURCE_TABLE)
        .withColumn("_run_date", F.lit(a.run_date))
        .withColumn("_run_id", F.lit(a.run_id))
    )
    bronze.write.mode("overwrite").saveAsTable(f"{a.schema}.demo_bronze_flight_assignments")
    print(f"demo_bronze_flight_assignments: {bronze.count()} rows, run {a.run_id} on {a.run_date}")


def check_quality() -> None:
    """Measure the share of unusable rows and hand it to the quality gate as a task value."""
    a = _args()
    spark = _spark(a.catalog)
    share = transforms.bad_row_share(spark.table(f"{a.schema}.demo_bronze_flight_assignments"))
    print(f"Share of unusable rows: {share}")
    # Task values are how one task passes a value to the tasks after it
    from databricks.sdk.runtime import dbutils
    dbutils.jobs.taskValues.set(key="bad_share", value=share)


def build_silver() -> None:
    a = _args()
    spark = _spark(a.catalog)
    silver = transforms.clean(spark.table(f"{a.schema}.demo_bronze_flight_assignments"))
    silver.write.mode("overwrite").saveAsTable(f"{a.schema}.demo_silver_flight_assignments")
    print(f"demo_silver_flight_assignments: {silver.count()} rows")


def build_gold() -> None:
    """One entry point, two tasks: --summary picks the gold table."""
    a = _args("summary")
    spark = _spark(a.catalog)
    silver = spark.table(f"{a.schema}.demo_silver_flight_assignments")
    build = {"daily": transforms.daily_summary, "aircraft": transforms.aircraft_summary}[a.summary]
    gold = build(silver)
    gold.write.mode("overwrite").saveAsTable(f"{a.schema}.demo_gold_{a.summary}_delay_summary")
    print(f"demo_gold_{a.summary}_delay_summary: {gold.count()} rows")


def quarantine() -> None:
    """The gate said no: keep the unusable rows, with the run that found them, and fail loudly."""
    a = _args("run-id")
    spark = _spark(a.catalog)
    bad = (
        spark.table(f"{a.schema}.demo_bronze_flight_assignments")
        .filter(transforms.is_unusable())
        .withColumn("_quarantined_by_run", F.lit(a.run_id))
    )
    bad.write.mode("append").saveAsTable(f"{a.schema}.demo_quarantine_flight_assignments")
    # The run ends red, so the failure shows in the job's run list and in any alert on it
    raise RuntimeError(f"Quality gate failed: {bad.count()} unusable rows kept in "
                       "demo_quarantine_flight_assignments")
