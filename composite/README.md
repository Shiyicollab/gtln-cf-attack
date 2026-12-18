# Pairwise coprime composite coordinates

[Both experiments](../README.md) · [24-set comparison](../comparison/README.md) · [Column definitions](../RESULT_COLUMNS.md)

This experiment used 2,400 keys, with 100 keys for each of the 24 recommended
parameter sets. Every private coordinate was composite, and each pair of
coordinates in a given key was coprime. The original key was the only returned
candidate in all 2,400 trials.

[Trials](results/raw_trials.csv) · [Summary](results/summary.csv) · [Totals](results/aggregate.json) · [Run metadata](results/metadata.json)

## Sampling

The [generator](key_generation.py) uses sequential rejection sampling.

1. Draw an integer uniformly from `[2^b, 2^(b+beta))`. Reject primes and draws that
   share a factor with any previously accepted coordinate. Repeat until the vector
   contains `n` entries, then shuffle the entries.
2. Keep that vector fixed and draw a uniform `G`-bit modulus until it is coprime
   to the product of the coordinates. Sample a shift from the permitted values.
3. After timing, the [benchmark](benchmark.py) checks the coordinate interval,
   compositeness, pairwise coprimality, key-generation conditions, recovered ratios
   and returned candidates against the original key.

Each accepted draw is uniform over the eligible integers at that step. Whole
admissible vectors need not have equal probabilities. All 2,400 keys were
retained. They contained 397,500 composite coordinates. The evaluator performed
39,897,500 pairwise gcd checks.

The master seed `20261212`, parameter-set number and zero-based trial index
determine each pseudorandom stream. The [recovery module](cf_attack.py) has
the same SHA-256 digest as the [prime module](../prime/cf_attack.py).

## Run from the repository root

For a short check, use three trials from parameter set 3.

```bash
python composite/benchmark.py --sets 3 --trials 3 --Cp 2 --Cg 2 --seed 20261212 --out quick_run/composite
```

To reproduce the complete run, use a fresh output directory.

```bash
python composite/benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261212 --out rerun/composite
```

To compare a complete composite rerun against the published prime data, run

```bash
python comparison/compare_results.py --composite rerun/composite --out comparison_rerun
```

With the published settings and seed, the comparison additionally checks all
non-timing columns against the archived composite records. See the
[comparison guide](../comparison/README.md) for how to read the output.
