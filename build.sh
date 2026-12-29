#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p local
export BUILD_LOG
BUILD_LOG=$(mktemp "$PWD/local/build-times-XXXXXX")
bash tools/rebuild.sh
echo "Per-step build times in $BUILD_LOG"
