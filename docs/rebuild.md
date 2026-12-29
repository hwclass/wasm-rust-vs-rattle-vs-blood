# Rebuild all six modules

The [benchmark](../README.md) ships with the Wasm files. These optional instructions recreate the binaries on **Linux x86-64 with AVX2**. The Rattle tools require that host. Windows or Apple Silicon users can run the bundled modules directly in Node or a browser.

## Prerequisites

Use Bash, GNU coreutils, curl, tar, Python 3, Node 22+, rustup and LLVM 22. The original build used Debian 13, Clang/LLVM/LLD 22.1.8 and the wasm64 compiler runtime. For Debian or Ubuntu, [apt.llvm.org](https://apt.llvm.org/) provides the versioned packages. With the appropriate LLVM 22 repository configured, install them and select Rust.

```sh
sudo apt-get install clang-22 llvm-22 lld-22 libclang-rt-22-dev-wasm64
rustup toolchain install 1.93.0 --profile minimal --target wasm32-unknown-unknown
export RUSTUP_TOOLCHAIN=1.93.0
export LLVM=/usr/lib/llvm-22/bin
```

## Build, verify and run

From the repository root, inspect [rebuild.sh](../tools/rebuild.sh) before running it. It downloads around 435 MiB of checksummed archives including an unofficial prebuilt Rattle compiler. Use an isolated development environment for experimental toolchains. The script extracts under `.toolchain/` and writes generated files under `build/`. The published modules are left intact.

```sh
./setup.sh
./build.sh
node tools/test.mjs --rebuilt
./benchmark.sh --rebuilt
```

The build command records compiler and final optimization wall times in a new file under `local/`. It excludes SDK downloads, standard library preparation, file staging and test execution. Cache state is uncontrolled. The benchmark records differences from the bundled hashes in its configuration. Each hash comparison uses [the published manifest](../modules/SHA256SUMS). A rebuilt file with a different hash is labeled and must still pass all correctness tests. To require byte identity on Linux, run this additional check from the root.

```sh
(cd build && sha256sum -c ../modules/SHA256SUMS)
```

Use `node tools/demo.mjs` to regenerate the offline HTML from the **published** modules. The demo generator checks the manifest and embeds the bytes, size data and the shared reference code. To experiment on a changed build use the rebuilt CLI path above.

## Build matrix

| Input | Version | Route |
|---|---|---|
| [Rust](https://doc.rust-lang.org/rustc/platform-support/wasm32-unknown-unknown.html) | 1.93.0 | wasm32-unknown-unknown cdylib, O3, fat LTO, single codegen unit, panic abort, symbol strip, overflow checks on |
| [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) | 3237c1496 | Rust dialect and standard library MIR, no proof checking |
| [Community backend](https://github.com/midagedev/rattle-wasm-llvm/tree/2e351b9849349235b269b586638f33b054f15d55) | 2e351b9 | MIR to LLVM IR, LLVM O3, wasm64, Binaryen memory64 lowering to 32-bit, backend optimization |
| [Blood](https://github.com/anomalyco/blood/releases/tag/v0.0.25) | 0.0.25 | wasm32-unknown-unknown cdylib, release, opt 3 |
| [Binaryen](https://github.com/WebAssembly/binaryen/releases/tag/version_134.a) | 134.a | Final wasm-opt O3, debug, producer and target-feature metadata stripped for all six |

[build.sh](../tools/build.sh) is the exact recipe. No Rust compiler substitutes for the Rattle frontend. The Rattle path uses an additional optimizer pass as part of the backend. For wrapping arithmetic the shared Rust source uses explicit wrapping methods, even with compiler checks enabled. Blood gets `@overflow(wrap)` on every exported function. Division always has a positive constant denominator.

## Troubleshooting

- **Missing compiler runtime.** Check `"$LLVM/clang" -print-resource-dir`. Its `lib/wasi/` directory should contain `libclang_rt.builtins-wasm64.a`.
- **Checksum failure.** Identify the archive, compare its origin with the URL and digest in the script and clear the affected cached file if the transfer was incomplete. Stop if the mismatch persists.
- **Bundled module hash mismatch.** Check for a changed binary or partial clone. A fresh checkout should pass `node tools/test.mjs`.
- **Different timings on the same binary.** Compare repeated measurements under matching OS, CPU, engine, workload and power settings. Compare the JSON samples before drawing conclusions.
