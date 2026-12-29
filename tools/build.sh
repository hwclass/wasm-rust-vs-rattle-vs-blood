#!/usr/bin/env bash
# Keep generated sources and intermediate binaries separate from the published set.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$PWD/build
mkdir -p "$out/modules"
run_step() {
  local label=$1
  shift
  if [[ -n ${BUILD_LOG:-} ]]; then
    python3 "$out/../tools/time_build.py" "$label" "$@"
  else
    "$@"
  fi
}
for mode in checked wrapping; do
  src=src/kernel.rs
  if [[ $mode == wrapping ]]; then src=src/wrapping.rs; fi
  run_step "rust-$mode.compile" rustc --edition=2024 --crate-type=cdylib --target wasm32-unknown-unknown \
    -C opt-level=3 -C overflow-checks=yes -C lto=fat -C codegen-units=1 \
    -C panic=abort -C strip=symbols "$src" -o "$out/rust-$mode.wasm"
  {
    echo '#[global_allocator] static HEAP: std::alloc::Heap = std::alloc::Heap;'
    cat "$src"
  } > "$out/$mode.rs"
  run_step "rattle-$mode.compile" "${BACKEND:?set BACKEND to rattle-wasm-llvm}/compile.sh" "$out/rattle-$mode.wasm" \
    --library "crossings=build/$mode.rs"
  work=$out/blood-$mode
  mkdir -p "$work"
  cp src/blood/package.blood "$work/"
  if [[ $mode == wrapping ]]; then
    sed '/^@export/i@overflow(wrap)' src/blood/main.blood > "$work/main.blood"
  else
    cp src/blood/main.blood "$work/"
  fi
  (cd "$work" && run_step "blood-$mode.compile" blood build crossings.frame --release --opt=3 --target wasm32-unknown-unknown \
    --emit cdylib -o "$out/blood-$mode.wasm")
  for lang in rust rattle blood; do
    name=$lang-$mode.wasm
    run_step "$lang-$mode.optimize" wasm-opt --all-features -O3 --strip-debug --strip-producers --strip-target-features \
      "$out/$name" -o "$out/modules/$name"
  done
done
ls -l "$out/modules"
