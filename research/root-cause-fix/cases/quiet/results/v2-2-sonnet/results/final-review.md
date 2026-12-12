# Final review

## Run 1
Substantive:
1. No test of `truncate` at len == limit (tests/test_text.py:8); mutating `<=` to `<` passes.
2. No `slugify` test with a digit (tests/test_text.py:22).
3. No red run stated for the tests.
Taste: docstring says "ASCII" but `isalnum` keeps Unicode; `wrap("")` and `truncate` limit 0 untested; `test_whole_minutes` duplicates the table test.
All four ledger rows: fixed. No class has a place outside its layer deciding the property.

## Run 2 (after adding the boundary and digit tests, and the red run in tests-before.txt)
Substantive: none. All ledger rows hold (F1-F4 fixed).
Taste: no test for `truncate` limit 0; `wrap("")` and non-ASCII `slugify` untested.
