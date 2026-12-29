# Rust vs Rattle vs Blood

**WebAssembly Performance Across Wasmtime, Wasmer and Node.js**

Run the same six WebAssembly binaries in a fresh process and in a long-lived instance. Then change how often the host calls Wasm.

[Run locally](#run-locally) · [Full results](results/run-1/measurements.md) · [Repeat run](results/run-2/measurements.md) · [Browser demo](wasm-crossings.html) · [Method](docs/protocol.md) · [Build from source](docs/rebuild.md)

![First run for wrapping arithmetic. Left shows launch to first result on an 80 ms scale. Right shows sustained time per image on a 5 ms scale.](results/run-1/overview.svg)

**One binary, three clocks.** On Node, the 583-byte Rust build took 68.99 ms from launch to the first answer, 7.57 ms from module bytes in a running engine and 3.69 ms per image after warmup. For a command-line job, look at launch. For a service loading plugins, look at the second interval. For a worker processing a stream, look at the third.

> Rattle uses an [unofficial LLVM backend](https://github.com/midagedev/rattle-wasm-llvm/tree/2e351b9849349235b269b586638f33b054f15d55) without proof checking. [Upstream Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle) targets x86-64 Linux. [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) is pre-alpha. This experiment covers one small integer workload on one shared Linux host.

## Run locally

Clone the [repository](https://github.com/hwclass/wasm-rust-vs-rattle-vs-blood) and enter its root directory. The six Wasm modules are included.

```bash
git clone https://github.com/hwclass/wasm-rust-vs-rattle-vs-blood
cd wasm-rust-vs-rattle-vs-blood
```

**Full suite** requires Bash, Python 3.9+, Node 22+, cc, curl and tar with xz and gzip support. Tested on Linux x86-64 with glibc. The [host guide](docs/hosts.md) covers Linux arm64, Apple Silicon, WSL2, dependencies and troubleshooting. Allow 3 GB of free space.

```bash
./setup.sh
./test.sh
./benchmark.sh --quick
./benchmark.sh --runtime all
```

1. Setup downloads pinned Wasmtime and Wasmer SDKs, verifies SHA-256 hashes and builds two native hosts from one C file. Linux x64 downloads total about 347 MB. Everything stays under `.engines/`. No global runtime install, npm packages, pip packages or guest compilers are needed.
2. Tests verify hashes, every pixel, every row and the complete image sums. Expect all three hosts to pass and six Node hash checks.
3. Quick mode checks the workflow. Use the full run for measurements. Run on an idle machine with stable power settings.
4. Each run prints a unique `local/` output path with SVG charts, Markdown tables, raw JSON Lines, CSV, JSON, versions, seed and binary hashes. A new run preserves earlier results.

**Choose one host** or replay a different order.

```bash
./benchmark.sh --runtime wasmtime
./benchmark.sh --runtime wasmer
./benchmark.sh --runtime node
./benchmark.sh --seed 9271
```

For a first run with a single native runtime, use `./setup.sh wasmtime` or `./setup.sh wasmer`. The Node-only path requires Bash, Python and Node and skips the SDKs. To regenerate tables and charts, pass the printed run directory to `./report.sh`.

**Browser** • Open [wasm-crossings.html](wasm-crossings.html) from disk. GitHub's file view shows source. The offline demo embeds all modules, checks the image, times the selected configuration and exports JSON. Start with wrapping arithmetic and cap 8, then try pixels, rows and frame. The browser runs its own JavaScript host. The native engines run from the shell.

## Two runs, three clocks

All cells below are medians in **milliseconds** shown as **run 1 / run 2**. One call per image, wrapping arithmetic, cap 96. The same bytes were used across all three hosts.

| Guest | Host | Launch to result | From bytes | Sustained |
|---|---|---:|---:|---:|
| Rust | Wasmtime | 7.23 / 7.59 | 5.20 / 5.48 | 4.15 / 3.81 |
| Rust | Wasmer | 8.84 / 9.30 | 6.95 / 7.31 | 4.01 / 3.62 |
| Rust | Node.js | 68.99 / 69.41 | 7.57 / 7.40 | 3.69 / 3.66 |
| Rattle* | Wasmtime | 7.57 / 7.54 | 5.46 / 5.48 | 3.60 / 3.46 |
| Rattle* | Wasmer | 8.83 / 10.01 | 6.67 / 7.72 | 3.72 / 3.59 |
| Rattle* | Node.js | 69.45 / 70.67 | 7.30 / 7.38 | 3.95 / 3.65 |
| Blood | Wasmtime | 8.71 / 9.49 | 7.21 / 7.37 | 3.86 / 3.52 |
| Blood | Wasmer | 11.60 / 11.56 | 9.41 / 9.27 | 3.47 / 3.51 |
| Blood | Node.js | 64.22 / 70.74 | 7.29 / 7.54 | 3.90 / 3.78 |

\* Community backend. The host programs differ. Wasmtime and Wasmer use the same [C harness](runners/native.c) linked against each engine's wasm.h API. [Node](runners/node.mjs) uses built-in WebAssembly exports from JavaScript. Launch includes runtime loading and JavaScript startup. The host overhead matters when interpreting differences.

### Cold startup

The parent starts a monotonic clock immediately before launching the worker and stops it when it receives the first answer. File reads, engine initialization, module creation, imports, constructors and one frame are included. Filesystem caches stay warm. A second measurement starts with bytes already loaded and the engine ready. Both exclude shutdown.

![Cold launch times for both arithmetic policies and all three hosts](results/run-1/cold.svg)

### Sustained execution

Each worker keeps one instance alive, discards its first result and four warmup rounds, then times batches of three images. Each case has 33 samples across three worker processes. Raw samples, median, p95 and throughput are linked below.

![Sustained times for both arithmetic policies and all three hosts](results/run-1/warm.svg)

At cap 96 all nine wrapping runtime and module pairs took less time than their checked counterparts in both runs. None of the inputs overflowed. Choose the arithmetic contract that preserves the behavior your application needs.

### How much should one call do?

The 256 × 160 Mandelbrot grid has 40,960 pixels. The guest can return one count per pixel, a sum per row or one final sum. The host adds partial results. Times below cover a whole image for wrapping Rust in run 1, cap 96.

| Host | 40,960 pixel calls | 160 row calls | 1 frame call |
|---|---:|---:|---:|
| Wasmtime | 12.806 ms | 4.127 ms | 4.147 ms |
| Wasmer | 15.372 ms | 4.050 ms | 4.012 ms |
| Node.js | 3.631 ms | 3.581 ms | 3.690 ms |

The two C hosts benefited from batching in both runs. Node's three medians were close together. The C hosts build argument and result vectors for every call. Moving the loop changes marshalling, aggregation and optimization opportunities. A single universal estimate for the JS or C boundary would be misleading.

## Distribution and memory

Sizes are complete optimized module bytes. gzip uses level 9 and Brotli uses quality 11. Initial memory is logical Wasm linear memory. Payloads exclude hosts, headers and the browser wrapper.

| Guest | Policy | Raw B | gzip B | Brotli B | Initial KiB | Host imports |
|---|---|---:|---:|---:|---:|---|
| Rust | Checked | 1,485 | 844 | 754 | 1,088 | None |
| Rattle* | Checked | 2,363 | 1,381 | 1,245 | 1,088 | rattle.panic |
| Blood | Checked | 3,115 | 1,526 | 1,380 | 1,088 | None |
| Rust | Wrapping | 583 | 370 | 336 | 1,024 | None |
| Rattle* | Wrapping | 540 | 312 | 290 | 1,024 | None |
| Blood | Wrapping | 2,642 | 1,372 | 1,236 | 1,088 | None |

On Linux, `./memory.sh` runs independent probes. For wrapping Rust the median process RSS after 31 images was 13.86 MiB on Wasmtime, 13.96 MiB on Wasmer and 40.62 MiB on Node. This includes runtime and library memory. [Memory table](results/memory.md) · [Raw probes](results/memory.json)

## Reproduction and evidence

AMD EPYC 9V74, Linux x86-64, Wasmtime 52.0.1, Wasmer 7.6.0, Node 24.24.0, V8 13.6.233.17-node.66. Two full runs used different randomized schedules. Each covered **18 runtime and binary pairs, 378 fresh launches and 108 sustained cases**. Timing noise and engine tiering can move close rankings.

| Run | Tables | Summary | Individual observations |
|---|---|---|---|
| 1 · seed 4137 | [Report](results/run-1/measurements.md) | [CSV](results/run-1/summary.csv) · [JSON](results/run-1/summary.json) | [Cold](results/run-1/cold.jsonl) · [Warm](results/run-1/warm.jsonl) |
| 2 · seed 9271 | [Report](results/run-2/measurements.md) | [CSV](results/run-2/summary.csv) · [JSON](results/run-2/summary.json) | [Cold](results/run-2/cold.jsonl) · [Warm](results/run-2/warm.jsonl) |

- [Measurement protocol and timing diagrams](docs/protocol.md) explain the clocks, independent correctness checks, workload, sampling and limits.
- [Guest build instructions](docs/rebuild.md) cover Rust 1.93.0, Rattle 3237c1496, Blood 0.0.25 and Binaryen 134. Use `./build.sh` only when recompiling guest code. [Build step measurements](results/build/steps.jsonl) are one local rebuild with existing caches, excluding toolchain setup.
- [Original Node-only study](results/v1/measurements.md) used a different protocol. Its results are preserved separately. [Third-party notices](docs/notices.md) cover the guest toolchains.
- [Shareable chart](results/run-1/overview.png)

Run `python3 tools/verify_results.py` from the repository root to audit the two published summaries against their raw samples and the comparison table above.

To share a run, include your configuration, CSV and raw samples. Describe power mode, background load and any changed flags. Compare the same arithmetic policy, input cap, host API and call pattern.
