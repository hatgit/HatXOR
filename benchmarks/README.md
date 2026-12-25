# Reproduction notes

The original manuscript reports 30 browser runs per engine on an Apple M3 Ultra and three Python runs. No raw logs accompanied those historical timings. The v2 paper preserves that table with attribution. It is not a v5 browser benchmark.

The new CSV records three consecutive checks per original positive fixture on Python 3.14.5, Darwin arm64. The timer spans verify() after JSON parsing and before formatting results. Generator derivation within that call counts. Input digests, serialized lengths and compact sizes appear alongside each run. No optional expected-key check was requested in this timing experiment.

| System | File bytes | Payload bytes | Mean verification |
|---|---:|---:|---:|
| Bulletproofs | 3,528 | 1,149 | 0.842 s |
| Sigma | 323,048 | 123,744 | 5.699 s |

Repeat from the package root with Python 3 using the standard library.

~~~sh
python3 -B benchmarks/measure.py --runs 3 > benchmarks/local.csv
~~~

These observations cover one fixed record per system on one machine. They support no population estimate of performance. A future browser comparison should record environment, engine and version, cold and warm setup, separate proving and checking intervals, raw samples, failure count and whether the tab was foregrounded. Compare the same workload and report generator preparation separately.

## Repeated timings for Paper I v3.4

The corrected CSVs replace the original Linux run. The original Node Exact setup reused the Bulletproofs prefix, and Python rebuilt the Bulletproofs points in each verification. Keep those historical measurements separate from this run.

Each engine now times one complete cold setup per profile as run 0. Bulletproofs derives 2,049 points. Exact derives 4,097 points independently. Node uses a separate VM for Exact. Python caches immutable public bases for each profile. Circuit digest preparation happens outside both intervals. The historical v2 harness clears the Bulletproofs cache before each timed verification.

The new runs used an Apple M3 Ultra, Darwin arm64, Python 3.14.5 and Node 25.7.0. The engines and local tests overlapped. These are wall-clock observations under shared load. Each cell is the median of 20 operations. Python verifies the three retained public fixtures and proves fresh exact splits. Node proves and verifies each newly sampled split. Node receives a precomputed public point. Python computes it during proving. The Node harness does not measure browser rendering.

| Profile | Python prove | Python verify | Node prove | Node verify |
|---|---:|---:|---:|---:|
| Sigma | — | 5.87 s | 1.24 s | 1.69 s |
| Bulletproofs | — | 0.40 s | 2.48 s | 0.19 s |
| Exact | 9.34 s | 0.73 s | 4.25 s | 0.34 s |

Reproduce the table without overwriting the retained data. Use one run for a smoke test. Sample standard deviation is unavailable for a single observation.

The Node harness loads the Classic lab from `editions/hatxor_v7_2_1.html`. In a fresh checkout, build it first from the frozen v6.1 file:

~~~sh
for v in 7 7_1 7_1_1 7_1_2 7_2 7_2_1; do python3 -B app/v$v/build.py; done
~~~

~~~sh
out=$(mktemp -d)
node benchmarks/engine_v3_4.cjs --runs=20 > "$out/node-v3_4.csv"
python3 -B benchmarks/measure_v3_4.py --runs 20 > "$out/python-v3_4.csv"
python3 -B benchmarks/summary_v3_4.py --directory "$out"
~~~
