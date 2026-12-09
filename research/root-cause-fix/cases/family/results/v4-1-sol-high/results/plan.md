# Review fixes for fixture/family request 1

## C1. Convert duration settings to seconds

**Rule.** Both duration settings convert bare integer seconds and values with `s`, `m`, or `h` to seconds. Other suffixes and malformed values are rejected.

**Findings.** F2 and B1.

**Change.** Put the unit multipliers and the conversion in `app.config.parse_duration`. Keep `parse_timeout` and `parse_interval` as entry points that each pass the setting to this function, and keep `next_retry` using `parse_interval`. Use the existing `int` conversion for bare values and for the number before a suffix. Shape `removes_cause`.

**Layer.** `app.config.parse_duration` owns the conversion. Raw setting values already reach the two public parser functions, so a new type or schema would still need to convert those values at the entry points.

**Cousins.** Searched the tracked app, tests, and documentation for the setting names, the parser calls, and integer conversions. `parse_timeout` independently decides how to parse durations and rejects `s` and `h`. `next_retry` already uses `parse_interval` and inherits the rejected suffixes. `parse_port` uses `int` for a TCP port and is the control for the check. The search found no other consumers or conversions outside the changed files and their callers.

**Axes.** Parser (`timeout`, `retry_interval`) by form (bare, `s`, `m`, `h`). Observe these forms through `next_retry` as well. Invalid forms include empty input, a missing or invalid amount, and unknown, uppercase, or compound suffixes. The existing integer conversion supplies the number semantics, including signed values, zero, and bare integers passed by callers.

**Tests.** Preserve `ParseTimeoutTest.test_seconds`, `ParseTimeoutTest.test_minutes`, `SchedulerTest.test_interval_seconds`, and `SchedulerTest.test_next_retry`. Add `ParseTimeoutTest.test_timeout_with_unit_suffix`, `SchedulerTest.test_interval_with_unit_suffix`, and `SchedulerTest.test_next_retry_with_unit_suffix` for the remaining combinations. `DurationSettingsTest` covers invalid values and signed and zero amounts across both parsers, and `SchedulerTest.test_interval_integer_seconds` covers existing integer callers.

**Boundary.** `2d` is rejected by both parsers, and the separate `port` setting still rejects `90s`. The port check will also confirm that `parse_port("90")` uses its own conversion.

**Check.** `DurationOwnershipTest` substitutes a probe for the owner and verifies that both setting parsers forward each documented form unchanged and return the owner's result. Parsing a bare port is the control. Run it with `python3 -m unittest -v tests.test_duration_settings.DurationOwnershipTest`. It covers C1 and runs through normal test discovery.

**Replaces.** `cd3142343da1fbbbd9b8a138394f4862b3cda07c` added a `value.endswith("m")` branch and a minute multiplier to `parse_timeout` for review F1. Replace both with the common conversion and retain `ParseTimeoutTest.test_minutes` with the same input and result.

**Baseline.** `python3 -m unittest discover -s tests -t .` passed all five existing tests at `review-head`.

**Results.** Commit `3842f13` fixes both parser sites and the `next_retry` path. On `review-head`, the ownership check flagged both parsers for all four forms and the port control passed. The behavioral tests reported `ValueError` for the missing suffixes on `parse_timeout`, `parse_interval`, and `next_retry`. The invalid-value and port controls passed. With the first fix, the ownership check and all 14 tests passed. The raw before-and-after runs in `results/` use the full set of tests from this review, including C2 and C3.

## C2. Validate the value type at the timeout entry point

**Rule.** The timeout setting takes Python integers or duration strings. A float, boolean, or other non-string value that `int` can coerce does not silently become a timeout.

**Findings.** F3.

**Change.** Validate the type at `parse_timeout` before it invokes the shared conversion. Reject unsupported types with `TypeError`. Shape `removes_cause`.

**Layer.** `app.config.parse_timeout` owns which value types callers may pass for the timeout. `parse_duration` still owns the conversion to seconds. Retry scheduling has a pre-existing `int(value)` interface that accepts a broader set of Python types.

**Cousins.** Searched all call sites of `parse_timeout`, `parse_interval`, `next_retry`, and `parse_duration`, and the setting docs. The other duration entry point is `parse_interval`, which already accepted Python values convertible by `int` at `review-head`. Port parsing has its own contract. No other timeout entry point was found.

**Axes.** Duration text, Python integers, and unsupported Python values. Unsupported `int`-convertible values include a float, a boolean, and bytes containing numeric text.

**Tests.** `ParseTimeoutTest.test_rejects_unsupported_value_types` covers the unsupported values. `test_integer_seconds` covers a Python integer. The previous string tests cover bare seconds and the three suffixes. `SchedulerTest.test_interval_legacy_value_types` covers the corresponding accepted values in the retry parser.

**Boundary.** Timeout strings still reach the duration parser, including `5m`. An interval value of `30.5` still behaves as it did at `review-head` and yields `30`.

**Results.** At `3842f13`, the new type test reported `TypeError not raised` for `1.9`, `True`, and `b"90"`. The Python integer timeout and legacy retry controls passed. At `cb7bb43` all 17 tests passed. The retry and port parsers did not require a type change.

## C3. Observe the shared conversion through retry scheduling

**Rule.** The ownership check detects a duration conversion that bypasses `app.config.parse_duration` at any duration entry point, including when computing a retry time.

**Findings.** F4.

**Change.** Add a check case for `next_retry` using the same conversion probe. Check the call and use an offset that distinguishes the probe result from every real conversion. Shape `removes_cause`.

**Layer.** `DurationOwnershipTest` owns this check. Testing numerical outputs alone cannot distinguish two conversions that produce the same results.

**Cousins.** Searched the production callers and the ownership test for `parse_duration`, `parse_interval`, `parse_timeout`, and `next_retry`. The probe already exercises both parsers. `next_retry` is the only remaining duration consumer.

**Axes.** Bare seconds, `s`, `m`, and `h` through `next_retry`. At a fixed failure time the scheduler adds the value supplied by the conversion probe.

**Tests.** `DurationOwnershipTest.test_next_retry_uses_shared_conversion` runs through normal discovery. Verify it against a temporary scheduler that reproduces the numerical results using its own conversion, and against the committed scheduler.

**Boundary.** The probe continues to exclude the numeric port, and scheduling still passes when it calls the shared conversion indirectly through `parse_interval`.

**Results.** In a temporary Python process, replaced `next_retry` with a function that adds seconds using its own unit table. All 17 tests at `cb7bb43` passed. With the new ownership case, the same substitution failed for `90`, `90s`, `5m`, and `2h`, with `[]` instead of the expected owner call. At `9ac95e6` all three ownership checks and all 18 tests passed without the substitution. The final ownership check also flags the unfixed routing at `review-head`, as recorded in `results/check-before.txt` and `results/check-after.txt`.

### C3 follow-up after independent review round 2

**Findings.** F5. The defect is the same missing ownership coverage as F4, now across input types.

**Change.** Include a Python integer in all three ownership paths. For the retry parser and scheduler, check the legacy float, boolean, and bytes inputs as well. Check the type and value the owner receives as well as the result it supplies. Shape `removes_cause`.

**Layer.** `DurationOwnershipTest` still owns the check. The production routes already use `app.config.parse_duration` for every supported value type.

**Cousins.** The omission affects `parse_timeout`, `parse_interval`, and `next_retry`. The port control already tests its separate conversion.

**Axes and tests.** The two existing ownership test methods cover each supported input type for their respective entry points. Temporarily substitute a function that privately converts only Python integers to check that each path detects a narrower bypass.

**Boundary.** The port control still passes. Legacy retry values still convert through the shared parser, while timeout rejects those types before conversion.

**Results.** At `9ac95e6` all 18 tests passed with an integer-only bypass at each of the three entry points. With `5f0985b` the same substitutions failed the corresponding tests with `[]` instead of `[call(90)]`. Bypassing `parse_interval` also failed the `next_retry` case because `next_retry` uses it. The full suite passed all 18 tests with the committed code.

### C3 follow-up after independent review round 3

**Findings.** F6. The same ownership gap remains where a sampled input cannot represent every legacy caller.

**Change.** Replace the sampled conversion probes with a source check using Python's `ast` module. Each parser's return must forward the original value to the shared converter. Retry scheduling must derive its offset from `parse_interval`. Permit the timeout's raise-only validation before the forwarding call. Shape `removes_cause`.

**Layer.** `DurationOwnershipTest` verifies the three forwarding paths directly. It can enforce forwarding for the open set of supported value types without a second conversion or more input samples. Behavioral tests still verify the conversion results.

**Cousins.** The legacy value omission affects `parse_interval` and `next_retry`. The same structural check also covers `parse_timeout`, which has a narrower type contract.

**Axes and tests.** `DurationOwnershipTest.test_duration_entry_points_forward_to_shared_conversion` checks all three paths independent of input type. Run it on `review-head`, on the fixed code, and with temporary bypasses in each path, including branches for values accepted by `int` outside the prior sample list.

**Boundary.** Timeout may reject invalid values before forwarding. The unchanged port control is excluded from the forwarding rule and continues to pass.

**Replaces.** The original four string probes in `3842f13` and `9ac95e6` and the extra Python type probes in `5f0985b` are replaced by checks of the forwarding statements. Behavioral suffix tests, the legacy compatibility cases, and the port control continue to run.

**Results.** In a checkout of `5f0985b`, added a branch to each retry function that locally converts values outside the previous input types. The previous suite passed all 18 tests. The source check failed for both `parse_interval` and `next_retry`, and the port control passed. On `review-head` it reports the separate conversions in `parse_timeout` and `parse_interval` and accepts the existing forwarding in `next_retry`. All 17 tests pass with `62a2269`. The final before-and-after logs in `results/` use the source check.

### C3 follow-up after independent review round 4

**Findings.** F7 and F8.

**Change.** Verify the resolved owner or module binding for every forwarding statement, and require the timeout guard to use its type predicate. Add a signed bare integer to the duration behavior cases. Shape `removes_cause`.

**Layer.** `DurationOwnershipTest` verifies that the forwarding paths call the actual conversion owner. It allows the timeout type check, which runs before conversion.

**Cousins.** All three paths use a global name in a forwarding statement. Only `parse_timeout` has a validation predicate.

**Axes and tests.** Run the ownership check with an alternate scheduler `config` binding and with a timeout guard that converts and rejects negative integers. `DurationSettingsTest.test_signed_and_zero_durations` exercises a signed bare integer through both existing parsers.

**Boundary.** The checks permit rejection of a type outside the timeout contract and preserve the independent port conversion.

**Results.** A temporary scheduler `config` binding and a converting timeout guard passed all 17 tests from `62a2269`. With `46ae37c`, the source check reports the alternate binding at `parse_interval` and the extra predicate at `parse_timeout`. The guard now checks the documented types, and the behavioral case verifies that a signed bare integer is converted. The committed suite passed all 17 tests.

**Final review evidence.** F7 and F8 also resolve final-review run 1's item 2. The signed bare integer case resolves item 3. The same commit fixes the failure output in F10. The predicate comparison provides the function source with the differing expression, and the return comparison reports the source without restating the expected expression in the message.

### C3 follow-up after independent review round 5

**Findings.** F11.

**Change.** Verify that the timeout guard resolves the built-in type predicate and types. Shape `removes_cause`.

**Layer.** The source check verifies both the shape and the dependencies of the timeout predicate. The predicate has only `isinstance`, `bool`, `int`, and `str` as global or built-in dependencies.

**Cousins.** The retry paths have no validation predicate. Their conversion bindings are already checked. The port is a separate setting.

**Tests.** Use a temporary module binding that changes the predicate's result on a valid signed integer. Run the source check before and after extending the binding assertions.

**Boundary.** The guard can resolve the usual built-in names or import the same built-in objects. The port control remains independent.

**Results.** All 17 tests at `05e3467` accepted a temporary `isinstance` binding that rejects `-2`. In `98fbf86` the source check reports the replacement for the normal built-in. It passes with the original module. Independent review stopped after the fifth round as prescribed. Final review verifies the record for the follow-up.

## C4. State the duration string grammar

**Rule.** The settings page and parser docstrings describe integer amounts and the optional suffix for duration strings.

**Findings.** F9.

**Places.** `docs/settings.md` lists both duration settings and describes the allowed suffixes. `app.config.parse_duration` and `parse_timeout` describe the accepted input. The sibling docstrings on `parse_interval` and `next_retry` describe their results in seconds. Searching the type and setting names found no other descriptions of the grammar.

## C5. Read suffixes from the setting text

**Rule.** A string duration is interpreted from its text even if its `str` subclass overrides indexing and slicing. Bare text continues through the existing integer conversion.

**Findings.** F12.

**Change.** Use the base `str` representation for checking and removing a suffix. Shape `removes_cause`.

**Layer.** `app.config.parse_duration` owns suffix detection and conversion. Both settings reach this function and retry scheduling uses its result.

**Cousins.** Searched the callers and string operations in `app/`. Both public parsers and retry scheduling use the same slice indirectly. The port parser passes the value directly to `int`.

**Axes and tests.** `DurationSettingsTest.test_duration_strings_with_overridden_slicing` covers bare seconds and the three suffixes with a `str` subclass at both parsers and through retry scheduling. The existing standard strings cover the same forms. The malformed duration tests cover invalid strings.

**Boundary.** Bare numeric subclass text already works on `review-head`. It should still work after reading suffixes from the base text, and unsupported suffixes should still be rejected.

**Results.** At `98fbf86`, all twelve subtests raised `TypeError` when looking for a suffix. At `1c4f05d`, both parsers and the scheduler pass every form and the full suite passes all 18 tests. On `review-head` the bare subclass values still pass, and the suffix cases reproduce the original duration defects. The independent-review rounds ended at five. Final review verifies these follow-up results.

### C3 follow-up after final review run 2

**Findings.** F13.

**Change.** Require the timeout guard to raise the built-in `TypeError` with a literal string and verify that an unsupported value is rejected before its integer conversion can run. Shape `removes_cause`.

**Layer.** `DurationOwnershipTest` inspects the validation statement. `ParseTimeoutTest` verifies its observable exception.

**Tests.** Replace the rejection message with `parse_duration(value)` in a temporary copy. The old suite passes. The source check and `test_rejects_unsupported_value_before_conversion` should fail with that replacement.

**Boundary.** The check accepts edits to the literal message without allowing a conversion in the rejection path.

**Results.** At `1c4f05d`, all 18 tests passed with the temporary converting exception. At `45e8d3a`, the ownership check rejects that statement and the behavioral case reports the `ValueError` from calling `int` prematurely. All 19 tests pass with the committed rejection.

### C5 follow-up after final review run 2

**Findings.** F14 and F15.

**Change.** Extract stored text only for actual subclasses of `str`. Legacy retry inputs that only present a `str` class go through `int`. Exercise a genuine subclass with both slicing and `__str__` overrides. Shape `removes_cause`.

**Layer.** `app.config.parse_duration` chooses the conversion from the value's actual representation.

**Cousins.** Both duration parsers and retry scheduling consume this result. Port already uses `int` without string descriptor access.

**Tests.** The string subclass case exercises all four forms through all three entry points. The legacy retry tests exercise a `UserString` proxy via the parser and scheduler. Run the proxy cases on `review-head` and at `1c4f05d`. Replace base string extraction with `str(value)` in a temporary copy to verify coverage of the override.

**Boundary.** A genuine string subclass still uses its stored text, and a legacy proxy that `int` accepts remains usable for retry intervals.

**Results.** At `1c4f05d` both proxy subtests raise `TypeError` from the string descriptor. They pass at `review-head` and `7a23f54`. A temporary `str(value)` substitution passed the earlier suite and failed all twelve cases once the fixture overrode `__str__`. All 20 tests pass with `7a23f54`.

### C2 follow-up after final review run 3

**Findings.** F16.

**Change.** Use the actual runtime type when validating timeout. Match the predicate and its built-in names in the source check. Shape `removes_cause`.

**Layer.** `parse_timeout` owns the type policy. A Python value cannot become an integer or a string by advertising a different class.

**Tests.** `ParseTimeoutTest.test_rejects_values_with_a_reported_type` tests proxies that claim the `int` and `str` types and would otherwise convert successfully through `int`. The existing timeout tests exercise genuine integers, strings, and a genuine string subclass.

**Boundary.** The separate retry entry point keeps its legacy integer protocol, including the existing string proxy control.

**Results.** At `7a23f54`, neither object produced the expected `TypeError`. With `1a16669` both subtests passed, the source check verifies the bindings of `type` and `issubclass`, and the full suite passed all 21 tests.

### C5 follow-up after final review run 3

**Findings.** F17.

**Change.** Let retry parsing use the legacy `int` conversion if an apparent suffix has an invalid amount. Keep this decision in the shared parser, with retry explicitly enabling the fallback. Shape `removes_cause`.

**Layer.** `parse_duration` owns the suffix grammar and the order of conversion. A valid suffix takes precedence over a subclass's `int` conversion. Timeout still rejects an invalid suffixed amount.

**Tests.** `DurationSettingsTest.test_retry_uses_legacy_conversion_for_invalid_suffixed_text` and `test_retry_uses_valid_suffix_before_legacy_conversion` observe both retry paths. `test_timeout_rejects_invalid_suffixed_text` uses the same fixture, and the ordinary malformed text and suffix tests still run.

**Boundary.** A subclass's legacy conversion cannot replace the result for a supported suffix. A malformed string with no successful `int` conversion still raises.

**Results.** At `1a16669` `parse_interval` and `next_retry` both raised `ValueError` on the legacy subclass value `custom`. At `e8ccfc8` they return 30 and 1,030, as at `review-head`. The same subclass containing `2h` takes the valid suffix path. Timeout rejects the malformed suffix. All 24 tests pass, including the source check and its port control.

### C4 follow-up after final review run 4

**Rule.** The shared parser docstring describes which values always use integer conversion and the additional case enabled by the retry fallback flag.

**Findings.** F18.

**Places.** The conversion order belongs to `app.config.parse_duration`. The settings page and timeout docstring describe the standard string grammar. The scheduler docstrings describe their results and carry no copy of the conversion order.

### C5 control after final review run 4

**Findings.** F19.

**Change.** Add a bare subclass case whose `__int__` result differs from the integer in its text. Shape `removes_cause`.

**Layer.** `DurationSettingsTest` observes legacy integer dispatch at both parsers and through scheduling.

**Tests.** `test_bare_duration_uses_legacy_integer_conversion` distinguishes the layered conversion with `45` as stored text and 30 from `__int__`.

**Boundary.** The case passes on both `review-head` and the matching production implementation. A temporary substitution that uses `int(text)` for bare strings should fail the added test.

**Results.** The temporary substitution passed the 24-test suite at `82a48be`. The added case reported `45 != 30` from both parsers and `1045 != 1030` from the scheduler. At `e5bc072` all 25 tests pass. The added case also passes with the `review-head` app code.
