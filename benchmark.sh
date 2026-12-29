#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
runtime=all
seed=4137
mode=full
source_dir=modules
while [[ $# -gt 0 ]]; do
  case "$1" in
    --runtime) runtime=${2:?missing runtime}; shift 2;;
    --seed) seed=${2:?missing seed}; shift 2;;
    --quick) mode=quick; shift;;
    --rebuilt) source_dir=build/modules; shift;;
    -h|--help) echo 'Usage: ./benchmark.sh [--runtime all|wasmtime|wasmer|node] [--seed N] [--quick] [--rebuilt]'; exit;;
    *) echo "Unknown flag $1" >&2; exit 2;;
  esac
done
[[ $seed =~ ^[0-9]+$ ]] || { echo 'Expected a numeric seed.' >&2; exit 2; }
case "$runtime" in
  all) engines=(wasmtime wasmer node);;
  wasmtime|wasmer|node) engines=("$runtime");;
  *) echo 'Unknown runtime.' >&2; exit 2;;
esac
for rt in "${engines[@]}"; do
  if [[ $rt == node ]]; then ./setup.sh node
  elif [[ ! -x .engines/bin/$rt || runners/native.c -nt .engines/bin/$rt || setup.sh -nt .engines/bin/$rt ]]; then
    echo "Run ./setup.sh $rt first." >&2; exit 2
  fi
done
mkdir -p local
dir=$(mktemp -d "local/$(date -u +%Y%m%dT%H%M%SZ)-$runtime-$mode-XXXXXX")
echo "Writing to $dir"
python3 tools/matrix.py check "$dir" "$source_dir" "$mode" "$seed" "${engines[@]}"
python3 tools/matrix.py cold "$dir"
python3 tools/matrix.py warm "$dir"
./report.sh "$dir"
