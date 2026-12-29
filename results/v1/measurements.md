# Detailed measurements

AMD EPYC 9V74 80-Core Processor · linux x64 · Node v24.24.0 · V8 13.6.233.17-node.66

All timings are milliseconds. Warm cells show median / p95 of batch averages. Throughput uses the median frame path.

## 8 iterations maximum

| Module | Per pixel | Per row | Per frame | MP/s |
|---|---:|---:|---:|---:|
| rust-checked | 1.408 / 2.002 | 1.230 / 1.629 | 1.236 / 1.493 | 33.14 |
| rattle-checked | 1.383 / 1.554 | 1.178 / 1.425 | 1.169 / 1.630 | 35.03 |
| blood-checked | 1.443 / 1.807 | 1.189 / 1.389 | 1.220 / 1.958 | 33.56 |
| rust-wrapping | 0.820 / 1.202 | 0.525 / 0.615 | 0.530 / 0.789 | 77.33 |
| rattle-wrapping | 0.825 / 0.962 | 0.519 / 0.796 | 0.508 / 0.809 | 80.71 |
| blood-wrapping | 0.811 / 0.941 | 0.521 / 0.631 | 0.522 / 0.652 | 78.48 |

## 96 iterations maximum

| Module | Per pixel | Per row | Per frame | MP/s |
|---|---:|---:|---:|---:|
| rust-checked | 6.483 / 8.163 | 6.323 / 6.914 | 6.321 / 8.629 | 6.48 |
| rattle-checked | 6.331 / 8.986 | 5.976 / 7.791 | 5.929 / 8.065 | 6.91 |
| blood-checked | 6.262 / 7.028 | 5.961 / 6.713 | 5.974 / 7.413 | 6.86 |
| rust-wrapping | 3.732 / 4.885 | 3.402 / 4.909 | 3.417 / 3.846 | 11.99 |
| rattle-wrapping | 3.757 / 4.750 | 3.405 / 6.011 | 3.428 / 4.164 | 11.95 |
| blood-wrapping | 3.853 / 4.523 | 3.427 / 4.087 | 3.473 / 3.910 | 11.79 |

## First use at 96 iterations

Medians across 11 fresh Node processes per module. The total is measured separately for each observation. Component medians need not add up. V8 can defer compilation until first use.

| Module | Compile | Instantiate + init | First frame | Total |
|---|---:|---:|---:|---:|
| rust-checked | 0.353 | 0.140 | 6.899 | 7.405 |
| rattle-checked | 0.402 | 0.118 | 7.066 | 7.526 |
| blood-checked | 0.366 | 0.166 | 6.724 | 7.269 |
| rust-wrapping | 0.338 | 0.100 | 6.745 | 7.401 |
| rattle-wrapping | 0.282 | 0.093 | 6.827 | 7.212 |
| blood-wrapping | 0.377 | 0.223 | 7.064 | 7.760 |

## Distribution

| Module | Raw B | gzip B | Brotli B | Initial KiB | Imports |
|---|---:|---:|---:|---:|---|
| rust-checked | 1485 | 844 | 754 | 1088 | none |
| rattle-checked | 2363 | 1381 | 1245 | 1088 | rattle.panic |
| blood-checked | 3115 | 1526 | 1380 | 1088 | none |
| rust-wrapping | 583 | 370 | 336 | 1024 | none |
| rattle-wrapping | 540 | 312 | 290 | 1024 | none |
| blood-wrapping | 2642 | 1372 | 1236 | 1088 | none |

Rattle uses the unofficial midagedev backend without proofs. Blood is pre-alpha. Full data in [run.json](run.json) and [summary.csv](summary.csv).
