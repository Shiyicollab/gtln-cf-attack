# GTLN key recovery via continued fractions

How does the same recovery algorithm perform when the private coordinates are
distinct primes or pairwise coprime composite integers? Both experiments cover the
24 parameter sets recommended in the original GTLN paper, with 100 keys per set
and fixed bounds `Cp = Cg = 2`. In all **4,800 trials**, the algorithm returned
the original private key as its only candidate.

[Compare all 24 parameter sets](comparison/README.md) · [Pooled results](comparison/overall.csv) · [Column definitions](RESULT_COLUMNS.md)

| Private coordinates | Unique recoveries | Mean (ms) | Median (ms) | 95th percentile (ms) | Records |
| --- | ---: | ---: | ---: | ---: | --- |
| [Distinct primes](prime/) | 2,400 / 2,400 | 14.283 | 8.611 | 34.800 | [Summary](prime/results/summary.csv) · [Trials](prime/results/raw_trials.csv) |
| [Pairwise coprime composites](composite/) | 2,400 / 2,400 | 16.919 | 8.666 | 43.149 | [Summary](composite/results/summary.csv) · [Trials](composite/results/raw_trials.csv) |

The two runs used different samples and were timed separately on the same computer.
The observed timing difference cannot be attributed to coordinate type alone.
The results describe these samples. They do not establish a universal success
probability or a bound on the cofactors of arbitrary keys.

## Repository layout

- [prime/](prime/) and [composite/](composite/) each contain the original `benchmark.py`,
  `key_generation.py`, `cf_attack.py` and `results/` for that run. The two copies of
  `cf_attack.py` are byte-for-byte identical. Keeping each copy beside its driver
  preserves the source hashes recorded at the time of measurement.
- [comparison/](comparison/) brings the runs together by parameter set. It contains
  [the full table](comparison/comparison.csv), [validation results](comparison/validation.json)
  and [the comparison script](comparison/compare_results.py).
- [SHA256SUMS.txt](SHA256SUMS.txt) covers both experiments, the comparison and
  documentation. All paths are relative to the repository root.

## Check the published results

Download the full repository and open a terminal in its root directory.
Use Python 3.10 or newer with the standard library and assertions enabled.
On Windows, `py -3` can replace `python`.

```bash
python comparison/compare_results.py
```

This checks the archived source hashes, the trial records and the per-set and
pooled statistics. It writes four files to `comparison_check/` and leaves the
archived data in place. No keys are generated during this check.

## Reproduce both experiments

The original runs used 64-bit CPython 3.12.14 on Windows 11 with an Intel Core
i7-14700. Use fresh output directories. Both commands run all 24 sets.

```bash
python prime/benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261012 --out rerun/prime
python composite/benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261212 --out rerun/composite
python comparison/compare_results.py --prime rerun/prime --composite rerun/composite --out rerun/comparison
```

For a short check of either experiment, see the [prime guide](prime/README.md)
or the [composite guide](composite/README.md). The comparison requires two
complete 24-by-100 runs. Fixed seeds support reproducibility of the samples.
Timings vary with the machine and its load.

## What the measurements cover

Both experiments use the same implementation of [Algorithm 1](PROCEDURE.txt).
The timed procedure
receives the public vector, `b`, `beta`, `Cp` and `Cg`. It checks coprimality and
uses no primality test. It receives neither the original key nor the sampling
method. The timer includes input checks, continued fractions, candidate search
and verification of the public equations. It excludes key generation, comparison
with the original key and file operations.

The evaluator records whether the original key appears among the candidates
and whether it is the sole candidate. It also checks the recovered ratios and
measures the three cofactors. All three were one in every recorded trial.
In [15 composite trials](comparison/README.md#endpoint-pairs), reconstruction
eliminated a second endpoint pair before the modulus search.
