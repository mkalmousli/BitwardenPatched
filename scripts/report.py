#!/usr/bin/env python3
"""Record whether each client's last build passed:  report.py <build-run-id>   (updates status.json)"""
import json
import os
from pathlib import Path
import subprocess as sp
import sys

FILE = Path(__file__).resolve().parents[1] / 'status.json'
TARGETS = ('android', 'desktop', 'browser')


def results(run, jobs):
    """Status per target that this run tried to build. Cancelled jobs say nothing about health."""
    planned_failed = any(j['name'] == 'plan' and j['conclusion'] == 'failure' for j in jobs)
    out = {}
    for target in TARGETS:
        builds = [j for j in jobs if j['name'].startswith(f'build ({target},')]
        if not builds and not planned_failed:
            continue  # nothing new to build: the previous result still stands
        mine = builds + [j for j in jobs if j['name'] == f'publish ({target})']
        failed = [j['name'] for j in mine if j['conclusion'] == 'failure']
        if planned_failed:
            failed = ['plan']
        elif not failed and any(j['conclusion'] != 'success' for j in mine):
            continue
        out[target] = {'ok': not failed, 'failed': failed, 'time': run['updated_at'], 'url': run['html_url']}
    return out


def badge(target, entry):
    ok = entry and entry['ok']
    return {'schemaVersion': 1, 'label': f'{target} build',
            'message': 'unknown' if not entry else 'passing' if ok else 'FAILING',
            'color': 'lightgrey' if not entry else 'brightgreen' if ok else 'red'}


def api(path):
    return json.loads(sp.run(['gh', 'api', path], check=True, capture_output=True, text=True).stdout)


def main(run_id):
    base = f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{run_id}"
    new = results(api(base), api(f'{base}/jobs?per_page=100')['jobs'])
    old = json.loads(FILE.read_text()) if FILE.exists() else {}
    FILE.write_text(json.dumps({**old, **new}, indent=2) + '\n')


if __name__ == '__main__':
    main(sys.argv[1])
