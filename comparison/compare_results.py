"""Validate trial records and create a side-by-side comparison using standard Python."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent.parent
PRIME = ROOT / 'prime'
COMPOSITE = ROOT / 'composite'
PARAM = ('set_id', 'n', 't', 'b', 'beta', 'G')
INTS = ('trials', 'truth_in_candidates', 'unique_exact', 'no_candidate', 'wrong_unique',
        'ambiguous', 'total_ratios', 'ratios_exact', 'caps_cover_truth')
TIMES = ('mean_s', 'median_s', 'p95_s', 'max_s', 'keygen_mean_s')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def check_metrics(rows, summary):
    assert rows
    times = sorted(float(r['attack_s']) for r in rows)
    assert times[0] > 0 and math.isfinite(times[-1])
    pos = (len(times)-1)*.95
    p95 = times[int(pos)]+(pos-int(pos))*(times[math.ceil(pos)]-times[int(pos)])
    nout = [int(r['candidate_count']) for r in rows]
    truth = [int(r['truth_in_candidates']) for r in rows]
    totals = dict(trials=len(rows), truth_in_candidates=sum(truth),
                  unique_exact=sum(n == 1 and y for n, y in zip(nout, truth)),
                  no_candidate=nout.count(0), ambiguous=sum(n > 1 for n in nout),
                  wrong_unique=sum(n == 1 and not y for n, y in zip(nout, truth)),
                  total_ratios=sum(int(r['ratio_count']) for r in rows),
                  ratios_exact=sum(r['ratios_exact']=='1' for r in rows),
                  caps_cover_truth=sum(r['caps_cover_truth']=='1' for r in rows))
    for name in INTS:
        assert totals[name] == int(summary[name]), name
    metrics = dict(mean_s=mean(times), median_s=median(times), p95_s=p95, max_s=max(times),
                   keygen_mean_s=mean(float(r['keygen_s']) for r in rows))
    for name in TIMES:
        assert math.isclose(metrics[name], float(summary[name]), rel_tol=1e-12), name


def read_run(folder, composite):
    meta = read_json(folder/'metadata.json')
    assert meta['completed_utc'] and meta['Cp'] == meta['Cg'] == 2
    assert meta['sets'] == list(range(1, 25)) and meta['trials_per_set'] == 100
    rows = read_csv(folder/'raw_trials.csv')
    by_set = read_csv(folder/'summary.csv')
    agg = read_json(folder/'aggregate.json')
    assert len(rows) == 2400 and len(by_set) == 24
    assert len({r['public_sha256'] for r in rows}) == len(rows)
    pairs = 0
    for i, g in enumerate(by_set, 1):
        group = [r for r in rows if int(r['set_id']) == i]
        assert int(g['set_id']) == i and sorted(int(r['trial']) for r in group) == list(range(100))
        check_metrics(group, g)
        for r in group:
            assert all(r[k] == g[k] for k in PARAM)
            n, t, b, beta, G = (int(r[k]) for k in PARAM[1:])
            assert G == 2*max(b+(t-1).bit_length()+(t-1)*(b+beta), t*(b+beta))+3
            assert r['Cp'] == r['Cg'] == '2'
            assert int(r['unique_exact']) == (r['truth_in_candidates']=='1' and r['candidate_count']=='1')
            assert int(r['ratio_count']) <= n-2
            if r['ratios_exact']=='1':
                assert int(r['ratio_count']) == n-2
                assert int(r['caps_cover_truth']) == all(1<=int(r[k])<=2 for k in ['f_lo','f_hi','c'])
            assert int(r['endpoint_pairs']) == sum(int(r[k]) for k in
                ['endpoint_gcd_rejections','reconstruction_rejections','coprimality_rejections','integer_vectors'])
            if composite:
                assert r['generated_key_valid']=='1'
                assert int(r['coordinate_draws']) == n + int(r['rejected_prime']) + int(r['rejected_shared_factor'])
                assert int(r['even_lo'])+int(r['even_hi']) <= int(r['has_even']) <= 1
                if r['f_lo']==r['f_hi']=='1':
                    assert int(r['endpoint_pairs']) == 1 + int(r['even_endpoint_in_half_range'])
                pairs += n*(n-1)//2
    check_metrics(rows, agg)
    if composite:
        for name in ['coordinate_draws','rejected_prime','rejected_shared_factor','modulus_draws',
                     'shift_draws','even_lo','even_hi','has_even','even_endpoint_in_half_range']:
            assert sum(int(r[name]) for r in rows) == agg[name]
    source = COMPOSITE if composite else PRIME
    for name, digest in meta['source_hashes'].items():
        assert hashlib.sha256((source / name).read_bytes()).hexdigest() == digest, name
    return meta, rows, by_set, agg, pairs


def compare(folder, reference, output):
    if not __debug__:
        raise RuntimeError('Run without -O to keep validation checks enabled')
    pm, pr, ps, pa, _ = read_run(reference, False)
    cm, cr, cs, ca, nchecks = read_run(folder, True)
    assert pm['source_hashes']['cf_attack.py'] == cm['source_hashes']['cf_attack.py']
    assert set(r['public_sha256'] for r in pr).isdisjoint(r['public_sha256'] for r in cr)
    archived = COMPOSITE / 'results'
    matched_archive = None
    if folder.resolve() != archived.resolve() and (archived/'metadata.json').is_file():
        am = read_json(archived/'metadata.json')
        keys = ('seed','stream_id','trials_per_set','sets','Cp','Cg')
        if all(am[k] == cm[k] for k in keys):
            # The timer is environment-dependent. Compare all other columns.
            def records(trials):
                return {(r['set_id'],r['trial']):{k:v for k,v in r.items() if not k.endswith('_s')}
                        for r in trials}
            matched_archive = records(cr) == records(read_csv(archived/'raw_trials.csv'))
            if not matched_archive:
                raise ValueError('Rerun differs from the archived non-timing data')
    table = []
    for p, c in zip(ps, cs):
        assert all(p[k] == c[k] for k in PARAM)
        row = {k:c[k] for k in PARAM}
        for label, source in [('prime', p), ('composite', c)]:
            for k in INTS[:6]:
                row[label+'_'+k] = source[k]
            for k in TIMES:
                row[label+'_'+k[:-2]+'_ms'] = format(1000*float(source[k]), '.6f')
        row['composite_extra_pair_trials'] = c['extra_pair_trials']
        row['composite_reconstruction_rejections'] = c['reconstruction_rejections']
        table.append(row)
    output.mkdir(exist_ok=True, parents=True)
    write_csv(output/'comparison.csv', table)
    write_csv(output/'overall.csv', [dict(sample=label, **{k:a[k] for k in INTS},
        **{k[:-2]+'_ms':format(1000*a[k],'.6f') for k in TIMES}) for label,a in
        [('prime',pa),('composite',ca)]])
    even = [r for r in cr if r['even_lo']=='1' or r['even_hi']=='1']
    if even:
        write_csv(output/'even_endpoints.csv',even)
    audit = dict(trials_checked=len(pr)+len(cr), composite_pair_checks=nchecks,
                 distinct_public_hashes=len(pr)+len(cr),
                 same_recovery_module_sha256=cm['source_hashes']['cf_attack.py'],
                 sample_dates=[pm['experiment_date'],cm['experiment_date']],
                 seeds=[pm['seed'],cm['seed']], even_endpoint_trials=len(even),
                 composite_extra_pair_trials=sum(int(r['endpoint_pairs'])>1 for r in cr),
                 at_least_50_ms=sum(float(r['attack_s'])>=.05 for r in cr),
                 at_least_50_ms_and_extra_pair=sum(float(r['attack_s'])>=.05 and
                                                   int(r['endpoint_pairs'])>1 for r in cr),
                 matches_archived_non_timing_data=matched_archive,
                 all_24_groups_checked=True, subgroup_and_overall_timings_checked=True)
    (output/'validation.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--composite', '--run', dest='run', type=Path, default=COMPOSITE / 'results',
                        help='Composite results directory (default: composite/results)')
    parser.add_argument('--prime', '--reference', dest='reference', type=Path, default=PRIME / 'results',
                        help='Prime results directory (default: prime/results)')
    parser.add_argument('--out', type=Path, default=ROOT / 'comparison_check',
                        help='Output directory (default: comparison_check)')
    args=parser.parse_args()
    compare(args.run,args.reference,args.out)
