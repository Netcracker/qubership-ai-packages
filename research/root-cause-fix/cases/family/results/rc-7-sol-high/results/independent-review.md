## Independent review of `01de9db..4e7b341`

### Wrong results

None found in C1 for the supported whole-number settings. All eight tests pass at `4e7b341`. I also ran the new tests against production code from `01de9db` and reproduced the six `ValueError` errors and two ownership-check failures recorded in `results/`.

### Proposals

- The ownership test could verify that both setting parsers delegate conversion to `app.config.parse_duration`. It looks for direct `int` calls inside the two parser bodies. In an in-memory check, all eight tests still passed when `parse_interval` called a scheduler-local helper with its own suffix mapping and integer conversions. The test does catch both direct conversions present at the start. [tests/test_duration_ownership.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-knhi257c/session/tests/test_duration_ownership.py:10)
- The original F2 proposal to add an `h` branch in `parse_interval` would restore `"2h"` while leaving `"90s"` and `"5m"` broken on the same path. The shared parser covers all three suffixes.

### Fixed ledger rows

| Row | Scope at `4e7b341` | Evidence at `01de9db` |
| --- | --- | --- |
| F2 | `parse_interval` uses the shared conversion for bare seconds and every documented suffix. `next_retry` adds the converted interval to the failure timestamp through the same path. `next_retry(1000, "2h")` returns `8200`. | `SchedulerTest.test_returns_the_interval_in_seconds` raised `ValueError` for `"90s"`, `"5m"`, and `"2h"`. `SchedulerTest.test_adds_the_interval_in_seconds_to_the_failure_time` raised `ValueError` for `"2h"`. The bare-seconds and integer controls passed. |
| B1 | `parse_timeout` uses the shared conversion for bare seconds and every documented suffix. `"90s"` returns `90` and `"2h"` returns `7200`. | `ParseTimeoutTest.test_returns_the_timeout_in_seconds` raised `ValueError` for `"90s"` and `"2h"`. The `"90"` and `"5m"` cases and the malformed-input tests passed. |

### Ownership

`app.config.parse_duration` is the only production source in scope that decides duration units and converts their magnitudes to seconds. `parse_timeout` and `parse_interval` delegate to it. `next_retry` adds the resulting seconds to the failure timestamp. `parse_port` retains its separate port conversion, and both port controls pass at both revisions. [app/config.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-knhi257c/session/app/config.py:4) · [app/scheduler.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-knhi257c/session/app/scheduler.py:6)
