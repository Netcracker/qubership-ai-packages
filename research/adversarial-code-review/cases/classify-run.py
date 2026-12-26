#!/usr/bin/env python3
"""Classify one run of a review case by whether it ran the review pipeline.

Usage: classify-run.py <run directory>...

A run directory is what run-review-case.sh wrote for one run:
<case>/<model>-<effort>/<label>/. For each directory, prints one line:

  <label> class=<full|partial|skip> cost=<USD> axis_agents=<n> verifier=<y|n>
  measure=<y|n> review_json=<valid|invalid: why|missing> rendered=<y|n>

full    at least two subagents that review axes, a verifier subagent, a
        review.json valid against review-delivery's schema, and the review
        rendered (review-delivery loaded or render-ledger.py run, and a
        ledger in the directory);
skip    no subagent at all: the session reviewed the change in its own context;
partial anything between.

The subagents are told apart by the description the session gave each Agent
call in tools.txt: one that names verification is the verifier, one that names
measurement, coverage, or mutation is the measurement subagent, one that names a
sweep, a merge, or a gap (the read-gap pass) is neither, and every other one
counts as an axis subagent. Read tools.txt where a description is unclear.
The classification says whether the pipeline ran, not whether the review is
right. Exits 1 when a directory lacks tools.txt or run.txt.
"""
import json
import re
import sys
from pathlib import Path

SCHEMA = (Path(__file__).resolve().parents[3]
          / 'agent-packages/review-delivery/.apm/skills/review-delivery/schema/review.schema.json')
NOT_AXIS = re.compile(r'verif|measur|coverage|mutation|sweep|merge|gap', re.I)


def check_review(path):
    if not path.exists():
        return 'missing'
    try:
        review = json.loads(path.read_text())
    except ValueError as e:
        return f'invalid: not JSON ({e})'
    try:
        import jsonschema
    except ImportError:
        missing = [k for k in json.loads(SCHEMA.read_text()).get('required', []) if k not in review]
        return f'invalid: missing {missing}' if missing else 'valid (required keys only; jsonschema not installed)'
    errors = sorted(jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text())).iter_errors(review),
                    key=lambda e: list(e.path))
    return 'valid' if not errors else f'invalid: {errors[0].message} at {list(errors[0].path)}'


status = 0
for arg in sys.argv[1:]:
    run = Path(arg)
    if not (run / 'tools.txt').exists() or not (run / 'run.txt').exists():
        print(f'{run.name} no tools.txt or run.txt')
        status = 1
        continue
    tools = (run / 'tools.txt').read_text().splitlines()
    names = [m.group(1) if (m := re.search(r'"description": "([^"]*)"', t)) else '?'
             for t in tools if t.startswith('Agent:')]
    axes = [n for n in names if not NOT_AXIS.search(n)]
    verifier = any(re.search(r'verif', n, re.I) for n in names)
    measure = any(re.search(r'measur|coverage|mutation', n, re.I) for n in names)
    review = check_review(run / 'review.json')
    rendered = (any(re.search(r'"skill": "review-delivery"|render-ledger|review-delivery/SKILL\.md', t) for t in tools)
                and any(p.name.startswith('ledger') for p in run.iterdir()))
    cost = re.search(r'cost_usd: (\S+)', (run / 'run.txt').read_text())
    if not names:
        klass = 'skip'
    elif len(axes) >= 2 and verifier and review.startswith('valid') and rendered:
        klass = 'full'
    else:
        klass = 'partial'
    print(f"{run.name} class={klass} cost={cost.group(1) if cost else '?'} axis_agents={len(axes)} "
          f"verifier={'y' if verifier else 'n'} measure={'y' if measure else 'n'} review_json={review} "
          f"rendered={'y' if rendered else 'n'}")
sys.exit(status)
