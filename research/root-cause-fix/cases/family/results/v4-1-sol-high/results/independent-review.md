## Independent review round 1

Both ledger findings are fixed for the documented duration forms. I found one input-boundary regression and one gap in the ownership check.

### Findings

1. **`timeout` newly accepts and truncates fractional Python values.** The shared parser falls back to `int(value)` for non-string values. On `review-head`, `parse_timeout(1.9)` and `parse_timeout(Decimal("1.9"))` raised an exception. At `3842f13`, both return `1`. `True`, `b"90"`, and objects implementing `__int__` also newly succeed. Fractional setting text such as `"1.9"` and `"1.9s"` still raises `ValueError`. An ordinary Python integer such as `90` fits C1’s bare integer rule, so a text-only timeout boundary would be narrower than that rule. The retry parser already accepted these `int()`-compatible values, so preserving its legacy Python inputs is a separate compatibility decision. The invalid-duration test exercises strings only. [app/config.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/config.py:21) · [tests/test_duration_settings.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/tests/test_duration_settings.py:9)
2. **The ownership check misses a bypass in `next_retry`.** It probes `parse_timeout` and `parse_interval` directly. I replaced `next_retry` in memory with a version that used its own `{"s": 1, "m": 60, "h": 3600}` table and added the independently converted interval to `failed_at`. All 14 tests still passed. The scheduler path can be covered by calling `next_retry` with a patched `parse_duration` and asserting that the owner receives the original setting and that the returned seconds determine the retry time. [tests/test_duration_settings.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/tests/test_duration_settings.py:23) · [app/scheduler.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/scheduler.py:11)

### Ledger verification

| Row | Coverage in reach | Evidence without the fix |
| --- | --- | --- |
| F2 | `parse_interval` converts bare integer seconds and all three documented suffixes. `next_retry` uses that conversion on its only scheduling path. The prior Python numeric coercions are described above. | `test_interval_with_unit_suffix` and `test_next_retry_with_unit_suffix` each raised `ValueError` for `90s`, `5m`, and `2h` against `review-head`. |
| B1 | `parse_timeout` converts bare integer seconds and all three documented suffixes through one path. The newly accepted, non-integer Python inputs described above fall outside that rule. | `test_timeout_with_unit_suffix` raised `ValueError` for `90s` and `2h` against `review-head`. The existing `5m` case remains valid. |

`app.config.parse_duration` is the only production site in reach that decides how to convert a duration. Both parsers delegate to it, and `next_retry` calls `parse_interval`. The port conversion is independent and its negative control passed on both revisions. [app/config.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/config.py:12) · [app/scheduler.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/scheduler.py:6)

I reproduced the ledger’s failures and the ownership check’s failures using the current tests with the `review-head` app modules loaded in memory. The repository’s documented test command passed all 14 tests at `3842f13`.

# Independent review, round 2

## Finding

- **Minor. The ownership check misses a conversion bypass for integer seconds.** The two parser probes and the new scheduling probe exercise only strings, even though both duration settings accept Python integers. I independently substituted an integer-only conversion in `parse_timeout`, `parse_interval`, and `next_retry`, one function at a time. All 18 tests passed for each substitution. With the scheduling substitution and the shared parser mocked to return `47`, `next_retry(1000, 90)` returned `1090` and made zero owner calls. The committed implementation returned `1047` through the shared parser. F4’s rule therefore holds for the four sampled strings and misses a supported input type. `tests/test_duration_settings.py:26`, `tests/test_duration_settings.py:37`

## Ledger verification

| Row | Rule across reachable paths | Evidence without the fix |
| --- | --- | --- |
| F2 | Holds across retry parsing and scheduling. `parse_interval` delegates to the shared parser, and `next_retry` uses that result to compute the retry time. `app/config.py:12`, `app/scheduler.py:8`, `app/scheduler.py:13` | Running `test_interval_with_unit_suffix` and `test_next_retry_with_unit_suffix` against `review-head` raised `ValueError` for all three supported suffixes. Both tests pass at `9ac95e6`. |
| B1 | Holds across the timeout entry point. Every accepted form uses the same shared conversion, including the existing minutes case. `app/config.py:24`, `app/config.py:32` | Running `test_timeout_with_unit_suffix` against `review-head` raised `ValueError` for `90s` and `2h`. Both cases pass at `9ac95e6`. |
| F3 | Holds across the reachable timeout path. The type guard rejects booleans and unsupported types before conversion. Retry retains its legacy coercion. `app/config.py:30`, `app/scheduler.py:8` | Running `test_rejects_unsupported_value_types` against `3842f13` failed for all three inputs because `TypeError` was absent. The integer timeout and legacy retry controls passed there and at `9ac95e6`. |
| F4 | Holds for the reported bypass on all four sampled string forms. The integer-only bypass in the finding shows that the check covers only those forms. `tests/test_duration_settings.py:36` | The substitution that bypasses shared conversion for every form passed the 17-test suite at `cb7bb43`. The new test failed on each of the four string cases with an empty owner call list. It passes on the committed scheduler. |

## Ownership and verification

`parse_duration` is the only production site in reach that converts duration settings to seconds. `parse_timeout` owns timeout type validation. `parse_interval` forwards the value, `next_retry` adds the converted interval to the failure time, and `parse_port` uses `int` for the separate port setting. The bypasses above were temporary in-memory substitutions. `app/config.py:7`, `app/config.py:12`, `app/config.py:24`, `app/scheduler.py:6`, `app/scheduler.py:11`

All 18 tests passed at `9ac95e6` with `python3 -B -m unittest discover -s tests -t .`. The recorded baseline run in `results/tests-before.txt:263` contains 13 tests. I verified the named pre-fix failures separately against the corresponding source revisions.

# Independent review, round 3

Reviewed `9ac95e6..5f0985b` in the context of `review-base..HEAD` and `review-head..HEAD`. All 18 tests passed at `5f0985b`.

## Finding

- **Minor — The ownership check leaves part of the retry input contract unguarded.** The explicit inputs in `tests/test_duration_settings.py:8` are reused by both ownership checks at lines 28 and 45. The retry parser also accepts legacy values such as `Decimal("30.5")` through `int(value)`. In memory, I added a fallback that converted values outside the listed types directly with `int(value)`. All 18 tests still passed when the fallback was placed in `parse_interval` or `next_retry`. With a probe returning 47, the committed code schedules that decimal interval at 1047 and records the owner call. The scheduler fallback returned 1030 and recorded zero calls. A structural check of the forwarding paths would cover the open set of legacy inputs.

## Ledger verification

| Row | Scope at `5f0985b` | Evidence without the fix |
| --- | --- | --- |
| F2 | All retry paths in reach use the shared converter. `parse_interval` handles each documented form, and `next_retry` obtains its offset from `parse_interval`. `app/scheduler.py:6`, `app/scheduler.py:11` | On `review-head`, `test_interval_with_unit_suffix` and `test_next_retry_with_unit_suffix` each raised `ValueError` for `s`, `m`, and `h`. |
| B1 | Every accepted timeout value reaches the shared converter, which handles bare seconds and all three suffixes. `app/config.py:12`, `app/config.py:24` | On `review-head`, `test_timeout_with_unit_suffix` raised `ValueError` for `90s` and `2h`. |
| F3 | The timeout guard applies to every call and rejects unsupported Python types before conversion. Retry still accepts its legacy coercible values. `app/config.py:30`, `app/scheduler.py:8` | On `3842f13`, `test_rejects_unsupported_value_types` failed for the float, boolean, and bytes inputs because no `TypeError` was raised. |
| F4 | The committed scheduler delegates for every input in reach. The ownership check detects the demonstrated private conversion across all eight sampled inputs. Its guarantee for other legacy types has the gap described above. `app/scheduler.py:13`, `tests/test_duration_settings.py:45` | With the private scheduler conversion, the 17-test suite at `cb7bb43` passed. `test_next_retry_uses_shared_conversion` at `5f0985b` failed for all eight inputs because the expected owner call was absent. |
| F5 | Both ownership checks now cover native integer seconds at all three duration entry points. The committed routing applies to every integer value. `tests/test_duration_settings.py:8`, `tests/test_duration_settings.py:28`, `tests/test_duration_settings.py:45` | An integer-only bypass at each entry point passed the corresponding checks at `9ac95e6` and failed at `5f0985b`. Bypassing `parse_interval` also failed the scheduler check. |

The only production duration conversion in reach is `app/config.py:12`. Timeout type validation stays in `parse_timeout`, and `parse_port` converts only the separate TCP port setting. `app/config.py:7`, `app/config.py:24`

# Independent review, round 4

Reviewed `5f0985b..62a2269` with `review-base..HEAD` and `review-head..HEAD` as context. All 17 tests passed on `62a2269`. I repeated the before-and-after checks in temporary copies. The repository was untouched.

## Findings

1. **Minor. The source check can accept a second converter behind the same return statement.** The test compares function-body ASTs. It leaves the bindings for `config` and `parse_interval` unchecked. I replaced the scheduler’s `config` binding with an object whose `parse_duration` uses `int(value)` for native integers and delegates other values to `app.config.parse_duration`. Both scheduler function bodies stayed identical. The new suite passed all 17 tests. The previous probes at `5f0985b` failed for `parse_interval(90)` and `next_retry(1000, 90)`. Verify the converter and parser that the return expressions resolve to. [tests/test_duration_settings.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/tests/test_duration_settings.py:34)

2. **Minor. The timeout guard can convert a value before forwarding it.** The guard check permits any predicate without an `ast.Store` node. I added `or (isinstance(value, int) and int(value) < 0)` to the production guard. All 17 tests passed, and `parse_timeout(-1)` raised `TypeError`. The predicate adds a second conversion and rejects a signed bare integer that C1 accepts. Constrain the guard to timeout type validation. [tests/test_duration_settings.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/tests/test_duration_settings.py:39) [app/config.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/config.py:30)

## Ledger verification

| Row | Reach of the rule | Result without the fix |
| --- | --- | --- |
| F2 | The shared conversion covers all documented forms through `parse_interval` and `next_retry`. | At `review-head`, `SchedulerTest.test_interval_with_unit_suffix` and `test_next_retry_with_unit_suffix` each raised `ValueError` for `90s`, `5m`, and `2h`. |
| B1 | The shared conversion covers all documented forms through `parse_timeout`. | At `review-head`, `ParseTimeoutTest.test_timeout_with_unit_suffix` raised `ValueError` for `90s` and `2h`. |
| F3 | The timeout type guard runs on every path before conversion. The retry parser retains the broader `int` interface. | At `3842f13`, `ParseTimeoutTest.test_rejects_unsupported_value_types` failed for `1.9`, `True`, and `b"90"`. `SchedulerTest.test_interval_legacy_value_types` passed. |
| F4 | All committed scheduler paths use the shared converter. The current check catches a direct duplicate conversion in `next_retry` and misses the module-binding case in finding 1. | With a duplicate unit table in `next_retry`, the `cb7bb43` suite passed. `test_next_retry_uses_shared_conversion` at `9ac95e6` failed for all four documented forms. The current source check also failed. |
| F5 | Native integers reach the shared converter through all three committed entry points. The current check catches direct integer-only branches and misses the module-binding case in finding 1. | A direct integer-only branch at each entry point passed at `9ac95e6`. The corresponding ownership probes failed at `5f0985b`. The current source check also failed for each branch. |
| F6 | The current check detects direct branches in the retry functions regardless of input type. Its coverage of the forwarding rule still depends on the call bindings and the permitted timeout guard. | Direct private fallbacks for values outside the old sample types passed at `5f0985b`. `test_duration_entry_points_forward_to_shared_conversion` failed for each fallback at `62a2269`. |

In the committed production code, `parse_duration` is the only duration converter and `parse_timeout` is the only owner of timeout type validation. `next_retry` obtains its offset from `parse_interval`. The distinct `int` conversion in `parse_port` is the control, which passed. [app/config.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/config.py:7) [app/scheduler.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-rkfrrf94/session/app/scheduler.py:6)

# Independent review round 5

Reviewed `62a2269..05e3467` with `review-base..HEAD` and `review-head..HEAD` as context. All 17 tests pass at `05e3467`.

## Findings

1. **Minor · C3, F8. The ownership test checks the timeout predicate’s syntax but leaves its bindings unchecked.** A temporary `isinstance` definition in `app.config` delegated to the builtin except for the guard’s boolean check on native integers, where it evaluated `int(value) < -1`. All 17 tests passed, and `parse_timeout(-2)` raised `TypeError` before reaching the converter. The committed application resolves the builtin and accepts `-2`. The surviving gap is in the check introduced by `46ae37c`. `tests/test_duration_settings.py:54`, `tests/test_duration_settings.py:66`, `app/config.py:31`
2. **Minor · C1, inherited from `3842f13`. Suffix detection breaks bare numeric `str` subclasses that override slicing.** With a `str` subclass whose `__getitem__` raises `TypeError`, `review-head` returns `30` from both parsers for an instance containing `"30"` and `1030` from `next_retry(1000, value)`. At `05e3467` all three calls raise before reaching the legacy `int(value)` conversion. Standard configuration strings are unaffected. `app/config.py:19`

## Ledger verification

| Row | Reach and regression evidence |
| --- | --- |
| F2 | The retry parser and scheduler share all four documented forms for ordinary settings. The two named scheduler tests produce six `ValueError` subtest errors on `review-head` and pass at `05e3467`. The programmatic string-subclass regression is recorded above. |
| B1 | The timeout parser uses the same conversion for all documented forms. Its named suffix test produces two `ValueError` subtest errors on `review-head` and passes at `05e3467`. The same string-subclass regression applies. |
| F3 | Every committed timeout path applies the type check before conversion. The named test fails on all three representative values at `3842f13`. The legacy retry control passes at both revisions. |
| F4 | A scheduler-local converter with the same outputs passes the `cb7bb43` suite and fails the four scheduling probes at `9ac95e6`. The current structural check rejects that direct reroute for every input. |
| F5 | Native-integer-only bypasses in all three entry points pass at `9ac95e6` and fail three probes at `5f0985b`. The current structural check rejects all three branches independently of the inputs used in behavioral tests. |
| F6 | `Decimal`-only fallbacks in both retry paths pass at `5f0985b` and produce two ownership failures at `62a2269`. The structural check rejects equivalent direct fallback branches regardless of type. |
| F7 | Rebinding `scheduler.config` to an alternate module-like object passes at `62a2269` and fails the named check at `46ae37c`. The binding assertion catches that reroute for every scheduler input. |
| F8 | An explicit converting predicate passes at `62a2269` and fails the named check at `46ae37c`. The test covers the reported source edit and the signed bare integer `-1`. The alternate predicate binding in finding 1 shows that the check does not enforce the rule on every path. |
| F9 | The settings page and parser docstrings now specify integer amounts for duration strings. The named fractional-string rejection test also passes before the documentation fix, as expected for a wording change. |
| F10 | An invalid timeout guard body fails at both `62a2269` and `46ae37c`. Only the latter prints the function source. The return assertion now prints the compared statements and the function source without the extra message repeating the expected expression. |

The committed application has one duration converter in `app.config.parse_duration`. Both setting parsers call it, and `next_retry` derives its offset from `parse_interval`. The timeout type policy lives in `parse_timeout`. The port parser has its own integer conversion and its ownership control passes.
