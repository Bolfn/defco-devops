from datetime import datetime

from flight_ops import transforms

COLUMNS = ["flight_id", "tail_number", "scheduled_departure_time", "actual_departure_time"]


def t(hour, minute=0, day=1):
    return datetime(2026, 1, day, hour, minute)


def test_bad_row_share_counts_missing_and_reversed_rows(spark):
    rows = [
        ("FL1", "ha-lxa", t(6), t(6, 20)),       # fine
        ("FL2", "ha-lxb", t(7), t(7, 5)),        # fine
        (None, "ha-lxc", t(8), t(8, 10)),        # no flight ID
        ("FL4", "ha-lxd", t(9), None),           # no actual departure
        ("FL5", "ha-lxe", t(10, day=3), t(10)),  # departed two days before its schedule
    ]
    df = spark.createDataFrame(rows, COLUMNS)

    assert transforms.bad_row_share(df) == 0.6
    assert transforms.bad_row_share(df.limit(0)) == 1.0


def test_clean_then_aircraft_summary(spark):
    rows = [
        ("FL1", "ha-lxa", t(6), t(6, 30)),
        (" FL1", "HA-LXA ", t(6), t(6, 30)),     # the same flight again, with spaces
        ("FL2", " ha-lxa", t(9), t(9, 10)),
        ("FL3", "ha-lxb", t(12), t(12)),
        ("FL4", "ha-lxb", t(13), None),          # dropped: no actual departure
    ]
    silver = transforms.clean(spark.createDataFrame(rows, COLUMNS))
    summary = {r["tail_number"]: r for r in transforms.aircraft_summary(silver).collect()}

    assert silver.count() == 3
    assert set(summary) == {"HA-LXA", "HA-LXB"}
    assert summary["HA-LXA"]["flights"] == 2
    assert summary["HA-LXA"]["avg_delay_minutes"] == 20.0
    assert summary["HA-LXA"]["max_delay_minutes"] == 30.0
    assert summary["HA-LXB"]["flights"] == 1
