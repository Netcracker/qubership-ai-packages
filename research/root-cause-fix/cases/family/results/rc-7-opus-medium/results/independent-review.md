# Independent review

Each round's findings as its reviewer gave them.

## Round 1 (range `review-head..65a4b59`)

I found no major wrong result at HEAD. One minor one remains in C1: negative durations are accepted, and the commit
extends that to suffixed values. All 16 tests pass at HEAD.

**1. Wrong results**

- **Minor, `app/config.py:19-22` (`parse_duration`):** the rule says a non-negative integer, but negative values are
  converted.
  - At HEAD: `parse_interval("-1h")` returns -3600 and `next_retry(1000, "-1h")` returns -2600, so the retry is scheduled
    in the past. `parse_timeout("-5m")` returns -300.
  - At review-head: `parse_interval("-1h")`, `parse_interval("-5m")` and `parse_timeout("-1h")` all raised `ValueError`.
  - The commit did not create the problem: plain `"-5"` already gave -5 on both functions at review-head, and
    `parse_timeout("-5m")` already gave -300. The fix is to refuse a leading sign in `parse_duration`, plus a negative
    test such as `parse_duration("-5")`.

**Proposals**

- `int()` is lenient, so HEAD accepts `"5 m"`→300, `" 5m"`→300, `"+2h"`→7200 and `"1_0s"`→10. At review-head,
  `parse_interval` refused all four. Neither the rule nor the docs allow these forms. A digits-only check before the
  conversion would refuse them, and it would also fix the minor finding above.
- `ParseDurationTest` has no case for an empty value or a bare suffix. Both already raise `ValueError` (`""`, `"s"`), so
  these would be guard tests only.

**2. F2 and B1**

- The rule holds on every path in reach, not only on the reported input. `parse_timeout` and `parse_interval` both just
  return `parse_duration(value)`, and `next_retry` goes through `parse_interval`.
- F2: `test_interval_hours`, `test_interval_seconds_suffix`, `test_interval_minutes` and
  `test_next_retry_with_an_hour_suffix` all fail with `ValueError` at review-head.
- B1: `ParseTimeoutTest.test_hours` and `test_seconds_suffix` fail at review-head (with the `parse_duration` import and
  `ParseDurationTest` removed from a copy, since the module does not load there otherwise).
- The ownership check fails at review-head with `['config.py:parse_timeout', 'scheduler.py:parse_interval']` and passes
  at HEAD.

**3.** No other place in `app/` turns a duration into seconds.

## Round 2 (range `65a4b59..f7836bc`)

I found no wrong results that the newest commit (f7836bc) introduced or left in class C1. All 17 tests pass at HEAD.

**1. Wrong results:** none. Inputs `-5`, `5\n`, and non-ASCII digits, which review-head accepted, are now refused; the
rule requires all three refusals, so none is a defect. The commit message mentions only `-5`.

Proposals (not defects):
- Add a `"5\n"` row to the invalid subtests. It is the only row that tells `fullmatch` apart from `re.match(r"...$")`.
- Add a `"٥"` row. It pins `[0-9]` over `\d`.
- Mention in the commit message that a trailing newline and non-ASCII digits are now refused.
- Docs: docs/settings.md lists "a sign, a space, or any other suffix" as refused, but not underscores. Minor.

**2. F3, F4, F5:** the fix holds on every path. On 65a4b59, `test_a_negative_interval_is_refused` and the `-5`, `-1h`,
`+2h`, `5 m`, ` 5m`, `1_0s` rows fail; the `""`, `s`, and `5d` rows pass there (guard cases).

**3.** No other place converts durations. Limit of the check: it finds functions only by a docstring containing
"setting" and "in seconds".

Note from this session: the brief for round 2 carried a literal `!LEDGER!` placeholder where the ledger text was meant
to be; the reviewer had the class record, the rows F3 to F5 by name, and the repository.

## Round 3 (range `f7836bc..cbc09dd`)

1. **Wrong results:** none; the commit changes only a test and the docs page. `docs/settings.md` lines 9–11 match
   `parse_duration`, with one gap: the page never says the digits must be ASCII. Minor, a docs omission.

   Proposals:
   - Add "in ASCII digits" (or "the digits 0–9") to `docs/settings.md:9`.
   - Correct the plan's "Third change" section: it says "all 18 tests pass", but the suite runs 17.

2. **F6, F7, F9 hold.** With the mutant `re.compile(r"(\d+)([smh]?)$").match`, exactly the `5\n` and `٥` subtests fail.
3. No other place in `app/` decides how a duration setting becomes seconds.
