## Independent review round 1 · fixture/family #1

**Wrong results in C1 at `9beb9f8`: none.** Both duration settings follow the C1 rule across its reach using the existing `int` conversion. Bare values convert directly, `s`, `m`, and `h` apply multipliers of 1, 60, and 3600, and invalid suffixes or malformed numbers raise `ValueError`. [docs/settings.md](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/docs/settings.md:9) · [app/durations.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/app/durations.py:6)

### Fixed rows

| Row | Rule holds across its reach at `9beb9f8` | Evidence fails at `review-head` (`4b0860f`) |
| --- | --- | --- |
| **F2** | **Yes.** `parse_interval` handles bare seconds and all three suffixes. `next_retry` adds the parsed seconds for every form. `next_retry(1000, "2h")` returns `8200`. | **Yes.** `test_retry_interval_converts_unit_suffixes` raises `ValueError` for all three suffixes, and `test_next_retry_with_hours` raises it on the scheduling path. Both tests pass at `9beb9f8`. |
| **B1** | **Yes.** `parse_timeout` handles bare seconds and all three suffixes. `"90s"`, `"5m"`, and `"2h"` return `90`, `300`, and `7200`. | **Yes.** Both subtests of `test_timeout_converts_second_and_hour_suffixes` raise `ValueError`. The minutes and bare-seconds tests pass on both revisions. |
| **B2** | **Yes.** Both parsers accept direct integers as seconds. I checked zero, negative, and large integers as well as `90`. | **Yes.** The timeout subtest of `test_settings_accept_integer_seconds` raises `AttributeError`. The retry interval subtest passes on both revisions. |

All 12 tests pass at `9beb9f8`. Running the same tests with the `review-head` parsers loaded in memory reproduced seven behavioral errors and two ownership failures. The invalid-text and port controls passed on both revisions.

### Ownership

**Sites outside the claimed owner: none.** Both public parsers pass the raw value directly to `app.durations.parse_duration`. `next_retry` adds the parsed interval to the failure timestamp. The ownership test flags each old parser separately, and `parse_port("90s")` raises `ValueError` on both revisions. [app/config.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/app/config.py:13) · [app/scheduler.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/app/scheduler.py:8) · [tests/test_duration_ownership.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/tests/test_duration_ownership.py:10)

### Proposals

None.
