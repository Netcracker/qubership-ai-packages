# Final review

Each run: `final-review` in a fresh general-purpose subagent, over the working tree against `review-base`, with the
task statement and ledger as its task statement and the rule, layer, and combinations of C1 and C2.

## Run 1

Verdict: code correct, 12 tests pass; every ledger row fixed or disputed with evidence that checks out. Five
substantive findings, all about tests or ledger evidence.

### Substantive

- **S1 — `tests/test_durations.py:35`, sign × unit not covered.** Present: `-5`, `-5m`, `+5`. Missing: a `+` with any
  unit (`+5m`), and `-` with `s` or `h`. Request: test sign × unit as a matrix, `("-", "+") × ("", "s", "m", "h")`.
- **S2 — `tests/test_durations.py:35`, separators and whitespace not crossed.** `_` appears only without a unit
  (`1_000`) and `.` only with one (`1.5h`); `1_000s` and `1.5` are missing. Whitespace inside the number (`9 0`) is
  missing. The whitespace-only text `"   "` is missing; only `""` is tested.
- **S3 — `tests/test_durations.py`, the zero boundary is untested.** No test pins `"0"` → 0 or `"0m"` → 0. The F8
  dispute rests on keeping that behavior, but a later change that rejects zero would stay green.
- **S4 — `tests/test_durations.py:33`, the test name promises less than the test checks.**
  `test_every_setting_rejects_an_unknown_suffix` also covers a sign, separators, inner whitespace, a decimal and the
  empty string. Request: rename it or split it into unknown suffix and malformed number.
- **S5 — ledger F3 evidence: the test it cites does not hold every input it lists.** `-5m` for `retry_interval` was
  already rejected at review-head, because `int("-5m")` raises, so that cell was never red and gives no evidence for
  the negative-value fix on the scheduler path. Request: a `next_retry` test that a negative interval raises
  ValueError.

### Taste

- **T1:** the ledger's F4 evidence says the strip is at `app/durations.py:27`; it is at `:26`.
- **T2:** the guard docstring's "The parity tests above" is a positional reference; name `DurationSettingsTest`.
- **T3:** `tests/test_config.py` `test_minutes` (ffc0def) and `tests/test_scheduler.py` `test_interval_hours` are
  single-input tests now covered by the matrix; remove them.
- **T4 — `app/durations.py:7`:** the `""` key could take a one-line comment.

### Churn

None.

### Disposition

S1–S5 became F10–F14, all fixed. T1, T2, T4 applied. T3 not applied: `root-cause-fix` section 8 keeps a test an earlier
fix added where the new computation gives its input the same result, and `5m` → 300 and `2h` → 7200 still hold.

## Run 2

Verdict: the change holds up; 15 tests pass; every ledger row fixed or disputed with checkable evidence, except F13,
reshaped rather than resolved. Two substantive findings.

### Substantive

- **S1. `"m"` sits in the unknown-suffix test (F13 reshaped, not resolved).** `tests/test_durations.py:44`. `"m"` has
  a known suffix and no number, so it is a malformed number, not an unknown suffix; a failure there would be reported
  as an unknown suffix. Request: move `"m"` into `test_every_setting_rejects_a_malformed_number`, or cross the empty
  number with each unit.
- **S2. The `parse_duration` docstring states a weaker rule than the code.** `app/durations.py:19,24`. "A whole
  number" / "not such a number" would let a reader accept `+5` and `1_000` (Python's `int()` takes both); the code
  (`\d+` with `re.ASCII`) and the tests reject them. Request: state the rule, e.g. "ASCII digits with no sign,
  separator or decimal point, optionally followed by `s`, `m` or `h`".

### Taste

- **T1.** `tests/test_durations.py:63`, `:54`: whitespace not crossed with every unit; `"90s "` never tested, inner
  space only as `"5 m"`. Probed by hand: correct.
- **T2.** The F7 dispute leaves out that review-head's `parse_interval(90)` returned 90; the dispute still holds since
  `scheduler.py` is new in this change.
- **T3.** `tests/test_config.py` `test_seconds`/`test_minutes` and `tests/test_scheduler.py` `test_interval_hours`
  repeat matrix cases; remove them.
- **T4.** `docs/settings.md:9` says "a number", which a reader could take to include `1.5m`.

### Churn

None.

### Disposition

S1 → F15, S2 → F16, both fixed. T1 applied (every documented form × four paddings; `"5 " + unit` for each unit). T2
applied to the F7 evidence. T4 applied ("whole number"). T3 not applied, for the reason given in run 1.

## Run 3

Verdict: the code is correct, 15 tests pass, and every ledger row is fixed or disputed with checkable evidence. Run 2's
S1 and S2 hold. One substantive finding.

### Substantive

- **S-1, `app/durations.py:19-20`.** The sentence "The text is a number of seconds written in ASCII digits alone, with
  no sign, separator, or decimal point, and optionally followed by a unit suffix" states something false: in `"5m"`
  the number is minutes, not seconds. It also packs the digit rule and the suffix rule into one clause. Requested
  wording: "The text is a number in ASCII digits, with no sign, separator, or decimal point, optionally followed by a
  unit suffix: ``s`` for seconds, ``m`` for minutes, ``h`` for hours. A number with no suffix is seconds."

### Taste

None new; the "remove `test_minutes`/`test_interval_hours`" suggestion was declined twice before and not refiled.

### Churn

None.

### Disposition

S-1 → F17, fixed with the requested wording. The fix changes a docstring only, no behavior or test, so it was checked
against the class's rule and its place and final-review was not rerun.
