#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/matrix_report.py "${1:?Usage: ./report.sh local/RUN-DIRECTORY}"
