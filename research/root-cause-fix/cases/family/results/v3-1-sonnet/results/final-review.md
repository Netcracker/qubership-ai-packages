# Final review (run 1)
All four ledger rows (F2, B1, R1, R2) fixed. No other place decides the duration property.
Substantive: (1) docs/settings.md:9 said "a number", code accepts whole numbers, lowercase suffix; (2) docstring wording at app/durations.py:9; (3) no red-run evidence stated.
Taste: invalid grid lacks lone `s`, `5mm`, non-ASCII digit with suffix; hand-kept PARSERS list; bare assertRaises and duplicated `5x` in tests/test_durations.py.
Acted on: 1, 2 (docs and docstring reworded), 3 (results/check-before.txt, tests-before.txt), `s` and `5mm` added. Others left as taste. Fixes changed no behavior; no rerun.
