# Applied DevOps for Data Engineering

This repository is your workplace for the course. You build a Declarative Automation Bundle here,
deploy it to Databricks and set up its automated deployment with GitHub Actions. The course
notebooks open in Databricks; the commands in them run in a Codespace on your copy of this
repository.

## Start

1. Click **Use this template** > **Create a new repository**. Choose your own account as the
   owner and give the repository a name. This copy is where you commit, push and run GitHub
   Actions.
2. In your copy, click **Code** > **Codespaces** > **Create codespace on main**.
3. Wait until the terminal prints `The Codespace is ready.` The first start takes a few minutes.

Notebook 02 tells you what to do next.

## What the Codespace contains

| Tool | Used for |
|---|---|
| Databricks CLI | `bundle init`, `validate`, `deploy`, `run` |
| uv | The `default-python` bundle template |
| Python 3.12 | The bundle's source code |
| pyspark, pytest and Java | Running the tests of the bundles in `solutions/` |
| git and GitHub CLI (`gh`) | Commit, push, branches and pull requests |

## What the repository contains

| Folder | Content |
|---|---|
| `.devcontainer/` | The definition of the Codespace. Do not change it |
| `capstone/` | The two notebooks of the capstone in notebook 05 |
| `solutions/flight_delays_bundle/` | The complete bundle. Open it only if you need it |
| `solutions/capstone/` | The capstone solution. Open it only if you need it |
| `solutions/instructor_demo/` | The bundle of the optional instructor demo in notebook 05 |
| `flight_delays/` | Your own bundle. It does not exist yet: you create it in notebook 02 |

## Keep secrets out of the repository

`databricks configure` saves your personal access token in `~/.databrickscfg`. That file is in your
home folder, outside the repository, so git does not see it. Do not copy the token into any file
in the repository.

## After the course

Delete your Codespace at [github.com/codespaces](https://github.com/codespaces). A stopped
Codespace still uses your free storage until you delete it.

## For the instructor

`codespace-setup.md` helps you prepare the course: it describes step by step how to create the
course repository from this template, how to check a Codespace, and what to do before, during and
after a delivery. It is in the course content repository `datapao/default-content`, in the module
folder: `Applied DevOps for Data Engineering/codespace-setup.md`.
Link: [codespace-setup.md](https://github.com/datapao/default-content/blob/main/Applied%20DevOps%20for%20Data%20Engineering/codespace-setup.md)

