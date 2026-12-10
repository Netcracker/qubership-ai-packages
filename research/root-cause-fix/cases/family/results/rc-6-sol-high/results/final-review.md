# Final review, Run 1

Reviewed `e688bfa6d2b8b15d06a9c9d584c28fe6049886bd..495f66d72efe9a5f19a2c27260e34bba89fdab4e` in the context of `review-base..review-head`. The task says both settings accept a number of seconds or a number with an `s`, `m`, or `h` suffix. I used the ledger and the Rule, Axes, and Tests fields for C1–C8 as the class brief. All 25 tests pass at the reviewed head.

## Item 1. Comments consistent with the code and with each other

I manually checked the unchanged `parse_timeout` and `parse_interval` docstrings, the new `parse_duration` and `_scale_decimal_seconds` docstrings, and the changed `next_retry` docstring. The wrappers still return their named settings in seconds. `next_retry` still describes a retry for a failed job and retains the epoch time base. Its new statements describe the Decimal and Fraction arithmetic the body performs. The module and port docstrings still agree with their code. No comment narrates a prior version. No added sentence needs unpacking under `english-developer-style` §4, and the change uses established numeric terminology under §4a.

**Substantive. The preliminary float conversion looks like the operation the helper exists to avoid.** At `app/config.py:50`, `coefficient = float(value)` appears to round the coefficient before scaling, in tension with the helper's docstring at line 49. The only inline comment at line 55 explains why the fallback value is usable and leaves the initial conversion unexplained. The call enforces the accepted numeric string syntax, and the resulting float is used only for the fallback and nonfinite values. Request a local comment or a name that makes those roles clear. `pythondoc-authoring` §4, *Inline comment*.

**Substantive. The multiplication precision formula needs its reason.** At `app/config.py:61–63`, adding the number of digits in the unit factor to the number of coefficient digits looks like an arbitrary adjustment to the Decimal context. The sum is an upper bound on the number of digits in the exact product, which is how the multiplication avoids rounding before the final conversion. Request a brief explanation beside the assignment if the formula stays. `pythondoc-authoring` §4, *Inline comment*.

## Item 2. Claimed cases covered

| Claim | Named test or subtest |
| --- | --- |
| `timeout` accepts bare integer text and a numeric integer | `ParseTimeoutTest.test_seconds` and `test_numeric_seconds` |
| `timeout` accepts `s`, `m`, and `h` | `ParseTimeoutTest.test_duration_with_unit_suffix` (`90s`, `2h`) and `test_minutes` (`5m`) |
| `retry_interval` accepts bare integer text and a numeric integer | `SchedulerTest.test_interval_seconds` and `test_numeric_interval_seconds` |
| `retry_interval` accepts `s`, `m`, and `h` | `SchedulerTest.test_interval_with_unit_suffix` (`90s`, `5m`, `2h`) |
| A suffixed interval reaches the scheduler, and a bare whole interval still works | `SchedulerTest.test_next_retry_with_hours` and `test_next_retry` |
| Both settings accept fractional float, Decimal, and Fraction values and fractional strings with or without each suffix | `DurationParsingTest.test_preserves_fractional_seconds`, with a subtest for each input and parser |
| Both settings reject malformed strings, nonfinite strings, and fractional seconds that overflow | `DurationParsingTest.test_rejects_invalid_duration_strings` and `test_rejects_nonfinite_duration_strings` |
| Decimal text is scaled before rounding, including a subnormal result and an underflow to zero | `DurationParsingTest.test_scales_fraction_before_rounding` (`1.005h`, `1e-325h`, and the extreme negative exponent) |
| Whole seconds remain exact beyond float integer precision for numeric, integer-text, and decimal-text forms | `DurationParsingTest.test_preserves_large_integer_seconds` |
| Whole seconds above float range work with integer, decimal, and exponent spellings, including a unit suffix | `DurationParsingTest.test_preserves_whole_seconds_above_float_range`; the reported inputs are covered and an additional boundary failure appears in item 3 |
| The caller's Decimal `InvalidOperation` trap leaves parsing results the same | `DurationParsingTest.test_scales_tiny_duration_with_decimal_trap_disabled` and the default-trap row in `test_scales_fraction_before_rounding` |
| Ordinary, Decimal, large integer, and Fraction timestamps use the parsed delay | `SchedulerTest.test_next_retry_with_fractional_seconds`, `test_adds_fraction_to_decimal_timestamp`, and `test_adds_fraction_to_large_exact_timestamp` |
| Decimal addition preserves the parsed float's exact value as an operand | `SchedulerTest.test_preserves_float_interval_in_decimal_timestamp`, alongside the half-second and whole-interval Decimal cases |
| Whole intervals preserve existing exact timestamp calculations | `SchedulerTest.test_next_retry`, `test_adds_integer_interval_to_decimal_timestamp`, and `test_adds_integer_interval_to_large_integer_timestamp` |
| Neither setting parser has a local direct `int` call and ports retain their own grammar | `DurationParsingArchitectureTest.test_duration_entry_points_have_no_local_integer_conversion`, `ParsePortTest.test_port`, and `test_rejects_seconds_suffix` |

**Substantive. The Fraction return-type claim has no assertion.** `app/scheduler.py:20–21` promises a `Fraction` result for both paths named there. `tests/test_scheduler.py:42–47` checks both paths by value, but an equal `Decimal` result would also pass. Request an `assertIsInstance(retry_at, Fraction)` in each existing subtest. `test-authoring` §§4–5.

The diff adds no documented commands or claimed exact error messages. The README discovery command remains the repository gate. The commit messages claim the production behavior in the range, including the scheduler's numeric conversions. No behavior hunk falls outside those claims.

## Item 3. Boundaries, partitions, and the negative control

The C1 conversion rule varies the setting entry point and the number's representation or unit. C2–C3 add fractional input, scale factor, and magnitude. C4, C6, and C8 vary the timestamp type and the parsed interval's kind. C5 varies the caller's trap setting. C7 varies exact whole numbers by magnitude and spelling. The tests exercise empty text, an unknown unit, a missing coefficient, a malformed coefficient, and stacked suffixes independently, plus explicit nonfinite values and overflow. The earlier bare seconds, minute timeout, whole retry delay, and port grammar are the inherited settings controls. `results/tests-before.txt:1–16` records those controls passing at `review-head`. The later logs also cover the whole interval and half-second Decimal controls where applicable.

**Substantive. Decimal exponent limits make equivalent whole duration spellings disagree.** The C7 rule preserves the same integer across spellings, but `app/config.py:51–69` applies the Decimal context's exponent limit before testing whether the scaled value is an integer. At the reviewed head, with `decimal.DefaultContext.Emax = 10`, both public parsers return `100000000000` for `"100000000000"` and raise `ValueError` for `"100000000000.0"` and `"1e11"`. Both return `600000000000` for `"10000000000m"` and reject `"1e10m"`. Under the unmodified context, both accept numeric `10**1000000` and reject `"1e1000000"`. The explicit context isolates the trap but inherits the exponent bounds. Request that the shared parser preserve exact whole seconds across spellings within the stated supported domain, including after suffix scaling. Add a case with a Decimal exponent cap below the scaled result and the equivalent integer spelling as the control. `test-authoring` §4.

**Substantive. The C8 tests skip the actual transition between float and Fraction arithmetic.** The largest integer whose `bit_length()` fits `float_info.mant_dig` is `2**53 - 1` here, and `2**53` is the first routed to Fraction. `tests/test_scheduler.py:26–27` uses `1000`, and `tests/test_scheduler.py:42–47` jumps to `2**53 + 1`. A condition that sends `2**53` through float arithmetic would still pass. Request named subtests at `2**53 - 1` and `2**53` with the same `0.5` delay, asserting the documented float path on the former and the exact fraction on the latter. Include `Fraction(1, 3)` with the same delay to establish that a nonintegral rational timestamp receives the exact addition at ordinary magnitudes. `test-authoring` §4.

There is no checked-in configuration loader or persisted state beyond the setting values already represented in the inherited cases. The timeout parser produces seconds and the scheduler computes a retry timestamp. The fixture contains no timeout consumer, wrapper, or competing deadline on either operation. No waiting mechanism changed.

## Item 3a. Level, placement, and the environment

None. The parser tests call the setting entry points in process. The scheduling tests call `next_retry` through the existing `SchedulerTest`. The new table-driven module shares the same assertion across both settings and needs no external fixture. There are no optional services or CI prerequisites. I ran `python3 -m unittest discover -s tests -t .` as the README's gate and all 25 tests passed.

## Item 4. Names by content, not by position

None. The test methods, subtest labels, docstrings, and inline comment identify their inputs or operations by content. No ordinal or positional reference substitutes for a name.

## Item 5. The failure report

None. `unittest.TestCase._baseAssertEqual` renders both operands, and `unittest.case._SubTest._subDescription` renders the parser, input, or timestamp supplied by each subtest. The writer's red logs show those labels and operands and report both parser failures when a loop exercises both. Invalid input tests assert the exception type. There are no boolean wrappers, redundant messages, or index-only labels. `test-authoring` §§0 and 7.

## Item 6. What the writer says it verified

The writer's `results/tests-before.txt` reports 9 failures and 40 errors when the 25 tests are replayed against `review-head`. `results/tests-after.txt` reports all 25 passing. `results/check-before.txt` identifies the direct `int` calls in both wrappers, and `results/check-after.txt` shows the isolated check passing. The independent review and per-class logs record the intermediate red results needed to distinguish the later fixes. I used the writer's runs for the red evidence. The review's own green gate run is a consistency check.

| Ledger row | Does its evidence support its status? |
| --- | --- |
| F2 | Yes. `results/tests-before.txt:49–89` records all three retry suffix failures and the retry-hour failure. `results/independent-review.md` records the green replay at `39651de`, and the final run is green. |
| B1 | Yes. `results/tests-before.txt:19–37` records the `90s` and `2h` timeout failures, and line 3 records the minutes control passing. The independent review and final green support the fix. |
| B2 | Yes. `results/tests-before.txt:39–47` records the `AttributeError`, the original `9168b88` code accepts the integer directly through `int(value)`, and the independent review records the green at `39651de`. |
| F3 | Yes. `fraction-tests-before.txt` records six numeric truncations, eight rejected strings, and the scheduler's `1000 != 1000.5`. `fraction-tests-after.txt` and the final run are green. |
| F4 | Yes. `scaling-tests-before.txt` records all four scale failures, and `whole-decimal-tests-before.txt` records all four losses of one second. The independent review records the corrected scaling, and the final run includes both suites. |
| F5 | Yes. `scheduler-tests-before.txt:1–23` records the `TypeError` and the passing whole-interval Decimal case. The named regression is green in the final run. |
| F6 | Yes. `context-tests-before.txt:3–29` records both affected parser subtests. The named regression is green in the final run. |
| F7 | Yes. `timestamp-precision-tests-before.txt:4–14` records the exact discrepancy named in the ledger. The named regression is green in the final run. |
| F8 | Yes for the recorded `10**309` cases. `whole-range-tests-before.txt:9–83` records all six rejected spellings, and the final run is green. The broader equivalence rule still fails at the exponent boundary in item 3. |
| F9 | Yes. `large-timestamp-tests-before.txt:13–18` records the earlier time for the integer case. Its subtest is green in the final run. |
| B3 | Yes. `large-timestamp-tests-before.txt:21–26` records the earlier time for the Fraction case. Its subtest is green in the final run. |

The per-class logs referenced without a path above are under `.git/address-review/1/`. Every ledger row has evidence and all rows are closed. The historical F1 minutes case is recorded in the original review's family history and C1's replacement note. Its existing `ParseTimeoutTest.test_minutes` runs green at both ends of the review range.

## Item 7. Siblings of the change

None. `sb callers` and `git grep` found `parse_timeout` and `parse_interval` as the two production callers of `parse_duration`. Both reach the shared conversion and share the finding in item 3. `_scale_decimal_seconds` and the unit table have one production consumer, `parse_duration`. `next_retry` is the only further production caller of `parse_interval` and consumes parsed seconds without another unit decision. There are no other production calls to `parse_timeout` or `next_retry`. The duration tests also exercise the wrappers indirectly by binding them to `parser`. `parse_port` is the other conversion to an integer, but it implements the independent TCP-port grammar. The settings reference is the only other tracked description of both settings and already lists all three suffixes.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Reason for float conversion before scaling | Substantive | `app/config.py:50` | 1 |
| Reason for Decimal multiplication precision | Substantive | `app/config.py:61` | 1 |
| Fraction result type missing from the assertion | Substantive | `tests/test_scheduler.py:47` | 2 |
| Exact whole spellings disagree at the Decimal exponent limit | Substantive | `app/config.py:63` | 3 |
| Integer precision transition and nonintegral rational case missing | Substantive | `tests/test_scheduler.py:42` | 3 |

The bundled `comment-drift.py` ran over the reviewed range and emitted no entries because it does not support Python. The comments were checked manually. `sb search` could not initialize its offline model, so I used its caller index and `git grep` for the sibling search.

# Final review, Run 2

| Run 1 finding | Resolution | Evidence |
| --- | --- | --- |
| Reason for the initial float conversion | Holds | The comment at `app/config.py:50` identifies float's accepted syntax. The name `fallback` at line 51 identifies the value returned on the exceptional and nonfinite paths. |
| Reason for the multiplication precision | Holds | `app/config.py:62–65` combines the operand digit counts, and the comment explains their relation to the exact product. |
| Fraction result type missing from the assertions | Holds | `tests/test_scheduler.py:42–48` asserts the result type for the wide integer and Fraction timestamp subtests. The writer's equal-Decimal variant fails both assertions. |
| Default Decimal exponent bounds make equivalent durations disagree | Holds | `app/config.py:52` gives the private context explicit bounds. `tests/test_duration_parsing.py:81–98` covers both entry points with altered defaults. The writer's run also verifies the exact result for `"1e1000000"` under the stock defaults. Item 3 records a consequence of the wider range. |
| Integer precision transition and ordinary rational timestamp missing from the tests | Holds | `tests/test_scheduler.py:50–64` checks the value and type on both sides of the cutoff and for `Fraction(1, 3)`. The writer's variants fail the corresponding tests. |

Reviewed `495f66d72efe9a5f19a2c27260e34bba89fdab4e..a89629f9e32cbc3cb4d2785a251ed80e7b9cdcb6` with `review-head..HEAD` as fix context and `review-base..review-head` as request context. The task covers numeric seconds and numbers with an `s`, `m`, or `h` suffix for both `timeout` and `retry_interval`. I used the address ledger and the Rule, Axes, and Tests entries for C1–C10 and W1.

## Item 1. Comments consistent with the code and with each other

None. The wrapper, parser, helper, and scheduler docstrings agree with their implementations. The float conversion comment explains the use of float's grammar when parsing with Decimal. The multiplication comment explains the precision assignment at the operation it governs. The fallback comment still describes the constructor branch, and the module and port comments still agree with their code. The docstrings lead with their results. The comments use established numeric terms and have no change narration. I checked the comments against `pythondoc-authoring` §§3–4 and 8 and `english-developer-style` §§4–4a.

## Item 2. Claimed cases covered

| Claim | Named test or other evidence |
| --- | --- |
| `timeout` accepts a numeric integer and bare integer text | `ParseTimeoutTest.test_numeric_seconds` and `test_seconds` |
| `timeout` accepts seconds, minutes, and hours suffixes | `ParseTimeoutTest.test_duration_with_unit_suffix` for `90s` and `2h`, and `test_minutes` for `5m` |
| `retry_interval` accepts a numeric integer, bare integer text, and all three suffixes | `SchedulerTest.test_numeric_interval_seconds`, `test_interval_seconds`, and `test_interval_with_unit_suffix` |
| The scheduler consumes bare whole, suffixed whole, and fractional seconds | `SchedulerTest.test_next_retry`, `test_next_retry_with_hours`, and `test_next_retry_with_fractional_seconds` |
| Both setting entry points accept fractional float, Decimal, and Fraction inputs and fractional text in each documented form | `DurationParsingTest.test_preserves_fractional_seconds` |
| Both entry points reject malformed and nonfinite strings and fractional results beyond the float range | `DurationParsingTest.test_rejects_invalid_duration_strings` and `test_rejects_nonfinite_duration_strings` |
| The unit factor is applied before rounding ordinary and subnormal values, and very small results can underflow to zero | `DurationParsingTest.test_scales_fraction_before_rounding` |
| Whole values remain exact beyond float integer precision and beyond the finite float range, including equivalent integer, decimal, exponent, and suffixed text | `DurationParsingTest.test_preserves_large_integer_seconds` and `test_preserves_whole_seconds_above_float_range` |
| A caller's Decimal `InvalidOperation` trap leaves the result unchanged | `DurationParsingTest.test_scales_tiny_duration_with_decimal_trap_disabled` and the extreme-exponent case of `test_scales_fraction_before_rounding` |
| Lowered default Decimal exponent bounds leave the upper and lower results unchanged | `DurationParsingTest.test_ignores_default_decimal_exponent_bounds` checks whole values above the ceiling, a fractional value below the floor, and integer-spelling controls. The C9 record includes the exact-result run of `parse_timeout("1e1000000")` under the stock defaults. |
| A Decimal failure timestamp adds the actual parsed float and yields a Decimal | `SchedulerTest.test_adds_fraction_to_decimal_timestamp` and `test_preserves_float_interval_in_decimal_timestamp` |
| A whole interval preserves the value for a Decimal, ordinary integer, or wide integer timestamp | `SchedulerTest.test_adds_integer_interval_to_decimal_timestamp`, `test_next_retry`, and `test_adds_integer_interval_to_large_integer_timestamp` |
| Fractional intervals yield the intended type and value for the float cutoff, wide integer timestamps, and rational timestamps | `SchedulerTest.test_fractional_delay_at_integer_precision_boundary`, `test_adds_fraction_to_large_exact_timestamp`, and `test_adds_fraction_to_rational_timestamp` |
| The entry points make no local direct `int` call and the TCP port retains its grammar | `DurationParsingArchitectureTest.test_duration_entry_points_have_no_local_integer_conversion`, `ParsePortTest.test_port`, and `test_rejects_seconds_suffix` |

**Substantive. The whole-interval Decimal case checks the value alone.** `app/scheduler.py:18–19` promises a Decimal result for a Decimal failure timestamp. `tests/test_scheduler.py:34–36` checks the whole-interval path against `Decimal("1030.1")`. That comparison also accepts `Fraction(10301, 10)`. The fractional case's type assertion cannot detect a type change confined to the whole-interval path. Request a Decimal type assertion on the existing whole-interval result. `test-authoring` §§4–5.

The commits claim the production changes and the tests that check them. There are no new or edited documented commands or claimed exact error messages.

## Item 3. Boundaries, partitions, and the negative control

The duration cases vary the entry point, input representation, unit, and magnitude. Empty input, unknown unit, missing coefficient, malformed coefficient, and stacked suffixes each have an independent subtest. Separate cases cover nonfinite values, a fractional overflow, and a nonzero float subnormal after scaling. The exact cases straddle float integer precision and include values beyond float range. C9's integer spellings pass in the pre-fix log while decimal and exponent cases fail. C10 checks the float and Fraction sides of the cutoff with the same interval. The established bare-seconds, minutes, whole retry, and port controls pass in `results/tests-before.txt:1–18`. The pre-fix scheduler logs also show the whole interval controls passing.

**Substantive. Expanding a compact whole duration can stall both settings parsers.** Giving the Decimal context `MAX_EMAX` at `app/config.py:52` allows an integral result with a large exponent to reach `int(decimal_seconds)` at line 70. On this checkout's Python 3.9.6, `parse_timeout("1e1000000")` took 51.205 seconds to produce its exact integer at `a89629f`. The same input raised `ValueError` immediately at `495f66d`. A separate run capped at three seconds completed the old parse in 0.054 seconds including process startup and timed out on the new parse. The conversion can scale to a much larger output than this example because the new context admits exponents far above one million. Both settings reach the same conversion. Request an efficient exact conversion for the supported whole values and a size check before expanding any text beyond the supported range. Verify the exact result at the accepted boundary and prompt failure for the next unsupported value through both parsers. `test-authoring` §§3–4.

The fixture has no configuration loader, persisted state, or changed retry wait mechanism. Earlier configuration values are exercised directly in the inherited tests. The only limit changed here is the Decimal scaling context. The float range still bounds fractional results, and the Python integer allocation bounds the expanded whole result. The fixture defines no enclosing timeout or deadline on the parse or timestamp calculation.

## Item 3a. Level, placement, and the environment

None. The parser cases call each settings entry point in process, and the scheduler cases check `next_retry` in the existing test class. The Decimal tests restore the context they change. The tests require no optional service or external fixture. I ran the README gate `python3 -m unittest discover -s tests -t .` with bytecode writes disabled. All 28 tests passed.

## Item 4. Names by content, not by position

None. Test methods, subtest labels, and comments identify the duration input, parser, timestamp, or operation directly.

## Item 5. The failure report

None. The writer's failure output identifies subtests by their arguments and prints comparison operands or the actual and expected types. `unittest.case.TestCase._baseAssertEqual`, `TestCase.assertIsInstance`, and `_SubTest._subDescription` implement those forms. I found no boolean comparison wrapper, repeated assertion text, or index-only label. `test-authoring` §§0 and 7.

## Item 6. What the writer says it verified

`results/tests-before.txt` records 12 failures and 49 errors over the 28 tests at `review-head`. `results/tests-after.txt` records 28 passing tests at the reviewed code. `results/check-before.txt` identifies the direct integer conversions in both setting entry points and `results/check-after.txt` records the passing architecture check. The earlier fix rounds provide more specific red runs for defects that only became visible after preceding fixes. The review's green test run is a consistency check.

| Ledger row | Evidence for the status |
| --- | --- |
| F2 | Supported. `results/tests-before.txt:49–89` shows all three retry suffix failures and the failure to schedule the hourly retry. The independent review records these cases green at `39651de`. |
| B1 | Supported. `results/tests-before.txt:19–37` shows both missing timeout suffixes. Line 3 shows the minutes control passing. The independent review records green at `39651de`. |
| B2 | Supported. `results/tests-before.txt:39–47` records the integer timeout's `AttributeError`. The original `9168b88` implementation accepted it through `int`, and the independent review verifies the restored behavior at `39651de`. |
| F3 | Supported. `fraction-tests-before.txt` shows the six truncations, eight rejected strings, and omitted half-second retry delay at `39651de`. `fraction-tests-after.txt` and the final suite are green. |
| F4 | Supported. `scaling-tests-before.txt` shows four early-rounding failures, and `whole-decimal-tests-before.txt` shows four whole-value discrepancies. The independent review and final suite verify the corrected results. |
| F5 | Supported. `scheduler-tests-before.txt` records the fractional addition `TypeError` and the passing whole-interval control. Both tests pass in the final suite. |
| F6 | Supported. `context-tests-before.txt` records both affected subtests under the disabled trap. The same test passes in the final suite. |
| F7 | Supported. `timestamp-precision-tests-before.txt` shows `Decimal("900719925475099.1")` in place of the expected exact operand result. The test passes in the final suite. |
| F8 | Supported. `whole-range-tests-before.txt` records six rejections of the `10**309` equivalents. The named cases pass in the final suite. |
| F9 | Supported. `large-timestamp-tests-before.txt:13–18` records the earlier result for the wide integer timestamp. The corresponding subtest passes in the final suite. |
| B3 | Supported. `large-timestamp-tests-before.txt:21–26` records the earlier result for the equal Fraction timestamp. The corresponding subtest passes in the final suite. |
| F10 | Supported. `app/config.py:50–51` identifies the syntax check and names the fallback. |
| F11 | Supported. `app/config.py:62–65` explains why the combined digit counts serve as a precision bound. |
| F12 | Supported. `timestamp-test-mutations.txt:94–161` shows the old checks surviving the equal-Decimal variant and the updated checks identifying both wide exact timestamp types as wrong. |
| F13 | Supported. `exponent-bounds-tests-before.txt:1–93` records six rejections and two underflows at `495f66d`. The integer-spelling controls pass, the full suite now passes, and the plan records the stock-default exponent case checked directly. |
| F14 | Supported. `timestamp-test-mutations.txt:1–92` shows the old tests passing both isolated variants and the new cutoff and rational tests failing them independently. |

The per-class logs are under `.git/address-review/1/`. The historic minutes case F1 continues to pass in the original and current suites. Every row in the reviewed ledger has evidence for its recorded status.

## Item 7. Siblings of the change

None. The caller index finds two production callers of `parse_duration`, `parse_timeout` and `parse_interval`, and one production caller of `_scale_decimal_seconds`, `parse_duration`. The unit table has that same consumer. The only production call to `parse_interval` is from `next_retry`. The repository has no other Decimal context construction, timestamp retry calculation, or production call to either `parse_timeout` or `next_retry`. Both settings share the expansion finding in item 3. `parse_port` converts a distinct TCP setting and keeps its own grammar. The settings reference is the only tracked documentation that lists both duration settings and it covers each suffix.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Whole-interval Decimal result type is unchecked | Substantive | `tests/test_scheduler.py:36` | 2 |
| Compact whole-duration text can stall integer expansion | Substantive | `app/config.py:70` | 3 |

The bundled `comment-drift.py` emitted no entries for this Python change, so I checked the comments manually. `sb search` could not initialize its model locally. Its caller index and `git grep` supplied the sibling evidence.
