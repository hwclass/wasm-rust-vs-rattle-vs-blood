#!/usr/bin/env bash
# Optional Linux rebuild. Uses the user's Rust and LLVM, downloads the other pinned tools.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -sm) == "Linux x86_64" ]] && grep -qw avx2 /proc/cpuinfo || {
  echo 'The Rattle compiler requires x86-64 Linux with AVX2.' >&2; exit 1; }
for exe in curl sha256sum tar node python3 rustc; do command -v "$exe" >/dev/null; done
export LLVM=${LLVM:-/usr/lib/llvm-22/bin}
for exe in clang llvm-link opt llc wasm-ld; do test -x "$LLVM/$exe" || {
  echo "Missing $LLVM/$exe. Set LLVM to the LLVM 22 bin directory." >&2; exit 1; }; done
test -f "$("$LLVM/clang" -print-resource-dir)/lib/wasi/libclang_rt.builtins-wasm64.a" || {
  echo 'Install libclang-rt-22-dev-wasm64.' >&2; exit 1; }
rustc -V | grep -F 'rustc 1.93.0 ' || { echo 'Use Rust 1.93.0.' >&2; exit 1; }
test -d "$(rustc --target wasm32-unknown-unknown --print target-libdir)" || {
  echo 'Add wasm32-unknown-unknown with rustup.' >&2; exit 1; }
d=$PWD/.toolchain
mkdir -p "$d"
unpack() {
  local file=$d/$1.tgz
  if [[ ! -f $file ]]; then
    curl --retry 3 -fLsS "$2" -o "$file.part"
    mv "$file.part" "$file"
  fi
  echo "$3  $file" | sha256sum -c
  mkdir -p "$d/$1"
  tar xzf "$file" --strip-components="$4" -C "$d/$1"
}
unpack blood https://github.com/anomalyco/blood/releases/download/v0.0.25/blood-0.0.25-linux-x86_64.tar.gz \
  0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84 0
unpack binaryen https://github.com/WebAssembly/binaryen/releases/download/version_134.a/binaryen-version_134.a-x86_64-linux.tar.gz \
  1d36402f83ccef82f7d53ed5cc4a1f55b73b4e9e141e469397cdcdc33d46f6dd 1
unpack rattle https://github.com/midagedev/rattle-wasm-llvm/releases/download/rattle-3237c1496/rattle-3237c1496-x86_64-linux.tar.gz \
  e7e6dad7d8a4ef12e2917f84b36c2e97c9a08ac0431539a080a760a063cd9054 1
unpack backend https://codeload.github.com/midagedev/rattle-wasm-llvm/tar.gz/2e351b9849349235b269b586638f33b054f15d55 \
  c08ec6544079a9077b9ee89ba86c6a03e63cc76853f83a7adc16be0303e1d674 1
unpack upstream https://codeload.github.com/anthropics/rattle/tar.gz/3237c1496bb7566637d2bacf51c67d8c984d4e56 \
  4e5d430bc3da0ac290af65d97899923e08cb2941e95258d198666c8b752446f0 1
export PATH="$d/rattle/bin:$d/binaryen/bin:$LLVM:$d/blood:$PATH"
export BACKEND=$d/backend LIB=$d/lib UPSTREAM=$d/upstream
"$BACKEND/library.sh" "$LIB"
bash tools/build.sh
node tools/test.mjs --rebuilt
