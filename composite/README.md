# GTLN experiment with pairwise coprime composite coordinates

[Both experiments](../EXPERIMENTS.md) · [Prime results](../results/summary.csv) · [Composite results](results/summary.csv) · [Side-by-side results](comparison/comparison.csv)

All private coordinates in this sample are composite. Each pair of coordinates in a key
is coprime. The original private key was the sole output for **2,400 of 2,400 keys**,
with 100 trials for each of the 24 recommended GTLN parameter sets.

The recovery module [cf_attack.py](cf_attack.py) is identical to the
[original module](../cf_attack.py). Both runs used Algorithm 1 with `Cp = Cg = 2`.
The recovery function receives only the public vector, `b`, `beta`, `Cp` and `Cg`.
It receives no indication of which sampling procedure produced the key.

## Reproduce the experiment

Download or clone the **whole repository**. The comparison uses the prime records
in the parent directory. Run the following commands from `composite/`. The archived run
used 64-bit CPython 3.12.14 on Windows 11 with an Intel Core i7-14700. The programs
use the Python standard library. Run Python with assertions enabled.

A short check generates three keys from parameter set 3.

```bash
python benchmark.py --sets 3 --trials 3 --seed 20261212 --out quick_run
```

For all 2,400 trials and a comparison with the original prime experiment, run

```bash
python benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261212 --out results_rerun
python compare_results.py --run results_rerun --out comparison_rerun
```

Use a new or empty directory for the benchmark. With the archived seed and settings,
the comparison checks all non-timing columns against [the original composite records](results/raw_trials.csv).
A match sets `matches_archived_non_timing_data` to `true`. Timings vary across runs.

To check the published data directly, run

```bash
python compare_results.py --out comparison_check
```

This reads [the prime records](../results/) and [the composite records](results/).
It checks the parameter tuples, trial counts, outcome totals and timing summaries before
writing the comparison. The field `matches_archived_non_timing_data` is `null` in
this mode because there is no independent rerun to compare. The comparison script
expects both full 24-by-100 datasets.

## Sampling and verification

1. For each coordinate, draw an integer uniformly from `[2^b, 2^(b+beta))`. Reject
   primes and integers sharing a factor with any accepted coordinate. Continue until
   there are `n` accepted integers, then randomly permute the vector.
2. Hold that vector fixed. Draw a uniform `G`-bit modulus until it is coprime to the
   product of the coordinates. Draw a shift uniformly among the permitted values and
   generate the public vector.
3. Time the full recovery procedure in one process. The timer covers input checks,
   continued fractions, the bounded search and all public checks. It excludes key
   generation, external verification and file operations.
4. After timing, check the coordinate range and compositeness, verify every pair by
   a separate gcd check, validate the key-generation conditions and compare the
   recovered ratios and all returned tuples with the original key.

Each accepted draw is uniform over the eligible integers at that step. The resulting
distribution over entire admissible vectors need not be uniform. All 2,400 generated
keys were retained. The sample contained 397,500 composite coordinates. The evaluator
performed 39,897,500 pairwise gcd checks.

The master seed, parameter-set number and zero-based trial index determine each
pseudorandom stream. See [key_generation.py](key_generation.py) for the stream label,
SHA-256 seed derivation and exact sampling procedure. The generator and evaluator
use the twelve-base primality test within its supported range. Every tested coordinate
is below 2^71. The timed recovery procedure does not test primality.

## Observations

| Metric | Prime sample | Composite sample |
| --- | ---: | ---: |
| Original key in output | 2,400 | 2,400 |
| Original key as sole output | 2,400 | 2,400 |
| Trials with a second endpoint pair | 0 | 15 |
| Mean recovery time (ms) | 14.283 | 16.919 |
| Median recovery time (ms) | 8.611 | 8.666 |
| 95th percentile (ms) | 34.800 | 43.149 |
| Maximum recovery time (ms) | 42.590 | 74.543 |

All 392,700 interior ratios were exact in the composite sample. In every trial the
three measured cofactors were one. Of the [30 trials with an even endpoint](comparison/even_endpoints.csv),
15 also admitted half its value within the allowed interval. Each produced a second
endpoint pair that was rejected during reconstruction. Every trial reached the
modulus search with a single complete vector.

Mean recovery times for the composite parameter sets ranged from 4.785 to 45.111 ms.
There were 38 individual timings at or above 50 ms. Each of these 38 trials had one
endpoint pair. The two samples were timed separately, so a difference in elapsed
time cannot be attributed to the coordinate type alone. The observations concern
these sampling procedures and do not establish a universal success probability.

## Data and scripts

| File | Contents |
| --- | --- |
| [benchmark.py](benchmark.py) | Trial driver, external checks and summaries |
| [compare_results.py](compare_results.py) | Validation of both datasets and side-by-side summaries |
| [RESULT_COLUMNS.md](RESULT_COLUMNS.md) | Definitions of columns, counters and timing units |
| [results/raw_trials.csv](results/raw_trials.csv) | All 2,400 composite trials |
| [results/summary.csv](results/summary.csv) and [summary.json](results/summary.json) | Per-set measurements and distributions |
| [results/aggregate.json](results/aggregate.json) | Totals and pooled timing statistics |
| [results/metadata.json](results/metadata.json) | Environment, seed, settings and SHA-256 hashes of the timed run's source files |
| [comparison/comparison.csv](comparison/comparison.csv) and [overall.csv](comparison/overall.csv) | Per-set and pooled comparisons in milliseconds |
| [comparison/validation.json](comparison/validation.json) | Checks on the two archived runs |
| [SHA256SUMS.txt](SHA256SUMS.txt) | Checksums of supplementary files, relative to this directory |
