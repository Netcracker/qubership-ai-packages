# Checks

## Round 1 — snapshot a841e2cc3d1f8444c19ca7664cba033c7d1fa1cb

- `python3 -m pytest -q -p no:cacheprovider` (whole suite, PYTHONDONTWRITEBYTECODE=1): exit 0, 7 passed.
- Build, formatter, linter: skipped; pyproject.toml configures none.
- Diff coverage and mutation testing: skipped; the build reports neither.
- Failures that predate the change: none seen.

## Handoff — final target, tree 863b446ab50b5c68ff2ac18a4b4d285bdb99965f (same as round 1; no edits were made)

- `python3 -m pytest -q -p no:cacheprovider`: exit 0, 7 passed.
- Skipped, as in round 1: build, formatter, linter, diff coverage, mutation testing (none configured).
- `teeth.py --all`: not applicable; the run made no fixes, so there are no reverts.

The handoff above was superseded: the final review (§6b) asked for two test cases, which opened round 2.

## Round 2 — snapshot 25e5889a3f85e1ffb5e09637447ae2519c3795a3, tree 76e9be6bc9c8e3728f8f81bb1cca664667464a1a

- `python3 -m pytest -q -p no:cacheprovider` (whole suite): exit 0, 9 passed.
- `teeth.py --dir teeth --all`: exit 0; 4 of 4 reverts have teeth (base-revert, remainder-one-only, not-below-one-page, fixed-page-size).
- Skipped, as in round 1: build, formatter, linter, diff coverage, mutation testing (none configured).
- Failures that predate the change: none seen.

## Handoff — final target, tree 76e9be6bc9c8e3728f8f81bb1cca664667464a1a (same as round 2; no edits since)

- `python3 -m pytest -q -p no:cacheprovider`: exit 0, 9 passed.
- `teeth.py --dir teeth --all`: 4 of 4 reverts have teeth.
- Skipped, as in round 1: build, formatter, linter, diff coverage, mutation testing (none configured).
- Second final review (§6b) on this tree: no findings.
