# What each clock measures

The Bash entry point runs three phases in order. Python's standard library checks the files, shuffles the order, controls each worker through pipes and measures time to the first line of output. The timed computation runs inside [one C program](../runners/native.c) built against either engine or the [Node host](../runners/node.mjs). The browser demo has its own short protocol.

## Fresh process

```mermaid
flowchart TD
  A["Start parent clock"] --> B["Launch worker and read Wasm"]
  B --> C["Prepare engine and store"]
  C --> D["Construct module from bytes"]
  D --> E["Bind imports and instantiate"]
  E --> F["Run frame at cap 96"]
  F --> G["Read first response and stop clock"]
```

| Report field | Included work |
|---|---|
| Wall | Parent clock immediately before spawning a worker through receipt of its first response. Includes loader, startup, file read, runtime setup, first computation and pipe delivery. Excludes process teardown. |
| Engine | C API engine and store construction. Node initializes V8 as it starts, so its engine field is unavailable. |
| Compile | Time inside the module constructor. Compilation and optimization can continue after this call. |
| Init | Import resolution, instantiation, export lookup in C and any exported constructor. |
| First call | First invocation of the frame export, including any deferred work. |
| From bytes | Per-observation sum of compile, init and first call. The bytes, engine and store are already available. |

One fresh process runs one frame. The OS file cache remains enabled. These are local process launches with warm filesystem caches. No HTTP fetch, container boot, WASI startup, CLI argument parser for a Wasm runtime, or precompiled module snapshot is part of the experiment. The Node host also loads its JavaScript helpers. Treat the launch metric as the cost of these exact host programs.

There are 21 independently launched processes per runtime and binary per full run. Each of 21 rounds shuffles all 18 pairs. Wall and component medians come from the same observations. Subtracting component medians from the wall median cannot isolate a particular cost.

## Reused instance

```mermaid
flowchart TD
  A["Start one worker per pair"] --> B["Instantiate once and verify first sum"]
  B --> C["Four warmup rounds"]
  C --> D["Shuffle six cases"]
  D --> E["Time three images per case"]
  E --> F["Check sum outside timer"]
  F --> G{"11 measured rounds?"}
  G -->|No| D
  G -->|Yes| H["Close worker"]
```

Three blocks independently shuffle the 18 runtime and module pairs. Each pair gets a new process and a single instance per block. Its first answer and warmup samples are discarded. Each round shuffles the six combinations of cap and call pattern. The parent waits for a response before issuing another request. Pipe I/O sits outside the warm timer.

The C hosts use CLOCK_MONOTONIC. Node uses performance.now(). Each warm sample is a batch duration divided by three. The reported median and p95 are nearest ranks across 33 batch averages per case. The samples within a process share engine state. A p95 of these averages does not describe individual request tail latency. Quick mode uses two launches, one block, one warmup, three measured rounds and one frame per sample. Use it for smoke tests only.

## Workload and correctness

The grid has 256 columns and 160 rows. The Mandelbrot recurrence uses signed fixed-point arithmetic with 12 fractional bits and division truncated toward zero. Cap 8 yields 202,595 iterations across the image. Cap 96 yields 1,099,422. Pixel returns one count, row returns a sum and frame returns the complete sum. The host adds partial results. No pixel buffer is transferred or drawn during timing.

Every run checks the published SHA-256 hashes and verifies all pixels, row sums and frame sums against host reference code at both caps before timing. Each initial frame and timed batch also has to return its expected sum. The optional Node test covers five additional caps. Checked arithmetic fails on overflow. Wrapping arithmetic retains the low 32 bits. All tested inputs stay in range.

| Calls per image | Host work | Guest work |
|---:|---|---|
| 1 | Read the final sum | Loop through the grid and sum the image |
| 160 | Iterate over rows and add 160 counts | Loop over one row and sum its pixels |
| 40,960 | Iterate over the grid and sum the counts | Calculate one pixel |

Wasmtime and Wasmer use the common wasm.h C API and each release's default engine configuration. Node uses JavaScript functions backed by Wasm exports. The C code builds argument and result vectors and calls wasm_func_call. Repeated crossings include call marshalling, loop placement and engine optimization differences. This is a benchmark of the host integrations. It cannot isolate the intrinsic cost of a Wasm instruction.

## What travels over the wire

Sizes cover one optimized module, with gzip level 9 or Brotli quality 11 where indicated. They exclude host code, runtime downloads, HTTP headers and the offline demo wrapper. The checked Rattle build imports rattle.panic. The other five have no host imports. Rust and Rattle share the same Rust-dialect kernel with an allocator declaration added for Rattle. Blood exposes additional allocation and trap functions. All binaries receive the same final Binaryen pass. See the [build recipe](rebuild.md) for the differences in earlier stages.

## Interpreting the runs

Run 1 uses seed 4137 and run 2 uses 9271. One shared Linux host ran the two passes sequentially with no CPU pinning or frequency control. Hardware scheduling, engine tiering and the host API can all influence results. Compare matching caps, paths and overflow policies. This tiny integer workload cannot establish language rankings for a large application, SIMD, memory-intensive or I/O-bound code.
