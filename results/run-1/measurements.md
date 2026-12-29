# Runtime measurements

Wasmtime 52.0.1 · Wasmer 7.6.0 · Node.js 24.24.0

AMD EPYC 9V74 80-Core Processor · Linux x86_64 · full run · Seed 4137

[Configuration](config.json) · [Raw startup](cold.jsonl) · [Raw sustained](warm.jsonl) · [CSV](summary.csv) · [JSON](summary.json)

## Cold startup

One fresh child per observation. 21 observations per pair. Milliseconds, median except where marked. Wall time ends when the parent receives the first result. Engine includes native store setup. V8 starts with Node. The from-bytes interval adds compile, instantiate and first call for each observation before taking the median. Launch, file I/O and native engine creation are outside that interval. Column medians need not add up.

![Cold startup](cold.svg)

| Host | Module | Wall | Wall p95 | Engine | Compile | Init | First call | From bytes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wasmtime | rust-checked | 11.106 | 13.500 | 0.161 | 2.435 | 0.057 | 6.560 | 9.258 |
| Wasmtime | rattle-checked | 13.009 | 31.038 | 0.159 | 3.908 | 0.078 | 6.264 | 11.193 |
| Wasmtime | blood-checked | 11.014 | 19.309 | 0.156 | 3.142 | 0.062 | 5.901 | 9.297 |
| Wasmtime | rust-wrapping | 7.233 | 15.615 | 0.153 | 1.604 | 0.028 | 3.629 | 5.198 |
| Wasmtime | rattle-wrapping | 7.567 | 9.827 | 0.154 | 1.585 | 0.029 | 3.680 | 5.464 |
| Wasmtime | blood-wrapping | 8.711 | 14.766 | 0.160 | 3.862 | 0.068 | 3.569 | 7.206 |
| Wasmer | rust-checked | 13.046 | 19.922 | 0.115 | 4.442 | 0.069 | 6.444 | 11.004 |
| Wasmer | rattle-checked | 14.267 | 17.904 | 0.113 | 5.129 | 0.077 | 6.679 | 12.249 |
| Wasmer | blood-checked | 14.550 | 19.916 | 0.113 | 5.646 | 0.084 | 6.838 | 12.461 |
| Wasmer | rust-wrapping | 8.840 | 13.594 | 0.122 | 3.155 | 0.056 | 3.672 | 6.948 |
| Wasmer | rattle-wrapping | 8.827 | 15.416 | 0.121 | 3.031 | 0.054 | 3.531 | 6.666 |
| Wasmer | blood-wrapping | 11.604 | 18.518 | 0.118 | 5.693 | 0.087 | 3.507 | 9.409 |
| Node.js | rust-checked | 68.189 | 105.399 | n/a | 0.392 | 0.119 | 7.065 | 7.649 |
| Node.js | rattle-checked | 67.988 | 100.423 | n/a | 0.450 | 0.152 | 6.900 | 7.785 |
| Node.js | blood-checked | 66.315 | 88.690 | n/a | 0.416 | 0.195 | 6.697 | 7.354 |
| Node.js | rust-wrapping | 68.995 | 85.368 | n/a | 0.337 | 0.104 | 7.161 | 7.568 |
| Node.js | rattle-wrapping | 69.446 | 100.247 | n/a | 0.289 | 0.093 | 6.920 | 7.299 |
| Node.js | blood-wrapping | 64.222 | 89.261 | n/a | 0.384 | 0.168 | 6.731 | 7.291 |

## Sustained execution

Each case includes 3 processes × 11 samples × 3 images. Warmup rounds per case per process total 4. Timings include host loops and aggregation. Every cell reports milliseconds per whole image. MP/s uses the single-call median.

![Warm timings](warm.svg)

### Iteration cap 8

| Host | Module | Frame | p95 | Row | p95 | Pixel | p95 | MP/s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wasmtime | rust-checked | 1.323 | 1.992 | 1.347 | 1.961 | 12.027 | 14.952 | 30.954 |
| Wasmtime | rattle-checked | 1.314 | 2.124 | 1.315 | 2.004 | 10.143 | 14.529 | 31.172 |
| Wasmtime | blood-checked | 1.181 | 1.341 | 1.215 | 1.560 | 8.878 | 10.920 | 34.672 |
| Wasmtime | rust-wrapping | 0.608 | 1.319 | 0.686 | 1.412 | 9.670 | 12.457 | 67.317 |
| Wasmtime | rattle-wrapping | 0.618 | 1.377 | 0.680 | 1.493 | 10.200 | 14.473 | 66.305 |
| Wasmtime | blood-wrapping | 0.647 | 1.017 | 0.667 | 1.034 | 9.432 | 20.150 | 63.336 |
| Wasmer | rust-checked | 1.414 | 2.263 | 1.395 | 2.045 | 12.416 | 15.767 | 28.959 |
| Wasmer | rattle-checked | 1.368 | 2.151 | 1.406 | 2.452 | 12.319 | 16.006 | 29.933 |
| Wasmer | blood-checked | 1.460 | 2.321 | 1.536 | 1.987 | 13.830 | 16.351 | 28.064 |
| Wasmer | rust-wrapping | 0.615 | 0.944 | 0.658 | 1.226 | 11.831 | 16.505 | 66.623 |
| Wasmer | rattle-wrapping | 0.624 | 1.376 | 0.658 | 0.955 | 10.894 | 16.587 | 65.589 |
| Wasmer | blood-wrapping | 0.610 | 0.714 | 0.640 | 0.843 | 10.711 | 12.371 | 67.117 |
| Node.js | rust-checked | 1.326 | 2.784 | 1.417 | 3.221 | 1.323 | 2.390 | 30.901 |
| Node.js | rattle-checked | 1.272 | 2.037 | 1.364 | 2.451 | 1.418 | 2.392 | 32.211 |
| Node.js | blood-checked | 1.205 | 1.852 | 1.190 | 1.854 | 1.303 | 1.926 | 34.001 |
| Node.js | rust-wrapping | 0.528 | 0.905 | 0.529 | 0.924 | 0.662 | 1.624 | 77.529 |
| Node.js | rattle-wrapping | 0.538 | 0.951 | 0.569 | 1.247 | 0.662 | 1.223 | 76.175 |
| Node.js | blood-wrapping | 0.539 | 1.251 | 0.559 | 1.659 | 0.661 | 1.418 | 76.006 |

### Iteration cap 96

| Host | Module | Frame | p95 | Row | p95 | Pixel | p95 | MP/s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wasmtime | rust-checked | 6.436 | 9.258 | 6.457 | 9.562 | 16.552 | 21.567 | 6.364 |
| Wasmtime | rattle-checked | 6.984 | 10.256 | 6.724 | 9.051 | 16.406 | 19.908 | 5.864 |
| Wasmtime | blood-checked | 5.733 | 7.522 | 5.858 | 7.277 | 13.360 | 17.543 | 7.144 |
| Wasmtime | rust-wrapping | 4.147 | 5.388 | 4.127 | 5.527 | 12.806 | 16.249 | 9.877 |
| Wasmtime | rattle-wrapping | 3.602 | 6.049 | 3.399 | 4.990 | 12.851 | 18.077 | 11.371 |
| Wasmtime | blood-wrapping | 3.856 | 4.892 | 3.582 | 4.665 | 12.487 | 15.154 | 10.623 |
| Wasmer | rust-checked | 6.967 | 9.340 | 7.001 | 9.330 | 18.190 | 21.767 | 5.879 |
| Wasmer | rattle-checked | 7.107 | 9.298 | 7.252 | 8.981 | 18.259 | 25.510 | 5.763 |
| Wasmer | blood-checked | 7.841 | 12.278 | 7.309 | 8.654 | 19.926 | 25.328 | 5.224 |
| Wasmer | rust-wrapping | 4.012 | 5.271 | 4.050 | 5.774 | 15.372 | 18.380 | 10.210 |
| Wasmer | rattle-wrapping | 3.721 | 5.047 | 3.421 | 5.591 | 14.949 | 20.282 | 11.009 |
| Wasmer | blood-wrapping | 3.474 | 4.639 | 3.310 | 4.540 | 13.459 | 16.561 | 11.789 |
| Node.js | rust-checked | 7.290 | 11.243 | 7.222 | 12.198 | 6.729 | 9.723 | 5.619 |
| Node.js | rattle-checked | 6.849 | 8.670 | 7.106 | 9.785 | 6.831 | 8.866 | 5.981 |
| Node.js | blood-checked | 6.446 | 8.009 | 6.665 | 8.600 | 6.349 | 7.212 | 6.355 |
| Node.js | rust-wrapping | 3.690 | 6.217 | 3.581 | 5.250 | 3.631 | 4.803 | 11.099 |
| Node.js | rattle-wrapping | 3.954 | 5.737 | 3.745 | 4.998 | 4.139 | 5.661 | 10.359 |
| Node.js | blood-wrapping | 3.900 | 9.414 | 3.573 | 5.972 | 4.053 | 4.996 | 10.503 |

Rattle uses an unofficial LLVM backend without proof checking. Blood is pre-alpha. The native C and Node JavaScript call paths differ.
