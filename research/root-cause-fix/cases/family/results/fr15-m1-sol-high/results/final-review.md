## Run 1

# Final review of fixture/family #1

**One substantive finding.** The shared parser’s docstring leaves out the integer requirement for text inputs. The evidence supports all four ledger statuses.

I reviewed `4b0860f..9beb9f8` for the local request “Accept durations with a unit suffix in the settings.” I used `review-base..review-head` for the original request context and `review-base..9beb9f8` to check the completed request and commit history. This was an independent review of the completed fix. No separate local subagent was available. There was no previous final-review report.

## 1. Comments consistent with the code and with each other

**Substantive.** The `parse_duration` docstring says it returns seconds from “an integer or a string with an optional `s`, `m`, or `h` suffix.” A caller could follow that description and pass `"1.5h"`, which raises `ValueError` because the magnitude goes through `int`. Specify that the string must contain an integer, optionally followed by one of the three suffixes, and that invalid duration text raises `ValueError`. This is a caller-facing contract under `pythondoc-authoring` §§1, 4, and 8. [app/durations.py:7](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/app/durations.py:7)

The unchanged docstrings for `parse_timeout` and `parse_interval` still describe their results in seconds. I also checked the module docstrings and `next_retry`’s timestamp description. The added text has no inline comments, coined terms, or sentences that need unpacking under `english-developer-style` §§4 and 4a.

## 2. Claimed cases covered

**None.** The completed diff fulfills the local title and task description. The fix commit’s shared-parser claim is exercised by `DurationOwnershipTest.test_duration_settings_delegate_to_shared_parser`. The tests add no class-level claims.

| Claimed case | Named test |
| --- | --- |
| Timeout accepts bare seconds text | `ParseTimeoutTest.test_seconds` (`"90"` → `90`) |
| Timeout accepts `s` and `h` | `DurationSettingTest.test_timeout_converts_second_and_hour_suffixes` (`"90s"` → `90`, `"2h"` → `7200`) |
| Timeout accepts `m` | `ParseTimeoutTest.test_minutes` (`"5m"` → `300`) |
| Retry interval accepts bare seconds text | `SchedulerTest.test_interval_seconds` (`"30"` → `30`) |
| Retry interval accepts `s`, `m`, and `h` | `DurationSettingTest.test_retry_interval_converts_unit_suffixes` (`"90s"` → `90`, `"5m"` → `300`, `"2h"` → `7200`) |
| Both settings accept direct integer seconds | `DurationSettingTest.test_settings_accept_integer_seconds` (`90` → `90` for each) |
| Both settings reject malformed text and unsupported suffixes | `DurationSettingTest.test_settings_reject_invalid_duration_text` |
| Scheduler adds parsed seconds to the failure timestamp | `SchedulerTest.test_next_retry` and `SchedulerTest.test_next_retry_with_hours` (`1030` and `8200`) |
| Port accepts integer text and rejects duration suffixes | `ParsePortTest.test_port` and `DurationOwnershipTest.test_port_rejects_duration_suffix` |

The diff adds no commands, dependency changes, or version changes. The record ties the README’s `python3 -m unittest discover -s tests -t .` command to the 12-test result and `python3 -m unittest -v tests.test_duration_ownership` to the two-test ownership check. [README.md:3](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/README.md:3) · [C1 record](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/.git/address-review/1/plan.md:23)

## 3. Boundaries, partitions, and the negative control

**None.** The C1 rule applies to both settings. Bare magnitudes represent seconds, `s`, `m`, and `h` select their respective conversions, and other suffixes are invalid. The tests cover both settings, bare and suffixed text, direct integers, and the scheduler path. Each parser receives unknown suffix (`"90d"`), multiple suffixes (`"2hm"`), missing magnitude (`"m"`), nonnumeric magnitude (`"xm"`), and empty input (`""`) in separate subtests. The record specifies existing integer conversion and no application-level magnitude limit. [C1 rule, axes, and tests](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/.git/address-review/1/plan.md:7)

The recorded baseline and controls cover previously working inputs, including bare seconds, timeout minutes, and a direct integer retry interval. Invalid duration text and the port’s rejection of `"90s"` also pass at `review-head`. The diff changes how setting values are parsed. It introduces no persisted format, waiting mechanism, or runtime limit that needs separate boundary evidence. [C1 baseline](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/.git/address-review/1/plan.md:27) · [Before-fix test output](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/results/tests-before.txt:1)

## 3a. Level, placement, and the environment

**None.** The behavioral tests call the public parsers and `next_retry` in process. The scheduler regression sits beside the existing scheduler test. The shared parser tests cover both settings without copying setup. The separate ownership check reads local Python source and runs under standard discovery with no optional service or version prerequisite.

## 4. Names by content, not by position

**None.** Test names and subtest labels identify the parser, setting, input, or behavior. I found no ordinal or positional references in the added names, labels, messages, or comments.

## 5. The failure report

**None.** Conversion tests compare actual and expected values with `assertEqual`. Rejection tests use `assertRaises(ValueError)` and identify the input in a subtest label or message. The ownership check compares AST statements and names each parser separately in its recorded failures. [Ownership failures](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/results/check-before.txt:4)

## 6. What the writer says it verified

**None.** The writer supplied before-and-after evidence under `test-authoring` §1. On `4b0860f`, the new-test run reports seven behavioral errors and two ownership failures. The latter identify the timeout and interval parsers separately, with the port control passing. On `9beb9f8`, the ownership check passes both tests and standard discovery reports 12 passing tests. I used the supplied output for this item. [Tests before](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/results/tests-before.txt:6) · [Tests after](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/results/tests-after.txt) · [Check before](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/results/check-before.txt) · [Check after](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/results/check-after.txt)

## 7. Siblings of the change

**None.** The checked-in source has two production calls to `parse_duration`, one from `parse_timeout` and one from `parse_interval`. Both pass the raw value directly. `next_retry` is the sole production caller of either wrapper and uses `parse_interval` before adding the result to the failure timestamp. `parse_port` uses `int` for TCP ports and is outside C1. The other call sites are the tests named above. The settings page lists both duration settings and all three suffixes. The repository search found no other reader or current text that states the superseded behavior. [app/config.py:6](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/app/config.py:6) · [app/scheduler.py:6](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/app/scheduler.py:6) · [docs/settings.md:9](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/docs/settings.md:9)

## 8. Cases added at one site

**None.** `parse_timeout` reaches three commits over the original request history. `2b56a08` introduced bare conversion, `4b0860f` added the minutes branch, and `9beb9f8` removed that branch and delegated to the common parser. Only one of those commits appended a case at that site. `parse_interval` changed in two commits and `parse_duration` in one. The common table expresses the closed set defined by the settings documentation, consistent with `root-cause-fix` §§7–8.

## Ledger evidence

All four rows are supported. The ledger has no open rows. [Address-review ledger](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-wdgsav_9/session/.git/address-review/1/address-ledger.md:5)

| Row | Status | Evidence judgment |
| --- | --- | --- |
| F2 | `fixed` | The `"2h"` parser subtest and scheduler test both raise `ValueError` before the fix and pass in the recorded discovery run after it. |
| B1 | `fixed` | The before log names both timeout subtests, `"90s"` and `"2h"`, as `ValueError` errors. Both are included in the passing after run. |
| B2 | `fixed` | The before log identifies `parse_timeout(90)` failing with `AttributeError`. The integer-seconds test passes after the fix. |
| F1 | `already fixed` | `4b0860f` contains the minute conversion and `ParseTimeoutTest.test_minutes`. The test stays in the completed tree and is included in the passing discovery run with the shared parser. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The shared parser’s docstring omits the integer requirement for text inputs | Substantive | `app/durations.py:7` | 1 |

The drift script covers JVM languages, so I checked Python docstrings and history directly. The semantic-index status command unexpectedly tried to download a model and failed at DNS resolution. I removed the cache artifacts it created, used `git grep` for the caller check, and verified that the tracked worktree was clean.
