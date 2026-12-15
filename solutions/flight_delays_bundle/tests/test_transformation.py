from datetime import date, datetime

from flight_delays.transformation import daily_delay_summary


def test_daily_delay_summary_one_row_per_day(spark):
    silver = spark.createDataFrame(
        [("FL1", datetime(2026, 1, 5, 10, 0), 10.0),
         ("FL2", datetime(2026, 1, 5, 14, 0), 20.0),
         ("FL3", datetime(2026, 1, 6, 9, 0), 0.0)],
        ["flight_id", "scheduled_departure_time", "delay_minutes"],
    )
    rows = {r.flight_date: r for r in daily_delay_summary(silver).collect()}

    assert set(rows) == {date(2026, 1, 5), date(2026, 1, 6)}
    first_day = rows[date(2026, 1, 5)]
    assert first_day.flights == 2
    assert first_day.avg_delay_minutes == 15.0
    # Only the 20-minute delay is above the 15-minute threshold
    assert first_day.share_delayed == 0.5
