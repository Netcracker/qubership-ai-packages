# Plan
## C1 - Each duration setting parses on its own (F2; family FAM1, recurring)
- Rule: every duration setting is converted by one function that knows s, m, h and a bare number.
- Layer: `app.config.parse_duration`; `parse_timeout` and `parse_interval` delegate to it.
- Cousin: `parse_timeout` lacked `s` and `h` (the earlier F1 fix added only `m`); fixed by the same function. B1.
- Replaces the earlier `m` special case in `parse_timeout` (commit 48c2ca3).
- Combinations: each unit x both settings, bare number, empty, bare suffix, unknown/uppercase suffix, fraction.
- Check: `test_interval_and_timeout_agree` compares both settings over the documented forms. No tooling change.
- Result: fixed.
