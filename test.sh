#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-all}" in
  all) engines=(wasmtime wasmer node);;
  wasmtime|wasmer|node) engines=("$1");;
  *) exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 tools/matrix.py check "$tmp" modules quick 0 "${engines[@]}"
if [[ ${1:-all} == all || ${1:-all} == node ]]; then node tools/test.mjs; fi
