from pyspark.sql import DataFrame, SparkSession

SOURCE_TABLE = "skyflow.bronze.flight_assignments"


def read_flight_assignments(spark: SparkSession) -> DataFrame:
    """The flight assignments as they arrive in Skyflow; the job copies them into its bronze table."""
    return spark.table(SOURCE_TABLE)
