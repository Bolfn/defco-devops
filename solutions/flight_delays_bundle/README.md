# Flight delays bundle: the complete version

This is the bundle you build in notebooks 02 to 04, in its finished state. Open it only if you need
it. It also has what no notebook builds: the job's steps as Python functions in `src/flight_delays/`,
unit tests for them in `tests/`, and a workflow that runs the tests on every pull request.

## What is where

| File or folder | What it holds |
|---|---|
| `databricks.yml` | The bundle's name, the variables `catalog` and `schema`, and the targets `dev` and `prod` |
| `resources/flight_delays_job.job.yml` | The job: one notebook task, a paused daily schedule, three job parameters |
| `src/Flight Delays for bundle.py` | The job's notebook. It reads the job parameters and calls the functions in `src/flight_delays/` |
| `src/flight_delays/` | The steps: read the source table, clean bronze into silver, sum silver up into gold |
| `tests/` | Unit tests for the cleaning and the gold summary |
| `pyproject.toml` | What the tests need: pyspark and pytest |
| `.github/workflows/` | `ci.yml` runs the tests; `deploy.yml` deploys to `prod`. Copies for reference: see below |

## Use it in place of your own bundle

Run these in the Codespace terminal, from the repository folder:

```bash
rm -rf flight_delays
cp -r solutions/flight_delays_bundle flight_delays
```

Then, in `flight_delays/databricks.yml`, replace these values with your own:

| Value in the file | Replace with |
|---|---|
| `https://your-workspace.cloud.databricks.com` | Your workspace URL, the same one you gave `databricks configure` |
| `your_catalog` | Your catalog, as the setup cell of a course notebook prints it |
| `your-service-principal-client-id` | The client ID the instructor shared in notebook 04 |
| `you@example.com` | Your user name in the workspace |

## Run the tests

In the Codespace terminal, from this folder:

```bash
pytest
```

The Codespace has pyspark, pytest and Java, so the tests start a small Spark session on the
Codespace itself. They do not need the workspace.

## The two workflows

GitHub runs workflows only from `.github/workflows/` at the root of the repository, so the two files
here never run. Notebook 04 puts `deploy.yml` at the root. To run the tests on every pull request,
copy `ci.yml` there too.
