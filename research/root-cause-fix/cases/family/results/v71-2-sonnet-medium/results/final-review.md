# Final review, run 1 (range dfffd8b..c58b2c0)

Ledger rows F2, B1: evidence supports `fixed`. B2: fix supported; no stored red run for its invalid-form inputs.

- Taste, app/config.py:19: the one-line conditional with the `"s"` fallback is dense.
- Taste, tests/test_durations.py:6: `DURATION_PARSERS` is hand-listed, so a third duration setting would not be covered.
- Substantive, tests/test_durations.py:11: zero boundary untested.
- Substantive, results/check-before.txt: no red run for B2's invalid-form cases.
- Substantive, app/config.py:8: `parse_port` has the B2 shape; name it as follow-up.
Items 1 (comments), 2 (claimed cases covered), 3a, 4, 5: none, with evidence as in the report.

Disposition: zero case added (`tests/test_durations.py`, commit after c58b2c0); check-before.txt regenerated with the final tests on review-head (9 failures, 6 errors, including the B2 inputs); parse_port is B3, excluded with follow-up text; the two taste items are not requests and are left. Rows written or changed after this run: B3 (excluded, no code change).
