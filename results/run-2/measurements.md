# Runtime measurements

Wasmtime 52.0.1 · Wasmer 7.6.0 · Node.js 24.24.0

AMD EPYC 9V74 80-Core Processor · Linux x86_64 · full run · Seed 9271

[Configuration](config.json) · [Raw startup](cold.jsonl) · [Raw sustained](warm.jsonl) · [CSV](summary.csv) · [JSON](summary.json)

## Cold startup

One fresh child per observation. 21 observations per pair. Milliseconds, median except where marked. Wall time ends when the parent receives the first result. Engine includes native store setup. V8 starts with Node. The from-bytes interval adds compile, instantiate and first call for each observation before taking the median. Launch, file I/O and native engine creation are outside that interval. Column medians need not add up.

![Cold startup](cold.svg)

| Host | Module | Wall | Wall p95 | Engine | Compile | Init | First call | From bytes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wasmtime | rust-checked | 11.351 | 20.336 | 0.161 | 2.571 | 0.057 | 6.674 | 9.266 |
| Wasmtime | rattle-checked | 13.671 | 20.871 | 0.174 | 4.253 | 0.085 | 6.458 | 11.180 |
| Wasmtime | blood-checked | 12.037 | 17.704 | 0.160 | 3.384 | 0.069 | 6.003 | 9.563 |
| Wasmtime | rust-wrapping | 7.592 | 10.012 | 0.159 | 1.862 | 0.030 | 3.680 | 5.483 |
| Wasmtime | rattle-wrapping | 7.539 | 13.895 | 0.158 | 1.934 | 0.031 | 3.536 | 5.485 |
| Wasmtime | blood-wrapping | 9.492 | 20.351 | 0.167 | 3.842 | 0.070 | 3.525 | 7.372 |
| Wasmer | rust-checked | 14.078 | 16.684 | 0.122 | 4.793 | 0.067 | 6.637 | 11.473 |
| Wasmer | rattle-checked | 14.978 | 27.003 | 0.114 | 5.775 | 0.077 | 6.637 | 12.863 |
| Wasmer | blood-checked | 15.659 | 39.767 | 0.124 | 6.216 | 0.088 | 7.032 | 13.404 |
| Wasmer | rust-wrapping | 9.305 | 12.414 | 0.121 | 3.592 | 0.062 | 3.664 | 7.309 |
| Wasmer | rattle-wrapping | 10.010 | 13.448 | 0.123 | 3.875 | 0.066 | 3.635 | 7.722 |
| Wasmer | blood-wrapping | 11.563 | 18.146 | 0.119 | 5.686 | 0.091 | 3.468 | 9.271 |
| Node.js | rust-checked | 70.725 | 100.448 | n/a | 0.387 | 0.141 | 7.212 | 8.080 |
| Node.js | rattle-checked | 66.345 | 91.809 | n/a | 0.502 | 0.152 | 6.845 | 7.550 |
| Node.js | blood-checked | 73.406 | 97.573 | n/a | 0.407 | 0.202 | 6.830 | 7.545 |
| Node.js | rust-wrapping | 69.408 | 116.078 | n/a | 0.331 | 0.100 | 6.958 | 7.403 |
| Node.js | rattle-wrapping | 70.674 | 94.937 | n/a | 0.321 | 0.094 | 6.976 | 7.381 |
| Node.js | blood-wrapping | 70.739 | 89.231 | n/a | 0.418 | 0.168 | 6.941 | 7.538 |

## Sustained execution

Each case includes 3 processes × 11 samples × 3 images. Warmup rounds per case per process total 4. Timings include host loops and aggregation. Every cell reports milliseconds per whole image. MP/s uses the single-call median.

![Warm timings](warm.svg)

### Iteration cap 8

| Host | Module | Frame | p95 | Row | p95 | Pixel | p95 | MP/s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wasmtime | rust-checked | 1.392 | 2.163 | 1.358 | 1.738 | 9.600 | 12.968 | 29.424 |
| Wasmtime | rattle-checked | 1.300 | 1.830 | 1.319 | 2.044 | 9.561 | 15.502 | 31.515 |
| Wasmtime | blood-checked | 1.280 | 2.413 | 1.271 | 2.261 | 9.528 | 11.484 | 31.997 |
| Wasmtime | rust-wrapping | 0.628 | 2.135 | 0.690 | 0.866 | 9.102 | 12.347 | 65.246 |
| Wasmtime | rattle-wrapping | 0.610 | 0.813 | 0.650 | 0.761 | 8.648 | 13.126 | 67.149 |
| Wasmtime | blood-wrapping | 0.659 | 1.594 | 0.651 | 1.304 | 8.724 | 13.415 | 62.168 |
| Wasmer | rust-checked | 1.391 | 2.293 | 1.450 | 2.544 | 12.274 | 21.270 | 29.447 |
| Wasmer | rattle-checked | 1.396 | 1.859 | 1.428 | 1.676 | 12.307 | 15.178 | 29.337 |
| Wasmer | blood-checked | 1.439 | 2.170 | 1.470 | 2.040 | 12.946 | 17.711 | 28.456 |
| Wasmer | rust-wrapping | 0.604 | 1.273 | 0.637 | 1.302 | 11.276 | 14.568 | 67.819 |
| Wasmer | rattle-wrapping | 0.632 | 0.863 | 0.685 | 1.467 | 10.853 | 12.979 | 64.854 |
| Wasmer | blood-wrapping | 0.621 | 1.160 | 0.662 | 0.767 | 11.142 | 18.307 | 66.002 |
| Node.js | rust-checked | 1.385 | 1.871 | 1.316 | 1.887 | 1.413 | 2.183 | 29.578 |
| Node.js | rattle-checked | 1.277 | 2.001 | 1.235 | 2.093 | 1.378 | 2.006 | 32.065 |
| Node.js | blood-checked | 1.309 | 1.855 | 1.249 | 1.766 | 1.351 | 2.577 | 31.282 |
| Node.js | rust-wrapping | 0.560 | 0.923 | 0.540 | 0.759 | 0.691 | 1.608 | 73.111 |
| Node.js | rattle-wrapping | 0.549 | 0.734 | 0.596 | 1.186 | 0.671 | 0.979 | 74.645 |
| Node.js | blood-wrapping | 0.540 | 0.737 | 0.567 | 0.825 | 0.675 | 1.340 | 75.870 |

### Iteration cap 96

| Host | Module | Frame | p95 | Row | p95 | Pixel | p95 | MP/s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wasmtime | rust-checked | 6.731 | 9.701 | 6.717 | 8.873 | 14.935 | 18.179 | 6.085 |
| Wasmtime | rattle-checked | 6.503 | 8.260 | 6.425 | 8.799 | 14.593 | 17.371 | 6.299 |
| Wasmtime | blood-checked | 6.097 | 7.598 | 6.212 | 8.321 | 14.524 | 18.586 | 6.718 |
| Wasmtime | rust-wrapping | 3.811 | 5.494 | 3.748 | 5.326 | 11.658 | 15.428 | 10.747 |
| Wasmtime | rattle-wrapping | 3.458 | 3.999 | 3.285 | 3.991 | 11.196 | 12.369 | 11.845 |
| Wasmtime | blood-wrapping | 3.524 | 5.995 | 3.555 | 5.097 | 11.766 | 18.593 | 11.625 |
| Wasmer | rust-checked | 7.056 | 11.116 | 6.881 | 9.059 | 17.932 | 30.366 | 5.805 |
| Wasmer | rattle-checked | 6.819 | 8.769 | 7.166 | 8.557 | 17.714 | 23.212 | 6.007 |
| Wasmer | blood-checked | 7.139 | 10.378 | 7.442 | 9.790 | 18.374 | 24.501 | 5.738 |
| Wasmer | rust-wrapping | 3.620 | 6.694 | 3.495 | 5.525 | 13.841 | 16.644 | 11.316 |
| Wasmer | rattle-wrapping | 3.594 | 4.883 | 3.274 | 4.052 | 13.586 | 15.587 | 11.397 |
| Wasmer | blood-wrapping | 3.510 | 5.637 | 3.618 | 4.742 | 14.292 | 20.712 | 11.668 |
| Node.js | rust-checked | 6.867 | 8.601 | 6.707 | 9.932 | 6.691 | 14.027 | 5.965 |
| Node.js | rattle-checked | 6.773 | 9.814 | 6.407 | 9.296 | 6.635 | 9.235 | 6.047 |
| Node.js | blood-checked | 6.449 | 9.976 | 6.547 | 9.772 | 6.504 | 10.063 | 6.351 |
| Node.js | rust-wrapping | 3.657 | 4.452 | 3.674 | 5.277 | 3.762 | 4.647 | 11.202 |
| Node.js | rattle-wrapping | 3.651 | 5.652 | 3.717 | 5.678 | 3.757 | 4.926 | 11.218 |
| Node.js | blood-wrapping | 3.784 | 5.136 | 3.635 | 4.613 | 3.872 | 4.747 | 10.825 |

Rattle uses an unofficial LLVM backend without proof checking. Blood is pre-alpha. The native C and Node JavaScript call paths differ.
