# Capstone solution

The end state of notebook 05: `capstone/` with a `databricks.yml` and a job of two tasks.

| File | What it holds |
|---|---|
| `databricks.yml` | The bundle `flight_delays_capstone`, the variables `catalog` and `schema`, the targets `dev` and `prod` |
| `resources/capstone.job.yml` | The job: NB1, then NB2 with `depends_on`, both on serverless compute |
| `src/` | The two notebooks, unchanged |

Replace the values that start with `your` or `you@`, then, inside this folder:

```bash
databricks bundle validate
databricks bundle deploy -t dev
databricks bundle run -t dev capstone_job
```
