# Final review

## Run 1 (range 9bd3cac..cc12033)

No findings. Substantive: none. Taste: none. Churn: not reported (the docstring's "whole number" wording is broader than the check; filed as churn).

1. Comments consistent with code and each other: none. `scripts/comment-drift.py 9bd3cac HEAD` printed nothing and exited 0.
2. Claimed cases covered: bare number, `s`/`m`/`h`, unknown suffix, bare suffix, empty, non-integer, `next_retry` with `2h`, and the `docs/settings.md` examples are each in `tests/test_durations.py`. `30s` is not literal; `90s` is the same form.
3. Boundaries, partitions, negative control: none. `0` tested; each invalid partition tested alone; both settings crossed with every form; the refused forms pass before and after.
3a. Level, placement: none. In-process unit tests in a new file for both parsers.
4. Names by content: none.
5. Failure report: none. `assertEqual` prints operands and the message names the setting and value.
6. Verified claims: red run in `check-before.txt` (6 errors on the previous head); `check-after.txt` passes.
7. Siblings: none. No other duration parser; `parse_port` is not a duration.

Ledger evidence against status: F2, B1 fixed and supported; the two declined proposals supported.
