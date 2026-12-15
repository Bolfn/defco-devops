import os
import sys

import pytest
from pyspark.sql import SparkSession

# The Spark workers must use the same Python as the tests, or Spark refuses to run them
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)


@pytest.fixture(scope="session")
def spark():
    """A small local Spark session, shared by every test. Needs Java, which the Codespace has."""
    session = (
        SparkSession.builder.master("local[1]")
        .appName("flight_delays_tests")
        .config("spark.sql.shuffle.partitions", "1")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )
    yield session
    session.stop()
