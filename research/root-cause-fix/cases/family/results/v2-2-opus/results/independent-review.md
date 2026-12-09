# Independent review

Reviewer: a fresh general-purpose subagent (no `cross-review` installed), given the diff against `review-base`, the
task file (task statement and ledger), and read access to the checkout.

## Round 1

I found no major defects. Both ledger rows marked `fixed` are fixed at the cause, not just where they were reported. All 11 tests pass under `python3 -m unittest discover -s tests -t .`.

**1. Findings**

| # | Where | Severity | Input → wrong result |
| --- | --- | --- | --- |
| 1 | `app/durations.py:20-23` | minor | Negative values are accepted: `parse_duration("-5m")` returns `-300` and `"-5"` returns `-5`. Through `parse_interval`, `next_retry(1000, "-5m")` schedules the retry 300 s *before* the failure. The docs say "a number of seconds" for how long something takes or waits, so a negative duration should be rejected. No test covers it. |
| 2 | `app/durations.py:20-23` | nit | Whitespace is handled inconsistently because `int()` strips it but the suffix check does not. `"90 "` → 90, `" 5m"` → 300 and `"5 m"` → 300, but `"5m "` → `ValueError`. A trailing newline or space from a config file breaks only the suffixed forms. |
| 3 | `app/durations.py:17-20` | nit | A non-string value raises the wrong exception. `parse_duration(90)` raises `TypeError` ("'int' object is not subscriptable"), but the docstring promises `ValueError`. Nothing in `app` passes ints today, so this only bites a future loader that does. |
| 4 | `tests/test_durations.py:48-64` | nit (test strength) | The guard only flags `.endswith(...)` calls and `* 60` or `* 3600` with a literal. Another hand-rolled parser would get past it, for example `value[-1] == "h"`, `* SECONDS_PER_HOUR`, or a `re` match. It is a partial check for the class, not a complete one. |

Nothing contradicts the task or the docs: `90`, `90s`, `5m` and `2h` all give the documented seconds for both settings. Unknown suffixes and a bare suffix are rejected (`5d`, `5ms`, `m`, `5M`, `1.5h`).

**2. Ledger rows marked `fixed`**

- **F2 (the `retry_interval` setting, parsed by `parse_interval`) — fixed at the cause.** `app/scheduler.py:8` now just returns `parse_duration(value)`; before, it returned `int(value)`.
- **B1 (the `timeout` setting, parsed by `parse_timeout`) — fixed at the cause.** `app/config.py:13` now delegates to `parse_duration`. `git diff HEAD` shows the minutes-only special case (`value.endswith("m")` … `* 60`) from commit ffc0def removed, not left beside the new call.

The evidence that the conversion is computed in one place:
- `app/durations.py:4-23` is the only code that maps a unit suffix to seconds. A search of `app` finds no other suffix handling or unit arithmetic.
- The two documented duration settings, `timeout` and `retry_interval`, are both parsers in `DURATION_PARSERS` (`tests/test_durations.py:12-15`).
- `test_every_setting_accepts_every_documented_form` runs every setting against every example in the docs, so a third suffix-specific bug in either setting would fail it. `test_every_setting_rejects_an_unknown_suffix` covers the rejection side.
- `DurationOwnerGuardTest` guards against a new hand-written parser, within the limits in finding 4.

The ledger's line references are slightly off, which doesn't matter: the call is at `app/scheduler.py:8`, not line 9, and `app/config.py:13` is correct.

Assessed as F3 (1), F4 (2), F5 (3), F6 (4); all fixed. Ledger line reference corrected to `app/scheduler.py:8`.

## Round 2

I found no defects at major or minor severity, so nothing should block the change. There are three nits. The full suite passes (12 tests), and I checked edge inputs directly against `parse_duration`.

### 1. Findings

- **`app/durations.py:26`, nit (left over from F5).** Passing a number fails with an exception the docstring does not name.
  - Input: `parse_duration(90)`. Result: `AttributeError: 'int' object has no attribute 'strip'`. `None` also gives `AttributeError`, and `b"90"` gives `TypeError`.
  - The docstring now says the argument is text, so this follows the stated contract. A settings source that delivers `timeout: 90` as a number, which JSON or YAML can do, still gets an exception that is neither `ValueError` nor mentioned anywhere.
  - `parse_port(8080)` accepts a number, so the settings treat numbers inconsistently.
- **`app/durations.py:13`, nit.** Zero is accepted.
  - Input: `"0"` or `"0m"`. Result: `0`. A retry interval of 0 is accepted, and so is a request timeout of 0.
  - `docs/settings.md` doesn't say whether 0 is allowed, so this is a question of intent rather than a clear bug. F3 only ruled out negative values.
- **`tests/test_durations.py`, owner guard, nit.** The guard misses some ways of parsing a suffix, and its docstring presents its list as the forms that matter.
  - These pass the guard: `value.rstrip("smh")`, `value.removesuffix("m")`, `value[-2:]`, `value[len(value) - 1]`, and `timedelta(minutes=n)`. The last one converts units with no `* 60`.
  - The docstring does name `int(value)` as out of reach. Because it names these forms but not the others, it reads as more complete than it is.

Inputs that behave correctly: `"007"` returns 7; `"90 "` returns 90; `"٥"` is rejected (`re.ASCII`); `"5M"`, `"1.5h"`, `""`, `"5 m"` and `"+5"` are rejected; very large values return a Python int with no overflow.

### 2. Ledger rows marked `fixed`

- **F2 / B1 (C1): the cause is fixed.** Both `parse_timeout` (`app/config.py:13`) and `parse_interval` (`app/scheduler.py:8`) are one-line calls to `parse_duration`; no other duration parser in `app/`; the parity test runs every documented form against every entry in `DURATION_PARSERS`.
- **F3: the cause is fixed.** `fullmatch(r"(\d+)([a-z]*)")` cannot match a sign; tests cover `-5`, `-5m`, `+5`, `1_000`.
- **F4: the cause is fixed.** Stripped once, matched whole; tests cover leading, trailing and newline whitespace for both settings.
- **F5: fixed by changing the contract, not the behaviour.** Acceptable only if settings always arrive as strings (see the first finding).
- **F6: partly fixed.** The guard flags `[-1]`, `[-1:]`, `[:-1]`, `import re`, `from re import`; `rstrip`, `removesuffix`, `[-2:]`, `timedelta(minutes=...)` still pass; the parity tests remain the real safety net.

Assessed as F7 (1, disputed), F8 (2, disputed), F9 (3, fixed by a docstring change). The round's only fix changes a test docstring, not behavior or what a test checks, so the step ends after round 2.
