# Process memory on Linux

Median of five fresh processes. Each probe reads /proc/PID/status after 31 frames at cap 96. RSS includes the host, shared libraries, JIT code and guest memory. HWM is the peak recorded up to this point. These counters can be approximate. The measurement runs separately from the timed suite.

| Runtime | Module | RSS MiB | Peak MiB |
|---|---|---:|---:|
| node | blood-checked | 41.02 | 41.02 |
| node | blood-wrapping | 40.72 | 40.72 |
| node | rattle-checked | 41.05 | 41.05 |
| node | rattle-wrapping | 40.64 | 40.64 |
| node | rust-checked | 40.93 | 40.93 |
| node | rust-wrapping | 40.62 | 40.62 |
| wasmer | blood-checked | 14.71 | 14.71 |
| wasmer | blood-wrapping | 14.74 | 14.74 |
| wasmer | rattle-checked | 15.04 | 15.04 |
| wasmer | rattle-wrapping | 13.96 | 13.96 |
| wasmer | rust-checked | 14.41 | 14.41 |
| wasmer | rust-wrapping | 13.96 | 13.96 |
| wasmtime | blood-checked | 15.09 | 15.09 |
| wasmtime | blood-wrapping | 14.95 | 14.95 |
| wasmtime | rattle-checked | 15.02 | 15.02 |
| wasmtime | rattle-wrapping | 13.82 | 13.82 |
| wasmtime | rust-checked | 14.52 | 14.52 |
| wasmtime | rust-wrapping | 13.86 | 13.86 |
