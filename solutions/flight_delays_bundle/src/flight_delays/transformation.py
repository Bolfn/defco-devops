from pyspark.sql import DataFrame
from pyspark.sql import functions as F

# A flight counts as delayed after this many minutes
DELAY_THRESHOLD_MINUTES = 15


def daily_delay_summary(silver: DataFrame) -> DataFrame:
    """Silver to gold: one row per day with flights, average delay and the share of delayed flights."""
    return (
        silver.groupBy(F.to_date("scheduled_departure_time").alias("flight_date"))
        .agg(
            F.count("*").alias("flights"),
            F.round(F.avg("delay_minutes"), 1).alias("avg_delay_minutes"),
            F.round(
                F.avg((F.col("delay_minutes") > DELAY_THRESHOLD_MINUTES).cast("int")), 3
            ).alias("share_delayed"),
        )
    )
