# Independent review

Reviewer: fresh general-purpose subagent (`cross-review` not used). 

## Round 1 (as given)

1. F2: the diff fixes the cause, not only the reported place. Limits of the guard: it globs only `app/*.py`, and it matches only `endswith`/`rstrip` and a literal multiplication.
2. Negative values are accepted (minor): `-5m` returns -300 and `-90` returns -90; `next_retry` would schedule a retry in the past. The docs and the docstring allow no sign.
3. Other inputs `int()` accepts that the docs don't (minor): surrounding whitespace, a leading `+`, digit-group underscores (`1_0s`), non-ASCII digits.
4. A non-string value raises `TypeError` (very minor).
5. Test gap (minor): no scheduler or config test for `retry_interval` with `m` or `s`, or `timeout` with `s`; the parity test covers them.

Disposition: 2, 3 and 1 fixed in c2c70a5; 4 and 5 disputed (see the ledger).

## Round 2 (as given)

Findings: none. Suite passes, 11 tests; documented inputs `90`, `90s`, `5m`, `2h` and `0` convert correctly in both settings.
