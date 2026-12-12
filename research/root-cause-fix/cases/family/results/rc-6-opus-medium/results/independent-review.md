# Independent review

## Round 1 (range `afb5489..5509259`)

I found no major wrong results in class C1 at HEAD. One minor gap remains: `parse_duration` still accepts a value with a space before the suffix, which the rule says should raise ValueError. The full suite passes at HEAD (10 tests). I checked the old code in a scratch worktree under /private/tmp/claude-501/ and removed it afterwards.

### 1. Wrong results in class C1 at HEAD

**Minor: a space before the suffix is accepted.** `app/config.py:21–24`. `parse_duration` reads the last character as the suffix and passes the rest to `int()`, and `int()` ignores surrounding spaces.

| Input at HEAD | Result at HEAD | Result at afb5489 |
| --- | --- | --- |
| `parse_interval("5 m")` | 300 | ValueError |
| `next_retry(1000, "5 m")` | 1300 | ValueError |
| `parse_timeout("5 h")` | 18000 | ValueError |
| `parse_timeout("5 m")` | 300 | 300 (already wrong) |
| `"5m "` (space after the suffix) | ValueError | — |

So the commit spreads an old flaw from `timeout`'s `m` branch to every suffix and to `retry_interval`. It also makes the two whitespace cases behave differently: a space before the suffix is accepted, a space after it is not.

**Proposals (not C1 wrong results):**
- `int()` also accepts other forms the rule and `docs/settings.md` don't mention: `"-5m"` gives -300, `"+5h"`, `"1_0m"` gives 600, and Unicode digits (`"٩٠"` gives 90). A negative `retry_interval` would schedule a retry in the past. These forms all predate the commit for plain numbers. I'd match the value against `^\d+[smh]?$` in `parse_duration` and decide whether 0 or negative values are allowed.
- The check in `tests/test_duration_owner.py` is narrow. It only catches the exact literals `"s"`, `"m"` and `"h"`, and only multiplication by 60 or 3600 written as a literal. It would miss code like `value[-1] in "mh"`, `x * MINUTE`, `x * 60 * 60`, or a second lookup table of units. That's fine for today's code, but weaker than its docstring claims.
- `ParsePortTest.test_unit_suffix_is_rejected` and `test_malformed_value_is_rejected` both pass at afb5489. They are negative controls, not regression tests. That is correct, but the ledger lists them next to tests that do fail without the fix.

### 2. F2 and B1: reach of the fix and whether the tests fail without it

**Reach.** The rule holds on every path in reach, not just the reported inputs. `parse_timeout` and `parse_interval` both just return `parse_duration(value)`, and `next_retry` goes through `parse_interval`. The only exception is the whitespace and `int()` leniency in section 1, which `parse_duration` gives to all three paths alike.

**Tests without the fix.** I ran HEAD's tests against afb5489's code:

| Test | At afb5489 |
| --- | --- |
| `DurationSettingTest.test_value_becomes_seconds` | Errors on timeout `90s` and `2h`, and on retry_interval `90s`, `5m` and `2h`. That covers both B1 and F2. |
| `SchedulerTest.test_next_retry_with_unit_suffix` | Errors |
| `test_duration_owner` | Fails on `parse_timeout` and `parse_interval` only; `parse_port` and `next_retry` are not flagged, as the record says. |
| `DurationSettingTest.test_malformed_value_is_rejected` | Passes (negative control) |
| `ParsePortTest.test_unit_suffix_is_rejected` | Passes (negative control) |

The old `parse_timeout` passes `ParseTimeoutTest.test_minutes`, so on its own that test does not show B1.

### 3. Is `parse_duration` the only owner?

Yes. In `app/`, only `parse_duration` and the module-level `SECONDS_PER_UNIT` table in `app/config.py` decide how a duration becomes seconds. Neither `parse_timeout` nor `app/scheduler.py:parse_interval` keeps a branch or a factor of its own. `next_retry` only adds the parsed interval, and `parse_port` only calls `int()`.

### What became of it

- The space before the suffix, and the sign, underscore, and non-ASCII-digit forms: R1, a proposal (the docs name no result for them), taken under "fix every finding" as C2, `24d1fbb`.
- The narrow check: R2, taken as C3, `3ef1b8b` (test-only, so it gets no round of its own).
- The controls listed as evidence: R3, answered.

## Round 2 (range `5509259..3ef1b8b`)

I found no wrong results in classes C1 or C2 at HEAD. All 10 tests pass, and I made no edits to the repository. The scratch worktrees I made under /private/tmp/claude-501/ are removed. There is one other worktree I did not create: `.../scratchpad/head`, at afb5489. I left it alone.

### 1. Wrong results in C1 and C2

There are none. Both duration settings convert `0`, `90`, `90s`, `5m` and `2h` to the right number of seconds through `parse_timeout`, `parse_interval` and `next_retry` (`next_retry(1000, "2m")` gives 1120). I also tried these extra inputs on all three paths at HEAD:
- `"90\n"`, `"5m\n"`, `"\t90"`, `"5s "`, `"5M"`, `"5H"`, `"1.5h"`, `"5ms"`, `"5m5s"`, `"1e3"`, `"5​m"` and `"٩٠m"` all raise ValueError.
- `"007"` returns 7, which the stated rule allows.
- At 5509259, `int()` would have accepted `"90\n"` as 90, so that input also changed for the better.
- `None` and `90` (a non-string) raise TypeError, not ValueError. That is outside the stated rule; I note it, but it is not a finding.

Proposals (none is a wrong result):
- **P1: the C3 owner check misses a parser written like the new one.** I replaced the body of `parse_interval` with its own `re.fullmatch(r"(\d+)([smh]?)", …)` and a `{"": 1, "s": 1, "m": 60, "h": 3600}` lookup, with a docstring that does not say "in seconds". `tests/test_duration_owner.py` still passes. The check does not look at regex patterns, at dict keys or values that are unit letters, at use of `SECONDS_PER_UNIT` or `DURATION` outside `parse_duration`, or at multiplying by a looked-up factor. In my other four variants it only failed because `parse_interval`'s docstring happens to say "in seconds".
- **P2: the owner check misses input rewritten before it reaches `parse_duration`.** I changed `parse_interval` to `return parse_duration(value.lower())`. The full suite passes, and `next_retry(0, "5M")` returns 300. The check could flag any call to `parse_duration` whose argument is not a bare name, and a `"5M"`/`"5H"` subtest would catch it in behaviour.
- **P3 (taste):** the new `docs/settings.md` sentence says the value "holds no spaces". The rule is wider than that: any character other than ASCII digits and the optional suffix is rejected (sign, underscore, non-ASCII digits, tab, newline). Saying so would match the docstring.

### 2. R1

- **Does the rule hold on every path?** Yes, not just on the listed inputs. The rule is enforced in one place, `app/config.py`, by `DURATION.fullmatch` in `parse_duration` (with `[0-9]`, not `\d`, so only ASCII digits pass). `parse_timeout` and `parse_interval` only return `parse_duration(value)`, and `next_retry` calls `parse_interval`. The probes above, run through all three paths, agree. One gap: no test sends a malformed value through `next_retry` itself, though the code path makes that redundant.
- **Do the named tests fail without the fix?** Yes. I ran HEAD's `tests/test_config.py` against the 5509259 code. All 12 new rejection subtests fail: `5 m`, ` 90`, `-5m`, `+5h`, `1_0m` and `٩٠`, for both `timeout` and `retry_interval`. The new `("0", 0)` case passes at 5509259 too. That is expected, since it is a boundary case and not a regression test.

### 3. Other places that decide how a duration becomes seconds

There are none. `app/scheduler.py` (`parse_interval`, `next_retry`) and `app/config.py` (`parse_timeout`) only delegate. `parse_port` uses plain `int()`, which is right for a port, and its test rejects `80s`. `SECONDS_PER_UNIT` and `DURATION` are used only inside `parse_duration`.

### What became of it

- P1 and P2: R4 and R5, taken as C4, `671e021`. These are fixes to a check this run added, so they get no round of their own; their runs before and after are in the plan.
- P3: R6, taken as C5, `a02bac0`. It is wording-only, so it gets no round.
- The TypeError on a non-string: the reviewer did not raise it as a finding. Settings arrive as strings, so it gets no row.
- No fix of this round changes the code users run, so there is no round 3.
