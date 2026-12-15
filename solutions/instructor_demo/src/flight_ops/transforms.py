"""Pure DataFrame functions: no tables, no Spark session of their own, so unit tests can call them."""
from pyspark.sql import Column, DataFrame
from pyspark.sql import functions as F

# A flight counts as delayed after this many minutes
DELAY_THRESHOLD_MINUTES = 15


def is_unusable() -> Column:
    """True for a row the job cannot use: no flight ID, a departure time missing, or a departure
    before its schedule by more than a day (the generator reverses some timestamps)."""
    return (
        F.col("flight_id").isNull()
        | F.col("scheduled_departure_time").isNull()
        | F.col("actual_departure_time").isNull()
        | (F.unix_timestamp("actual_departure_time")
           < F.unix_timestamp("scheduled_departure_time") - 86400)
    )


def bad_row_share(df: DataFrame) -> float:
    """Share of unusable rows, between 0 and 1. An empty table counts as all bad."""
    row = df.agg(F.count("*").alias("rows"), F.sum(is_unusable().cast("int")).alias("bad")).first()
    if not row["rows"]:
        return 1.0
    return round(row["bad"] / row["rows"], 4)


def clean(df: DataFrame) -> DataFrame:
    """Bronze to silver: usable rows only, IDs in one format, one row per flight, with delay_minutes."""
    return (
        df.filter(~is_unusable())
        .withColumn("flight_id", F.trim("flight_id"))
        .withColumn("tail_number", F.upper(F.trim("tail_number")))
        .dropDuplicates(["flight_id"])
        .withColumn(
            "delay_minutes",
            (F.unix_timestamp("actual_departure_time")
             - F.unix_timestamp("scheduled_departure_time")) / 60,
        )
    )


def daily_summary(silver: DataFrame) -> DataFrame:
    """One row per day: flights, average delay and the share of delayed flights."""
    return silver.groupBy(F.to_date("scheduled_departure_time").alias("flight_date")).agg(
        F.count("*").alias("flights"),
        F.round(F.avg("delay_minutes"), 1).alias("avg_delay_minutes"),
        F.round(F.avg((F.col("delay_minutes") > DELAY_THRESHOLD_MINUTES).cast("int")), 3)
        .alias("share_delayed"),
    )


def aircraft_summary(silver: DataFrame) -> DataFrame:
    """One row per aircraft: flights, average and longest delay."""
    return silver.groupBy("tail_number").agg(
        F.count("*").alias("flights"),
        F.round(F.avg("delay_minutes"), 1).alias("avg_delay_minutes"),
        F.round(F.max("delay_minutes"), 1).alias("max_delay_minutes"),
    )
