# Distinct prime coordinates

[Both experiments](../README.md) · [24-set comparison](../comparison/README.md) · [Column definitions](../RESULT_COLUMNS.md)

This experiment used 2,400 keys, with 100 keys for each of the 24 recommended
parameter sets. The original key was the only returned candidate in all 2,400
trials. Every trial had exactly one endpoint pair.

[Full report](results/RESULTS.txt) · [Trials](results/raw_trials.csv) · [Summary](results/summary.csv) · [Totals](results/aggregate.json) · [Run metadata](results/metadata.json)

## Sampling

The [generator](key_generation.py) draws an integer uniformly in the coordinate
interval and takes the strictly next prime. It retries out-of-range values and
duplicates. This procedure can give different primes different probabilities.
The modulus must be coprime to all the coordinates. The generator requires
`b + beta <= 78`. All 24 sets satisfy this condition.

The [benchmark](benchmark.py) uses master seed `20261012`. Its
[recovery module](cf_attack.py) has the same SHA-256 digest as the
[composite module](../composite/cf_attack.py).

## Run from the repository root

For a short check, use two trials for each of three parameter sets.

```bash
python prime/benchmark.py --sets 1,17,24 --trials 2 --Cp 2 --Cg 2 --seed 20261012 --out quick_run/prime
```

To reproduce the complete run, use a fresh output directory.

```bash
python prime/benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261012 --out rerun/prime
```

The original commands that start with `python benchmark.py` still work from
inside `prime/`. The archived [public samples](results/) include the first
trial of each parameter set. Each JSON file contains `b`, `beta` and `public`.
Large public integers are decimal strings. The [sample reader](attack_public.py)
also represents large output integers as decimal strings.

From the repository root, the original sample command is

```bash
python prime/attack_public.py prime/results/public_set_01.json --Cp 2 --Cg 2 --out recovered.json
```
