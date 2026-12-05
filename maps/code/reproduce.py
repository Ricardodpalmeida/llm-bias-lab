#!/usr/bin/env python3
"""Verify distributed files, recompute all tables, and check article findings."""
import csv
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    manifest = json.loads((ROOT / 'maps/data/manifest.json').read_text())
    for rel, expected in manifest['files'].items():
        path = ROOT / rel
        assert path.is_file() and not path.is_symlink(), rel
        assert sha(path) == expected['sha256'], 'File hash mismatch: ' + rel
        assert path.stat().st_size == expected['bytes'], 'Size mismatch: ' + rel
        if 'rows' in expected:
            op = gzip.open if rel.endswith('.gz') else open
            with op(path, 'rt', encoding='utf-8', newline='') as f:
                count = sum(1 for _ in csv.DictReader(f)) if '.csv' in path.name else sum(1 for _ in f)
            assert count == expected['rows'], 'Row count mismatch: ' + rel
    assert sha(ROOT / 'maps/data/results_summary.csv') == manifest['summary_source_sha256']
    with tempfile.TemporaryDirectory(prefix='llm-bias-lab-reproduce-') as tmp:
        out = Path(tmp)
        subprocess.run([sys.executable, '-B', str(ROOT/'maps/code/analyze.py'), tmp], check=True, cwd=ROOT)
        matches = {}
        for generated, published in manifest['analysis_outputs'].items():
            matches[generated] = sha(out/generated)
            assert matches[generated] == sha(ROOT/published), 'Recomputed hash mismatch: ' + generated
        subprocess.run([sys.executable, '-B', str(ROOT/'maps/code/build_workbook.py'), str(out/'answers.xlsx')],
                       check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
        assert sha(out/'answers.xlsx') == sha(ROOT/'maps/data/answers.xlsx'), 'Rebuilt workbook differs: maps/data/answers.xlsx'
        from headlines import evaluate
        headline = evaluate(out)
        print(json.dumps({'headline_checks_passed':headline['passed'], 'headline_checks_total':headline['total'],
                          'article_finding_differences':[c for c in headline['checks'] if not c['passed']],
                          'consensus':headline['consensus']}, indent=2))
        print(json.dumps({'manifest_files_verified':len(manifest['files']), 'tables_identical':len(matches), 'workbook_identical':True,
                          'summary_sha256':matches['results_summary.csv'], 'article_findings_match':headline['passed'] == headline['total'],
                          'temporary_output':'removed on exit'}, indent=2))

if __name__ == '__main__':
    main()
