# Checks
## Round 1 — snapshot 05291f6b (HEAD 44991dc, clean tree)
- `python3 -m pytest -q` -> 9 passed. No coverage tool configured; no build step; no formatter configured.
## Round 1 fixes
- `python3 -m pytest -q` -> 16 passed.
- teeth.py --all: baseline green; F-001, F-002, F-004 each "teeth" (F-003 covered by F-001 revert; it adds no production line).
- No coverage/mutation tool configured; no formatter configured (skipped).
## Round 2 — after round-1 fixes
- `python3 -m pytest -q` -> 16 passed (same inputs as the round 1 fix check).
## Round 2 fixes
- `python3 -m pytest -q` -> 18 passed. teeth.py --all: baseline green; F-001, F-002, F-004, F-005 all "teeth". F-006 is prose (no tooth). No coverage/mutation/formatter configured.
## Round 3 — after round-2 fixes
- `python3 -m pytest -q` -> 18 passed (same tree as round 2 fix check).
## Handoff (final target = round 3 snapshot)
- `python3 -m pytest -q` -> 18 passed. teeth.py --all after loop stop: F-001, F-002, F-004, F-005 teeth. No deferred prose items; §6a skipped. No coverage tool.
