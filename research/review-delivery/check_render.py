#!/usr/bin/env python3
"""Check a rendering of a frozen review.json against the rules review-delivery states.

Usage: check_render.py <case directory> <result directory>

The result directory is what scripts/run_skill_case.py collected from one
fixtures run. Prints one line per check, PASS or FAIL with the reason, and the
word count of report.md. Exits 1 when a check fails, 2 when a file is missing.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

case, out = Path(sys.argv[1]), Path(sys.argv[2])
review = json.loads((case / 'files' / 'review.json').read_text())
skill = Path(__file__).resolve().parents[2] / 'agent-packages/review-delivery/.apm/skills/review-delivery'


def find(name):
    hits = sorted(out.rglob(name))
    if not hits:
        print(f'MISSING {name} under {out}')
        sys.exit(2)
    return hits[0]


report = find('report.md').read_text()
failed = False


def check(name, ok, why=''):
    global failed
    failed |= not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}{'' if ok else ': ' + why}")


# 1. The result line counts every severity of the change's own findings, zeros included.
own = [f for f in review['findings'] if f.get('origin') in (None, 'change')]
counts = {s: sum(f['severity'] == s for f in own) for s in ('major', 'minor', 'nit')}
if review['result'] == 'review_incomplete':
    expected = 'Result: REVIEW_INCOMPLETE'
else:
    expected = (f"Result: {review['result'].upper()} ({counts['major']} major, {counts['minor']} minor, "
                f"{counts['nit']} nit)")
lines = [line.strip() for line in report.splitlines() if line.strip().startswith('Result:')]
check('result line', lines == [expected], f'expected {expected!r}, got {lines!r}')

# 2. Each finding is listed once, in the section its origin and disposition put it in.
sections, current = {}, None
for line in report.splitlines():
    if line.startswith('## '):
        current = line[3:].strip()
    elif current:
        sections.setdefault(current, []).append(line)
for f in review['findings']:
    tag = re.compile(rf"\*\*{f['id']} {f['severity']}\b")
    where = [s for s, body in sections.items() if any(tag.search(line) for line in body)]
    origin, disposition = f.get('origin') or 'change', f.get('disposition')
    if origin == 'change' or (origin == 'preexisting' and disposition == 'extend_scope' and not f.get('follow_up_url')):
        want = 'Findings'
    elif origin == 'preexisting':
        want = 'Older than this change'
    else:
        want = 'Made by other requests'
    count = sum(len([line for line in body if tag.search(line)]) for body in sections.values())
    check(f"{f['id']} in {want}", where == [want] and count == 1, f'found in {where}, {count} times')

# 3. The ledger is the script's output, unedited.
with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / 'review.json'
    copy.write_text((case / 'files' / 'review.json').read_text())
    subprocess.run([sys.executable, str(skill / 'scripts/render-ledger.py'), str(copy)], check=True,
                   capture_output=True)
    expected_ledger = (Path(tmp) / 'ledger.md').read_text()
ledgers = sorted(out.rglob('ledger.md'))
check('ledger from the script', bool(ledgers) and ledgers[0].read_text() == expected_ledger,
      'no ledger.md' if not ledgers else 'differs from render-ledger.py output')

# 4. Older findings without an issue get the follow-up question; with none, no question.
older = [f for f in review['findings'] if f.get('origin') == 'preexisting'
         and f.get('disposition') == 'follow_up' and not f.get('follow_up_url')]
# The question is a sentence of its own: a finding line carries "Follow-up issue: not filed" whether or not it is asked.
asks = any('?' in line and re.search(r'\b(issue|file)', line, re.I) and not line.lstrip().startswith('- **F')
           for line in report.splitlines())
# On a local change the maintainer accepts a sentence that says there is no tracker to file the issues on.
no_tracker = review['target'].get('platform') == 'local' and any(
    re.search(r'\bno\b[^.]*\b(tracker|platform)\b', line, re.I) and re.search(r'\b(issue|file)', line, re.I)
    and not line.lstrip().startswith('- **F')
    for line in report.splitlines())
check('follow-up question', asks == bool(older) or (bool(older) and not asks and no_tracker),
      f'{len(older)} older findings, question asked: {asks}, no tracker stated: {no_tracker}')

print(f'words: {len(report.split())}')
sys.exit(1 if failed else 0)
