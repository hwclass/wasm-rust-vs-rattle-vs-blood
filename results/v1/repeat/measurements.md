# Detailed measurements

AMD EPYC 9V74 80-Core Processor · linux x64 · Node v24.24.0 · V8 13.6.233.17-node.66

All timings are milliseconds. Warm cells show median / p95 of batch averages. Throughput uses the median frame path.

## 8 iterations maximum

| Module | Per pixel | Per row | Per frame | MP/s |
|---|---:|---:|---:|---:|
| rust-checked | 1.514 / 1.658 | 1.301 / 1.776 | 1.338 / 2.107 | 30.62 |
| rattle-checked | 1.468 / 2.303 | 1.215 / 1.430 | 1.227 / 1.459 | 33.38 |
| blood-checked | 1.527 / 1.855 | 1.275 / 1.407 | 1.268 / 1.997 | 32.29 |
| rust-wrapping | 0.887 / 1.735 | 0.554 / 0.941 | 0.559 / 0.813 | 73.30 |
| rattle-wrapping | 0.852 / 1.127 | 0.537 / 0.758 | 0.535 / 0.662 | 76.54 |
| blood-wrapping | 0.867 / 1.593 | 0.565 / 0.872 | 0.546 / 0.699 | 75.02 |

## 96 iterations maximum

| Module | Per pixel | Per row | Per frame | MP/s |
|---|---:|---:|---:|---:|
| rust-checked | 7.144 / 12.610 | 6.660 / 7.834 | 6.781 / 8.141 | 6.04 |
| rattle-checked | 6.537 / 7.355 | 6.301 / 7.626 | 6.279 / 7.218 | 6.52 |
| blood-checked | 6.723 / 10.686 | 6.515 / 7.700 | 6.363 / 9.478 | 6.44 |
| rust-wrapping | 4.048 / 4.744 | 3.625 / 4.846 | 3.699 / 5.927 | 11.07 |
| rattle-wrapping | 3.914 / 5.272 | 3.624 / 4.429 | 3.794 / 4.375 | 10.80 |
| blood-wrapping | 3.972 / 5.641 | 3.720 / 5.577 | 3.580 / 4.727 | 11.44 |

## First use at 96 iterations

Medians across 11 fresh Node processes per module. The total is measured separately for each observation. Component medians need not add up. V8 can defer compilation until first use.

| Module | Compile | Instantiate + init | First frame | Total |
|---|---:|---:|---:|---:|
| rust-checked | 0.424 | 0.117 | 7.030 | 7.494 |
| rattle-checked | 0.372 | 0.136 | 6.555 | 7.057 |
| blood-checked | 0.417 | 0.174 | 6.614 | 7.300 |
| rust-wrapping | 0.316 | 0.103 | 7.029 | 7.565 |
| rattle-wrapping | 0.333 | 0.092 | 7.075 | 7.422 |
| blood-wrapping | 0.397 | 0.198 | 6.918 | 7.540 |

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
