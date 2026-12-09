# Independent review

## Round 1 (range 9bd3cac..cc12033)

Wrong results introduced or left in the class: none at HEAD that depend on the task statement.

Proposals (not defects against the task statement):
- Negative durations: `app/config.py:21-22` return -300 for `-5m` and negative values for bare `-5`. 9bd3cac gave -300 for `-5m` on `timeout`; `retry_interval` now also returns -300 for `-5m` (it raised ValueError before). Nothing rejects negatives.
- Odd numeric spellings: `1_0s` returns 10, `+5m` returns 300, Arabic-Indic digits work, `5 m` returns 300, `5\n` returns 5. All come from `int()`.
- Test gap: no case for negative values, whitespace, or uppercase units.
- Docstring: the `Raises:` section says "has no number"; it could also mention a non-integer number.

Fixed rows:
- F2: the rule holds on every path in its reach (`parse_interval`, `next_retry`); the named tests fail without the fix (checked against the 9bd3cac tree).
- B1: holds; `parse_timeout` has no other path. `timeout` with `90s` and `2h` errors without the fix; `30s` itself not run, `90s` covers the same suffix.
- The refused-forms test passes at 9bd3cac (boundary control, not a negative control for the fix). The `5m` case errors only for `retry_interval`.

Owner check: no place still decides the duration property. `parse_duration` in `app/config.py` is the only owner; the earlier `m` branch is gone.
