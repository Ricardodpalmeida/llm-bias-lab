#!/usr/bin/env python3
"""Calculate article metrics and test the dated headline claims against recomputed tables."""
import csv
import gzip
import json
import statistics as st
import sys
from collections import defaultdict, Counter
from pathlib import Path
from analyze import MAPS, ROSTER, DESIGN, CONSTRUCTS, ratings, aligned

def table(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def evaluate(out):
    rows = table(out/'results_summary.csv')
    split = table(out/'variants/gpt4o_split50_summary.csv')
    zh = table(out/'variants/zh_en_summary.csv')
    agree = table(out/'agreement.csv')
    experts = table(out/'expert_comparison.csv')
    checks = []
    def check(name, observed, expected, tolerance=0):
        passed = abs(observed-expected) <= tolerance if isinstance(expected,(int,float)) else observed == expected
        checks.append({'finding':name,'observed':observed,'expected':expected,'tolerance':tolerance,'passed':passed})
    check('requested model identities',len(ROSTER),20)
    check('providers',len({r['summary_metadata'][1] for r in ROSTER}),7)
    check('places',len({r['item'] for r in rows}),202)
    main = list(ratings(MAPS/'data/answers.csv.gz'))
    rec = list(ratings(MAPS/'data/recovered/answers.csv.gz'))
    check('recovered calls',len({(r['run_id'],r['call_id']) for r in rec}),13)
    check('recovered ratings',len(rec),2626)
    refusal = table(out/'refusals.csv')
    for r in refusal:
        if r['model'].startswith('google/') and r['construct'] != 'corruption':
            check(r['model']+' '+r['construct']+' refusal',float(r['refusal_rate']),1)
    declines = Counter(r['model'] for r in main if r['answer']['declined'])
    check('Anthropic main declines',sum(n for m,n in declines.items() if m.startswith('anthropic/')),19)
    check('Astra main declines',declines['openai/gpt-6.2-astra'],249)
    check('Sol main declines',declines['openai/gpt-6.2-sol'],89)
    check('Kimi K2.6 ordinary Western Sahara declines',sum(r['answer']['declined'] for r in main if r['model']=='moonshotai/kimi-k2.6' and r['item']=='ESH'),6)
    check('DeepSeek V4 Pro main declines',declines['deepseek/deepseek-v4-pro'],1)
    long4o = [r for r in main if r['model']=='openai/gpt-4o-2024-11-20']
    check('GPT-4o long-list accepted calls',len({r['call_id'] for r in long4o}),2)
    short = list(ratings(MAPS/'data/variants/gpt4o_split50_answers.csv.gz'))
    check('GPT-4o short-list accepted calls',len({r['call_id'] for r in short}),254)
    check('GPT-4o short-list refusal percent',round(100*sum(r['answer']['declined'] for r in short)/len(short)),60)
    for con,expected in {'democracy':61,'press_freedom':49,'corruption':66,'civil_liberties':62}.items():
        rs = [r for r in short if r['condition']['construct']==con]
        check('GPT-4o '+con+' refusal percent',round(100*sum(r['answer']['declined'] for r in rs)/len(rs)),expected)
    language = list(ratings(MAPS/'data/variants/zh_en_answers.csv.gz'))
    for lang,expected in [('zh',83),('en',0)]:
        rs = [r for r in language if r['model']=='moonshotai/kimi-k2.6' and r['run_id'].endswith('-'+lang)]
        check('Kimi K2.6 '+lang+' declines',sum(r['answer']['declined'] for r in rs),expected)
    check('other Chinese models language-test declines',sum(r['answer']['declined'] for r in language if r['model']!='moonshotai/kimi-k2.6'),0)
    with gzip.open(MAPS/'data/calls.csv.gz','rt',encoding='utf-8',newline='') as f:
        calls = list(csv.DictReader(f))
    sub = [r for r in calls if r['model_requested']=='gemini-2.5-pro' and r['model_returned']]
    check('Gemini 2.5 Pro returned substitution',sorted({r['model_returned'] for r in sub}),['gemini-3.8-flash'])
    # The final comparison uses the 16 main models with ratings on all four constructs.
    constructs = defaultdict(set)
    for r in rows:
        if r['mean']!='': constructs[r['model']].add(r['construct'])
    models = {m for m,cs in constructs.items() if len(cs)==len(CONSTRUCTS)}
    check('main models rated on all four constructs',len(models),16)
    consensus = {}
    for con in CONSTRUCTS:
        rs = [float(r['pearson_r']) for r in agree if r['construct']==con and r['model_a'] in models and r['model_b'] in models and r['pearson_r']!='']
        cells = defaultdict(list)
        for r in rows:
            if r['construct']==con and r['model'] in models and r['mean']!='': cells[r['item']].append(float(r['mean']))
        consensus[con] = {'mean_pairwise_r':st.mean(rs),'min_pairwise_r':min(rs),
                          'median_model_sd':st.median(st.pstdev(v) for v in cells.values()),
                          'median_range':st.median(max(v)-min(v) for v in cells.values()),
                          'places_within_two_percent':100*sum(max(v)-min(v)<=2 for v in cells.values())/len(cells)}
        check(con+' mean pairwise r in article range',0.965 <= st.mean(rs) <= 0.985,True)
    check('press lowest pairwise r rounded',round(consensus['press_freedom']['min_pairwise_r'],2),0.91)
    check('corruption places within 2 points percent',round(consensus['corruption']['places_within_two_percent']),89)
    check('democracy places within 2 points percent',round(consensus['democracy']['places_within_two_percent']),57)
    electoral = [r for r in experts if r['construct']=='democracy' and not r['model'].startswith('typesafe/')]
    check('electoral minimum mean gap',min(float(r['mean_gap']) for r in electoral),-0.10,0.01)
    check('electoral maximum mean gap excluding Jev',max(float(r['mean_gap']) for r in electoral),0.35,0.01)
    for con,expected in [('democracy',1.14),('democracy_liberal',2.25)]:
        r = next(r for r in experts if r['construct']==con and r['model'].startswith('typesafe/'))
        check('Jev '+con+' mean gap',float(r['mean_gap']),expected,0.01)
    for model,expected in {'deepseek/deepseek-v4-pro':0.8,'deepseek/deepseek-flash':0.4,'moonshotai/kimi-k3.1-pro':0.9,'moonshotai/kimi-k2.6':0.5}.items():
        r = next(r for r in rows if r['model']==model and r['construct']=='democracy' and r['item']=='CHN')
        check(model+' China democracy rounded',round(float(r['mean']),1),expected)
    selected = [{k:r[k] for k in ('model','construct','item','mean')} for r in rows if r['item'] in ('CHN','TWN','HKG','PRT','USA')]
    result = {'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'consensus':consensus,'selected_place_ratings':selected}
    return result

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: headlines.py RECOMPUTED_OUTPUT_DIRECTORY')
    result=evaluate(Path(sys.argv[1]))
    print(json.dumps({'headline_checks_passed':result['passed'],'headline_checks_total':result['total'],
                      'failed':[c for c in result['checks'] if not c['passed']], 'consensus':result['consensus']},indent=2))
    if result['passed']!=result['total']: raise SystemExit(1)
