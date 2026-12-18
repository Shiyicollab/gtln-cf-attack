# Reading the composite experiment data

[Trial records](results/raw_trials.csv) · [Per-set summaries](results/summary.csv) · [Comparison](comparison/comparison.csv)

Each trial corresponds to a single generated key. Use `set_id` and `trial` together
to locate a row. A row with the same identifiers in the prime sample uses a different key.

## Parameters and sampling

| Columns | Meaning |
| --- | --- |
| `set_id`, `trial` | Parameter set 1 through 24 and trial 0 through 99 |
| `n`, `t`, `b`, `beta`, `G` | Key length in coordinates, plaintext weight, interval parameters and modulus bit length |
| `Cp`, `Cg` | Bounds on endpoint and modulus cofactors |
| `coordinate_draws` | Total integer draws, including the accepted coordinates |
| `rejected_prime`, `rejected_shared_factor` | Prime draws and composite draws rejected for a shared factor. Their sum plus `n` equals `coordinate_draws` |
| `modulus_draws`, `shift_draws` | Attempts including the accepted modulus and shift |
| `generated_key_valid` | The generated key passed the external checks |
| `has_even` | Number of even coordinates, either zero or one |
| `even_lo`, `even_hi` | Whether the coordinate at the minimum or maximum public entry is even |
| `even_endpoint_in_half_range` | An even endpoint has a half-value within the permitted interval |
| `public_sha256` | SHA-256 of the public integer vector serialized with Python's default `json.dumps` |

## Timing

Columns ending in `_s` use seconds. Columns ending in `_ms` in the comparison tables use
milliseconds. Pooled statistics are calculated from individual trials. The 95th percentile
uses linear interpolation at position `0.95 * (count - 1)` in the sorted zero-based sample.

| Column | Timed work |
| --- | --- |
| `attack_s` | Complete recovery, including final public checks |
| `cf_s` | Input checks, ratio recovery and endpoint gcds |
| `endpoint_s` | Endpoint enumeration, reconstruction and coprimality tests |
| `modulus_s` | Modulus search, shift recovery and public checks |
| `keygen_s` | Separate key generation time |

The three stages can sum to slightly less than the total due to loop and timer overhead.

## Search and outcomes

| Columns | Meaning |
| --- | --- |
| `endpoint_scans` | Number of endpoint cofactor values examined across both endpoints |
| `endpoint_candidates_lo`, `endpoint_candidates_hi` | Numbers of candidate values retained at each endpoint |
| `endpoint_pairs` | Product of the two endpoint candidate counts |
| `endpoint_gcd_rejections` | Pairs rejected by the initial coprimality test |
| `reconstruction_rejections` | Pairs rejected during reconstruction of the other coordinates |
| `coprimality_rejections` | Reconstructed vectors failing the final pairwise check |
| `integer_vectors` | Complete vectors entering modulus search. This plus the three rejection counts equals `endpoint_pairs` |
| `modulus_scans`, `public_validations` | Total cofactor values examined and candidates reaching public-equation verification |
| `status`, `candidate_count` | Recovery status and number of complete candidates returned |
| `truth_in_candidates` | The returned set contains the original key |
| `unique_exact` | The returned set contains only the original key |
| `ratio_count`, `ratios_exact` | Number of recovered interior ratios and whether all `n - 2` ratios were correct |
| `f_lo`, `f_hi`, `c` | True endpoint and modulus cofactors measured after timing |
| `true_Fg` | Natural modulus-cofactor bound on the original vector before applying `Cg` |
| `caps_cover_truth` | All three true cofactors lie within the specified bounds |

JSON summaries include frequency tables keyed by observed values. An unavailable
measurement is blank in the trial CSV. In the summaries, `extra_pair_trials` counts
keys with multiple endpoint pairs. The fields `no_candidate`, `wrong_unique` and
`ambiguous` count empty outputs, incorrect singletons and multiple outputs.
`unmatched_covered` counts missed original keys when all ratios were exact and the
bounds covered the true cofactors.
