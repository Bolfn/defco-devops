# Instructor demo: Flight ops

The optional last part of notebook 05. A bundle closer to a real project than the Flight delays
bundle. Nothing in the course builds it: the instructor shows it, and learners can read it.

| What it shows | Where |
|---|---|
| A multi-task job with a branch: a quality gate decides between building the tables and quarantining the bad rows | `resources/flight_ops.job.yml`: `check_quality`, `quality_gate` (a condition task), `outcome: "true"` and `"false"` |
| A Python wheel that `bundle deploy` builds with uv and installs on serverless compute | `artifacts` in `databricks.yml`; `environments` and `python_wheel_task` in the job; entry points in `pyproject.toml` |
| Dynamic parameters | Bundle variables per target (`max_bad_share`); job parameters; dynamic value references (`{{job.start_time.iso_date}}`, `{{job.run_id}}`); a task value (`bad_share`) that one task sets and the gate reads |
| Serverless compute everywhere | No cluster settings anywhere; the wheel tasks get their libraries from one environment |
| Two real unit tests | `tests/test_transforms.py`, against a local Spark session |
| Production settings | Retries on `ingest`, a timeout, a health rule on run duration, one run at a time, tags, a schedule that runs only in `prod`, a stricter gate in `prod` |

```text
instructor_demo/
├── databricks.yml               bundle, wheel artifact, variables, dev and prod targets
├── pyproject.toml               the wheel: package, entry points, test settings
├── resources/
│   └── flight_ops.job.yml       eight tasks: ingest > check_quality > quality_gate > ...
├── src/
│   ├── flight_ops/
│   │   ├── transforms.py        pure DataFrame functions, tested
│   │   └── tasks.py             one entry point per task type
│   └── notebooks/
│       └── report.py            a notebook task in the same job
└── tests/
    ├── conftest.py              a local Spark session
    └── test_transforms.py       two unit tests
```

The job's flow:

```text
ingest > check_quality > quality_gate ── true ──> build_silver ─┬─> gold_daily ───┬─> report
                                      │                         └─> gold_aircraft ┘
                                      └─ false ─> quarantine (keeps the bad rows, ends the run red)
```

Every table starts with `demo_`, in the schema of the target.

## Run it

In the Codespace terminal, from the repository folder. Replace the values that start with `your` or
`you@` in `databricks.yml` first.

```bash
cd solutions/instructor_demo
pytest                                    # the two unit tests, about 10 seconds
databricks bundle validate
databricks bundle deploy -t dev           # builds the wheel first
databricks bundle run -t dev flight_ops_job
databricks bundle run -t dev flight_ops_job --params max_bad_share=0   # forces the false branch
databricks bundle destroy -t dev
```

The bundle has not been deployed against a workspace yet: check it once before the first delivery.
