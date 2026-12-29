#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p local
python3 tools/profile_memory.py "$(mktemp -d local/memory-XXXXXX)"
