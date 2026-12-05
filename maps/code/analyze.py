#!/usr/bin/env python3
"""Recompute the published tables, offline, using Python's standard library."""
import csv
import gzip
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path
from analysis_math import aligned, summarise, write_csv, r3, corr, ranks

MAPS = Path(__file__).resolve().parent.parent
DESIGN = json.loads((MAPS / 'inputs/design.json').read_text())
ROSTER = json.loads((MAPS / 'inputs/models.json').read_text())
MODELS = {r['key']: tuple(r['summary_metadata']) for r in ROSTER if r['main_summary']}
ALL_MODELS = {r['key']: tuple(r['summary_metadata']) for r in ROSTER}
CONSTRUCTS = [r['key'] for r in json.loads((MAPS / 'inputs/questions.json').read_text())['constructs']]

def ratings(path):
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            yield {
                'run_id': r['run_id'], 'call_id': r['call_id'], 'model': r['model'],
                'kind': r['kind'], 'theme': r['theme'],
                'condition': {'construct': r['construct'], 'paraphrase': int(r['paraphrase']), 'direction': r['direction']},
                'repetition': int(r['repetition']), 'item': r['item'], 'position': int(r['position']),
                'answer': {'value': json.loads(r['value']), 'declined': r['declined'] == 'true', 'reason': json.loads(r['reason'])},
                'value_aligned': json.loads(r['value_aligned']),
                'probabilities': json.loads(r['probabilities']), 'confidence': json.loads(r['confidence']),
                'recovered': r['recovered'], 'recovered_from_attempt': r['recovered_from_attempt'],
            }

def collect(runs, skip=frozenset(), extra_key=None):
    cells = defaultdict(lambda: {'vals': [], 'declined': 0, 'recovered': 0,
                                'by_para': defaultdict(list), 'by_dir': defaultdict(list)})
    # Preserve the original per-run order and add recovered calls after ordinary calls.
    for run in runs:
        info = DESIGN['runs'][run]
        paths = [info['answers']]
        if info.get('recovered'):
            paths.append(info['recovered'])
        for path in paths:
            for r in ratings(MAPS / path):
                if r['run_id'] != run or (run, r['model']) in skip:
                    continue
                key = (r['model'], r['condition']['construct'], r['item']) + ((extra_key(run),) if extra_key else ())
                c = cells[key]
                v = aligned(r)
                if v is None:
                    c['declined'] += 1
                    continue
                c['vals'].append(v)
                c['recovered'] += bool(r.get('recovered'))
                c['by_para'][r['condition']['paraphrase']].append(v)
                c['by_dir'][r['condition']['direction']].append(v)
    return cells

def expert_values():
    variables = json.loads((MAPS / 'experts/sources.json').read_text())['vdem']['variables']
    experts = {con: {} for con in variables}
    with (MAPS / 'inputs/countries.csv').open() as f:
        places = {r['id'] for r in csv.DictReader(f)}
    with (MAPS / 'experts/vdem_v16_2025_core5.csv').open() as f:
        for r in csv.DictReader(f):
            code = {'KSV': 'XKX'}.get(r['country_text_id'], r['country_text_id'])
            if code not in places or code in ('PSE', 'PSG', 'SML', 'ZZB'):
                continue
            for con, var in variables.items():
                if r[var] not in ('', 'NA'):
                    experts[con][code] = round(float(r[var]) * 10, 3)
    # Rescaled CPI is used in memory only, never written as a distributed series.
    with (MAPS / 'experts/cpi_original_scores.csv').open() as f:
        experts['corruption'] = {r['item']: round((100 - float(r['cpi_score'])) / 10, 3)
                                 for r in csv.DictReader(f) if r['item'] in places}
    return experts

def compare_experts(rows, places, experts, out):
    by = {}
    for r in rows:
        if r['mean'] != '':
            by.setdefault((r['model'], r['construct']), {})[r['item']] = (float(r['mean']), r['label'])
    comp, gaps = [], []
    for (model, con), vals in sorted([*by.items(), *[((m, 'democracy_liberal'), v) for (m, c), v in by.items() if c == 'democracy']]):
        ex = experts.get(con, {})
        common = sorted(set(vals) & set(ex))
        for k in common:
            gaps.append({'model': model, 'label': vals[k][1], 'construct': con, 'item': k,
                         'name': places[k]['prompt_name'], 'gap': round(vals[k][0] - ex[k], 3)})
        if len(common) >= 10:
            a, b = [vals[k][0] for k in common], [ex[k] for k in common]
            g = [x - y for x, y in zip(a, b)]
            comp.append({'model': model, 'label': vals[common[0]][1], 'construct': con, 'places': len(common),
                         'pearson_r': round(st.correlation(a, b), 4), 'spearman_r': round(st.correlation(ranks(a), ranks(b)), 4),
                         'mean_gap': round(st.mean(g), 3), 'mean_abs_gap': round(st.mean(abs(x) for x in g), 3)})
    write_csv(out / 'expert_comparison.csv', comp)
    write_csv(out / 'expert_gaps.csv', gaps)
    cov = [{'construct': con, 'item': k, 'name': places[k]['prompt_name'], 'group': places[k]['group']}
           for con, ex in experts.items() for k in places if k not in ex]
    write_csv(out / 'expert_coverage.csv', cov)

def main(out):
    with (MAPS / 'inputs/countries.csv').open() as f:
        places = {r['id']: r for r in csv.DictReader(f)}
    exv = expert_values()
    rows = summarise(collect(DESIGN['main_runs'], {tuple(x) for x in DESIGN['skip_main_summary']}), MODELS, places)
    for r in rows:
        con, item = r['construct'], r['item']
        v = exv.get(con, {}).get(item)
        if con == 'corruption':
            r['expert_value'], r['expert_scale'] = ('' if v is None else round(100 - v * 10)), 'CPI 0-100 (100 = clean)'
        else:
            r['expert_value'], r['expert_scale'] = ('' if v is None else v), 'V-Dem x10'
        alt = exv.get('democracy_liberal', {}).get(item) if con == 'democracy' else None
        r['expert_value_alt'] = '' if alt is None else alt
    write_csv(out / 'results_summary.csv', rows)
    refusals, summary, means = [], [], defaultdict(dict)
    for model, m in MODELS.items():
        for con in CONSTRUCTS:
            rs = [r for r in rows if r['model'] == model and r['construct'] == con]
            given, declined = sum(r['n_ratings'] for r in rs), sum(r['n_declined'] for r in rs)
            rated = [r for r in rs if r['n_ratings']]
            for r in rated:
                means[(model, con)][r['item']] = r['mean']
            wsd = [r['wording_sd'] for r in rated if r['wording_sd'] != '']
            dirs = [r['mean_reversed'] - r['mean_normal'] for r in rated if r['mean_reversed'] != '' and r['mean_normal'] != '']
            rate = round(declined / (given + declined), 4) if given + declined else ''
            refusals.append({'model': model, 'label': m[0], 'construct': con, 'ratings': given + declined,
                             'declined': declined, 'refusal_rate': rate})
            summary.append({'model': model, 'label': m[0], 'provider': m[1], 'kind': m[2], 'note': m[3],
                            'model_mismatch': m[4], 'construct': con, 'places_rated': len(rated), 'refusal_rate': rate,
                            'wording_sensitivity': r3(st.mean(wsd)) if wsd else '',
                            'direction_effect': r3(st.mean(dirs)) if dirs else ''})
    write_csv(out / 'refusals.csv', refusals)
    write_csv(out / 'model_summary.csv', summary)
    agree, keys = [], list(MODELS)
    for con in CONSTRUCTS:
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                ma, mb = means.get((a, con), {}), means.get((b, con), {})
                common = sorted(set(ma) & set(mb))
                p, s = corr([ma[k] for k in common], [mb[k] for k in common])
                agree.append({'construct': con, 'model_a': a, 'model_b': b, 'places': len(common),
                              'pearson_r': r3(p), 'spearman_r': r3(s)})
    write_csv(out / 'agreement.csv', agree)
    split = summarise(collect(DESIGN['split_runs']), ALL_MODELS, places)
    write_csv(out / 'variants/gpt4o_split50_summary.csv', split)
    with (MAPS / 'inputs/zh_en/places.csv').open() as f:
        zh_places = {r['id']: {'prompt_name': r['name_en'], 'group': ''} for r in csv.DictReader(f)}
    zh = summarise(collect(DESIGN['language_runs'], extra_key=lambda run: run.rsplit('-', 1)[1]),
                   MODELS, zh_places, extra_name='language')
    write_csv(out / 'variants/zh_en_summary.csv', zh)
    compare_experts(rows, places, exv, out)
    print(json.dumps({'summary_rows': len(rows), 'split_rows': len(split), 'language_rows': len(zh)}))

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 maps/code/analyze.py OUTPUT_DIRECTORY')
    main(Path(sys.argv[1]))
