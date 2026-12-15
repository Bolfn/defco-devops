# Capstone

Two notebooks that work when you run them by hand. Notebook 05 of the course turns this folder into a
bundle with a job of two tasks, then validates, deploys and runs it in `dev`.

| Notebook | Reads | Writes |
|---|---|---|
| `src/nb1_bronze_to_silver.py` | `skyflow.bronze.flight_assignments` | `capstone_bronze_flight_assignments`, `capstone_silver_flight_assignments` |
| `src/nb2_silver_to_gold.py` | `capstone_silver_flight_assignments` | `capstone_gold_daily_delay_summary`, `capstone_gold_aircraft_delay_summary` |

Both notebooks read the catalog and the schema from the widgets `catalog` and `target_schema`. The
solution is in `solutions/capstone/`.
