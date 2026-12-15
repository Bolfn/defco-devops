from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def drop_incomplete_rows(df: DataFrame) -> DataFrame:
    """Drop rows that cannot be used: no flight ID or no departure times."""
    return df.filter(
        F.col("flight_id").isNotNull()
        & F.col("scheduled_departure_time").isNotNull()
        & F.col("actual_departure_time").isNotNull()
    )


def standardise_ids(df: DataFrame) -> DataFrame:
    """Same format for every ID, so " FL1" and "FL1" count as one flight."""
    return (
        df.withColumn("flight_id", F.trim("flight_id"))
        .withColumn("tail_number", F.upper(F.trim("tail_number")))
    )


def deduplicate(df: DataFrame) -> DataFrame:
    """One row per flight."""
    return df.dropDuplicates(["flight_id"])


def add_delay_minutes(df: DataFrame) -> DataFrame:
    return df.withColumn(
        "delay_minutes",
        (F.unix_timestamp("actual_departure_time")
         - F.unix_timestamp("scheduled_departure_time")) / 60,
    )


def clean(df: DataFrame) -> DataFrame:
    """Bronze to silver, in the same order as the Flight Delays notebook of notebook 01."""
    return add_delay_minutes(deduplicate(standardise_ids(drop_incomplete_rows(df))))
