from datetime import datetime

from flight_delays.cleaning import (
    add_delay_minutes,
    clean,
    deduplicate,
    drop_incomplete_rows,
    standardise_ids,
)

COLUMNS = ["flight_id", "tail_number", "scheduled_departure_time", "actual_departure_time"]
T10 = datetime(2026, 1, 5, 10, 0)
T1030 = datetime(2026, 1, 5, 10, 30)


def test_drop_incomplete_rows_keeps_only_complete_rows(spark):
    df = spark.createDataFrame(
        [("FL1", "ab1", T10, T1030),
         (None, "ab2", T10, T1030),
         ("FL3", "ab3", None, T1030),
         ("FL4", "ab4", T10, None)],
        COLUMNS,
    )
    assert [r.flight_id for r in drop_incomplete_rows(df).collect()] == ["FL1"]


def test_standardise_ids_trims_and_upper_cases(spark):
    df = spark.createDataFrame([(" FL1 ", " ab1", T10, T1030)], COLUMNS)
    row = standardise_ids(df).first()
    assert (row.flight_id, row.tail_number) == ("FL1", "AB1")


def test_deduplicate_keeps_one_row_per_flight(spark):
    df = spark.createDataFrame(
        [("FL1", "AB1", T10, T1030), ("FL1", "AB1", T10, T1030), ("FL2", "AB2", T10, T1030)],
        COLUMNS,
    )
    assert deduplicate(df).count() == 2


def test_add_delay_minutes(spark):
    df = spark.createDataFrame([("FL1", "AB1", T10, T1030)], COLUMNS)
    assert add_delay_minutes(df).first().delay_minutes == 30.0


def test_clean_counts_a_flight_id_with_spaces_once(spark):
    df = spark.createDataFrame(
        [("FL1", "ab1", T10, T1030), (" FL1", "AB1 ", T10, T1030)],
        COLUMNS,
    )
    assert clean(df).count() == 1
