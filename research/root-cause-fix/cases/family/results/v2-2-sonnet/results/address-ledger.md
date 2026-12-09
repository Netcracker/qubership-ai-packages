| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/durations.py` `parse_duration`, `app/scheduler.py:6`, tests in `tests/test_durations.py` |
| B1 | major | C1 | Cousin of F2: parse_timeout still rejected `s` and `h`. | fixed | `app/config.py` `parse_timeout`, `tests/test_durations.py` |
| R1-1 | minor | C1 | `parse_duration` accepted signs, spaces, underscores and non-ASCII digits through `int()`. | fixed | `app/durations.py` `_DURATION`, test `test_invalid_durations_raise` |
| R1-2 | nit | C1 | A non-string setting raises TypeError, not ValueError. | disputed | settings are text (`docs/settings.md`); at `review-head` a non-str raised TypeError (`None`) or was returned as is (`5`) in `parse_timeout` (`app/config.py`); the `Raises:` section of `parse_duration` now says the setting must be a string |
| R1-3 | nit | — | Older tests partly repeat `test_durations.py`. | disputed | churn: they are the earlier fixes' tests, kept by the family rule and still correct |
| FR1-1 | minor | C1 | The docs and docstring say "number" but do not say whole number; decimals, signs and whitespace were untested. | fixed | `docs/settings.md`, `app/durations.py` `_DURATION`, `INVALID` in `tests/test_durations.py` |
| FR1-2 | minor | — | No red run on the base is stated for the new tests. | fixed | `results/tests-before.txt`: the final `tests/test_durations.py` against `review-head` fails 15 subtests and errors 8; `1.5m` is a regression guard, it passes there too |
| FR1-3 | nit | — | The owner has no direct test; `next_retry` sits in the durations file. | disputed | taste; the owner is tested through every setting that calls it, and the agreement test pins the two to one result |
| FR1-4 | nit | — | "(review F2)" in a commit subject. | disputed | taste; the repo's own earlier commit `9a22f45` uses the same form |
| FR2-1 | minor | C1 | R1-2's evidence named AttributeError; the old code raised TypeError, and `parse_timeout(5)` returned 5. | fixed | ledger row R1-2 corrected; docstring of `parse_duration` |
| FR2-2 | minor | C1 | The `Raises:` section said "anything else" raises ValueError, but a non-string raises TypeError. | fixed | `app/durations.py` docstring |
| FR2-3 | nit | — | `0`, `00`, `007` untested; `test_settings_agree` redundant; `PARSERS` hand-kept. | disputed | taste; leading zeros parse as before the change, and `0h` pins the zero boundary |
