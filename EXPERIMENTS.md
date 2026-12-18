# GTLN experiments with prime and composite coordinates

This repository contains two experiments with the same continued-fraction recovery algorithm.
Both use the 24 recommended parameter sets, 100 generated keys per set and `Cp = Cg = 2`.
The [original README](README.md) describes the prime experiment as it was first released.
The [composite experiment](composite/README.md) is a separate addition.

| Private coordinates | Reproduction guide | Trial data | Per-set results | Original key as sole output |
| --- | --- | --- | --- | ---: |
| Prime | [Root guide](README.md#quick-start) | [CSV](results/raw_trials.csv) | [CSV](results/summary.csv) | 2,400 / 2,400 |
| Pairwise coprime composite | [Composite guide](composite/README.md) | [CSV](composite/results/raw_trials.csv) | [CSV](composite/results/summary.csv) | 2,400 / 2,400 |

[Compare all 24 parameter sets](composite/comparison/comparison.csv) · [Pooled statistics](composite/comparison/overall.csv) · [Data checks](composite/comparison/validation.json)

## Reproduce either experiment

Use Python 3.12 and the standard library. Start in the repository root after downloading
or cloning the full repository. Use fresh output directories for each run.

**Prime coordinates**

```bash
python benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261012 --out results_rerun
```

**Composite coordinates**

```bash
python composite/benchmark.py --sets all --trials 100 --Cp 2 --Cg 2 --seed 20261212 --out composite/results_rerun
```

**Check both archived datasets without running recovery**

```bash
python composite/compare_results.py --out composite/comparison_check
```

The comparison uses the original data in [results/](results/) and the additional data
in [composite/results/](composite/results/). The two runs used identical recovery
code and different samples. Their elapsed times describe separate runs on the same
machine. The data do not isolate an effect of compositeness on runtime.

The [root checksum list](SHA256SUMS.txt) covers the original release.
The [supplementary checksum list](composite/SHA256SUMS.txt) covers the files in `composite/`.
Run each checksum check from the directory containing its list.
