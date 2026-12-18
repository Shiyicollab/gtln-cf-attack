# Prime and composite results by parameter set

[Overview](../README.md) · [Full table (CSV)](comparison.csv) · [Pooled results (CSV)](overall.csv) · [Column definitions](../RESULT_COLUMNS.md)

Each row compares two separate samples of 100 keys with the same parameters.
A recovery counts as unique when the algorithm returns the original key as its
only candidate. Times are means over the 100 trials, in milliseconds.
The last column counts composite trials with a second endpoint pair.

| Set | (n, t, b, beta) | Prime unique | Prime ms | Composite unique | Composite ms | Extra pairs |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | (85, 22, 60, 1) | 100/100 | 5.560 | 100/100 | 5.624 | 0 |
| 2 | (90, 23, 60, 1) | 100/100 | 6.038 | 100/100 | 6.204 | 0 |
| 3 | (90, 26, 50, 15) | 100/100 | 7.134 | 100/100 | 7.218 | 6 |
| 4 | (95, 22, 70, 1) | 100/100 | 7.907 | 100/100 | 7.963 | 0 |
| 5 | (95, 25, 55, 1) | 100/100 | 5.877 | 100/100 | 5.874 | 0 |
| 6 | (100, 20, 50, 1) | 100/100 | 4.672 | 100/100 | 4.785 | 0 |
| 7 | (100, 25, 55, 1) | 100/100 | 6.203 | 100/100 | 6.255 | 0 |
| 8 | (110, 25, 60, 1) | 100/100 | 7.911 | 100/100 | 8.007 | 0 |
| 9 | (110, 30, 40, 20) | 100/100 | 8.494 | 100/100 | 8.692 | 0 |
| 10 | (125, 20, 60, 1) | 100/100 | 7.721 | 100/100 | 7.796 | 0 |
| 11 | (125, 25, 40, 1) | 100/100 | 4.921 | 100/100 | 4.956 | 0 |
| 12 | (150, 20, 40, 5) | 100/100 | 5.677 | 100/100 | 6.128 | 0 |
| 13 | (150, 30, 30, 20) | 100/100 | 8.795 | 100/100 | 8.847 | 1 |
| 14 | (150, 30, 50, 1) | 100/100 | 9.194 | 100/100 | 9.311 | 0 |
| 15 | (175, 30, 45, 1) | 100/100 | 9.404 | 100/100 | 9.289 | 0 |
| 16 | (175, 40, 30, 20) | 100/100 | 14.073 | 100/100 | 14.017 | 5 |
| 17 | (200, 40, 70, 1) | 100/100 | 29.094 | 100/100 | 33.378 | 0 |
| 18 | (200, 50, 45, 10) | 100/100 | 22.011 | 100/100 | 22.625 | 0 |
| 19 | (225, 45, 45, 5) | 100/100 | 20.021 | 100/100 | 27.649 | 2 |
| 20 | (225, 55, 40, 10) | 100/100 | 22.841 | 100/100 | 36.985 | 0 |
| 21 | (250, 60, 50, 1) | 100/100 | 28.594 | 100/100 | 45.111 | 0 |
| 22 | (250, 55, 30, 20) | 100/100 | 25.389 | 100/100 | 41.260 | 1 |
| 23 | (300, 60, 50, 1) | 100/100 | 34.459 | 100/100 | 36.403 | 0 |
| 24 | (400, 50, 50, 1) | 100/100 | 40.814 | 100/100 | 41.674 | 0 |

## Endpoint pairs

The [prime data](../prime/results/summary.csv) show one endpoint pair in every
trial. In the [composite data](../composite/results/summary.csv), 30 trials had
[an even endpoint](even_endpoints.csv). In 15 of those trials, half its value
was also in the permitted interval. Reconstruction eliminated every extra
pair, leaving one complete vector in each trial. A second endpoint pair
therefore did not result in a second returned key.

## Pooled timings

| Statistic (ms) | Prime | Composite |
| --- | ---: | ---: |
| Mean | 14.283 | 16.919 |
| Median | 8.611 | 8.666 |
| 95th percentile | 34.800 | 43.149 |
| Maximum | 42.590 | 74.543 |

Pooled statistics use all 2,400 trial timings for each sample. The means for
each of the 24 sets were below 50 ms in both runs. In the composite sample,
38 individual timings reached or exceeded 50 ms. All 38 had one endpoint
pair. The samples were timed separately, so these measurements cannot isolate
the effect of the coordinate type on elapsed time.

## Check the tables

From the repository root, run the [comparison script](compare_results.py)
with Python assertions enabled.

~~~bash
python comparison/compare_results.py
~~~

It reads both archived runs, checks the source hashes, validates the parameter
sets and recomputes counts and timings from 4,800 rows. The output directory
is `comparison_check/`. The three CSV files and [validation.json](validation.json)
in this folder are the archived outputs. The Markdown table above displays
a subset of the columns in [comparison.csv](comparison.csv).

Use `--prime` and `--composite` to point to complete reruns. The earlier names
`--reference` and `--run` are aliases for the prime and composite inputs.
For a composite rerun with the archived settings, the script also compares
its non-timing fields with the original composite rows. In the archived check,
`matches_archived_non_timing_data` is `null` because the script read the
archive itself. See the [reproduction commands](../README.md#reproduce-both-experiments).
