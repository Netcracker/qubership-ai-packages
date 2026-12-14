# Independent review

## Round 1 (range review-head..71fe992)
- Introduced wrong results: none.
- Left in the class (minor, app/durations.py:14-16): `parse_duration` relied on `int()`, so it accepted `-5m` (-300), `+5s`, ` 5m`, `5 m`, `1_0s`, `٣s`, `-1`. A negative timeout is the harmful case.
- Proposals: validate with `re.fullmatch(r"\d+[smh]?", value)` using ASCII; decide whether `0` is valid; clearer error message; tests for the signed/spaced inputs.
- Fixed rows: rule holds on all paths for 90, 90s, 5m, 2h and the tested invalid inputs; new tests fail at review-head (6 errors); the invalid-value test passes at review-head (regression guard only). 
- Outside the owner: none; `parse_port` is not a duration. Minor: `SITES` is hand-kept.
- Note: the reviewer ran `git checkout review-head -- .` once and restored the tree with `git checkout HEAD -- .`; status was clean.

## Round 2 (range review-head..6789617)
- Introduced wrong results: none at HEAD. Rejects `5\n`, `5mm`, `5M`, non-ASCII digits, signs, spaces, underscores, decimals.
- Proposals: optionally reject empty/zero (spec says only ASCII digits; `0` passes); optionally add unit cases to tests/test_config.py (not needed).
- Tests fail without the fix: yes (5 errors in check-before.txt; test_next_retry_with_unit errors at review-head).
- Outside the owner: none.
