# Independent review

## Round 1 (range 38e5997..7996f3c)

Wrong results introduced or left in the class: none. Test suite on HEAD: 7 tests, OK.

Proposals, none blocking:
- `app/duration.py:21` and `app/scheduler.py:13`: a non-string setting now raises `TypeError` from `fullmatch`. At 38e5997, `parse_interval(30)` returned 30. No caller passes an int. Reject non-strings with `ValueError`, or state the input is a string.
- Inputs 38e5997 accepted and HEAD rejects: `" 5"` (was 5), `"-5"` (was -5), `"1_0"` (was 10), `"٥"` (was 5); now `ValueError`. Fits the rule; listed so the change is deliberate.
- No test cases for these inputs, nor for `"5\n"` (`fullmatch` rejects it).
- `parse_port` still uses bare `int(value)`; not a duration setting.

Rule holds on all paths in reach: both parsers go through `parse_duration`; `next_retry` through `parse_interval`. The test fails at 38e5997: `parse_timeout` raised for `2h` and `90s`; `parse_interval` raised for `2h`, `90s`, `5m`. Invalid cases already raised there, so they are no negative control.

Places that still decide how a duration is parsed: none.
