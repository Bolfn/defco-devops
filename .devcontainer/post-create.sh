#!/usr/bin/env bash
# Runs once, when the Codespace is created. Installs the course tools at pinned versions,
# so every learner gets the same versions in every delivery.
# To change a version, edit it here and follow "Changing a tool version" in codespace-setup.md.
set -euo pipefail

DATABRICKS_CLI_VERSION="1.30.0"   # latest release on 2026-12-03
UV_VERSION="0.13.12"              # bundle init default-python needs uv
PYSPARK_VERSION="4.0.5"           # Spark 4.0, as in serverless environment version 4
PYTEST_VERSION="9.2.0"

echo "Installing the Databricks CLI ${DATABRICKS_CLI_VERSION}"
if ! command -v databricks >/dev/null 2>&1; then
  curl -fsSL "https://raw.githubusercontent.com/databricks/setup-cli/v${DATABRICKS_CLI_VERSION}/install.sh" | sudo sh
fi

echo "Installing uv ${UV_VERSION}, pyspark ${PYSPARK_VERSION} and pytest ${PYTEST_VERSION}"
python -m pip install --no-cache-dir --quiet \
  "uv==${UV_VERSION}" \
  "pyspark==${PYSPARK_VERSION}" \
  "pytest==${PYTEST_VERSION}"

echo
echo "Installed versions:"
databricks --version
uv --version
python --version
java -version 2>&1 | head -n 1
pytest --version
gh --version | head -n 1
echo
echo "The Codespace is ready."
