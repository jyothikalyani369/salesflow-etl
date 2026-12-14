#!/usr/bin/env bash
# Runs the ETL pipeline and stops with a clear message if it fails.
set -euo pipefail
cd "$(dirname "$0")"

echo "Starting SalesFlow ETL at $(date)"
if python -m src.pipeline; then
    echo "SUCCESS: pipeline finished at $(date)"
else
    echo "FAILED: check pipeline.log for details" >&2
    exit 1
fi
