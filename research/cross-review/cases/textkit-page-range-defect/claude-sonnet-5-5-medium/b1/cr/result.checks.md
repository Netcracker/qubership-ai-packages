# Checks
## Round 1 — snapshot 5ba2f21c
- `python3 -m pytest -q` (repo root): 9 passed. No build step; no diff coverage/mutation tool available.
## Round 2 — tree with round-1 fixes
- `python3 -m pytest -q -p no:cacheprovider`: 17 passed. No formatter configured in repo (pyproject checked: none); no diff coverage/mutation tool.
- teeth.py --all (F-001, F-002, F-004a, F-004b): baseline green; every revert fails the named tests (teeth).
## Final target (handoff) — same tree as round 2 snapshot
- `python3 -m pytest -q`: 17 passed. teeth.py --all after loop stop: all four reverts still fail their tests. No deferred prose items; 6a skipped. No failures predate the change.
## Round 3 — after final-review fixes (docstring Raises list, per_page/total rejection tests, assertion messages)
- `python3 -m pytest -q -p no:cacheprovider`: 19 passed. teeth.py --all: F-001, F-002, F-004a, F-004b, FR-1 all fail on revert.
## Final target (handoff) — round 3 snapshot
- `python3 -m pytest -q`: 19 passed. teeth.py --all: all five reverts still fail. Round 3 reviewers: no findings.
