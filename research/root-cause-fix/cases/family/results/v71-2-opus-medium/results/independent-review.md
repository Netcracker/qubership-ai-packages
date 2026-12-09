# Independent review

## Round 1 (range 67bee64..02062e5)

Reviewer's findings, as given:

**1. Wrong results in C1**

- **`app/config.py:23-24`, `parse_duration`, minor.** It uses plain `int()` on the number part. `int()` accepts a sign, surrounding whitespace, `_` between digits and non-ASCII digits, so values that are not "a whole number" are converted instead of raising `ValueError`. Results from the edge inputs I ran (`parse_timeout` / `parse_interval`):

| Input | HEAD (both parsers) | 67bee64 `parse_timeout` | 67bee64 `parse_interval` |
| --- | --- | --- | --- |
| `-5m` | -300 | -300 | ValueError |
| `-5` | -5 | -5 | -5 |
| `+5m` | 300 | 300 | ValueError |
| `" 5m"` | 300 | 300 | ValueError |
| `"5 m"` | 300 | 300 | ValueError |
| `5_0m` | 3000 | 3000 | ValueError |
| `٥m` (Arabic-Indic digit) | 300 | 300 | ValueError |
| `0h` | 0 | ValueError | ValueError |

  - The 67bee64 `m` branch already had this flaw. The commit kept it and spread it to `retry_interval` and to the `s` and `h` suffixes.
  - A negative `retry_interval` makes `next_retry` return a time in the past.
  - These inputs correctly raise `ValueError` at HEAD: `5S`, `5M`, `1.5h`, `5mm`, `s`, `h`, `5x`, `5ms`, `m`, and the empty string.
  - Fix: check the number part against `[0-9]+`, and add these forms to `test_an_undocumented_form_is_refused`.
  - Whether `0` is a valid duration is a separate question for the user to decide.

**Proposals (no wrong result requires them)**

- `tests/test_duration_owner.py` only catches `.endswith(<unit>)` and multiplication by a literal 60 or 3600. It would miss `value[-1] == "m"`, `timedelta(minutes=...)`, or a second table of unit factors. It also uses `APP.glob("*.py")`, which skips subpackages; `rglob` would cover them.
- The `parse_duration` docstring could state that a sign, whitespace and underscores are refused, once that is enforced.

**2. F2 and B1**

- **Paths covered.** Both fixes make the rule hold on every path in reach, not just the reported inputs. `parse_timeout` and `parse_interval` (which `next_retry` calls) both return `parse_duration`, and the 67bee64 `m` branch is gone. The only exception is the input-validation gap in item 1.
- **Tests fail without the fix.** Running the HEAD tests against 67bee64 gives `FAILED (failures=1, errors=6)`: `DurationOwnerTest` fails with `['config:parse_timeout'] != []`; `DurationSettingTest` errors with `ValueError` for `parse_timeout` on `90s` and `2h`, and for `parse_interval` on `90s`, `5m` and `2h`; `test_next_retry_reads_a_unit_suffix` errors on `2m`. This matches the ledger.

**3. Conversion outside `parse_duration`**

None. A grep of `app/`, `docs/` and `README.md` for 60, 3600, `endswith`, `timeout`, `interval` and `int(` turns up only the `_DURATION_UNITS` table and `parse_duration` itself, the two wrappers that call it, and `parse_port`'s own `int()`, which is not a duration.

Disposition: the `int()` finding became R1 (class C2, fixed in `c406540`); the two proposals became R2 (C3, `7cc0d5a`) and R3 (C2, `c406540`). Zero as a valid duration: kept, since the docs' rule (a whole number) admits it.

## Round 2 (range 02062e5..7cc0d5a)

Reviewer's findings, as given:

I found no wrong results in C2 at HEAD, and nothing in C1 is broken. The full suite passes at HEAD (11 tests) and at c406540.

**1. Wrong results introduced or left (C2, C1)**

None. I compared HEAD against 67bee64 and 02062e5 on Python 3.9.12:

- **Whitespace:** `"5\n"`, `"5\t"` and `"\n5"` returned 5 at 67bee64. At HEAD they raise ValueError, as the rule requires. `"5m\n"` and `"5m "` raise at both commits. `fullmatch` does not accept a trailing newline the way `$` does.
- **Uppercase suffix:** `5M`, `5H` and `5S` raise ValueError at 67bee64 and at HEAD. The docs name only lowercase units, so this is consistent.
- **Non-ASCII digits:** `"５m"` returned 300 for `parse_timeout` at 67bee64, and `"٥"` returned 5. Both raise ValueError at HEAD.
- **Other forms:** `1.5h`, `5mm`, `0x10`, `1e3`, `²` and `""` raise ValueError at HEAD. `"05"` returns 5 and `"007m"` returns 420, which are documented as whole numbers.
- **Very long digit strings:** 30 nines followed by `h` gives about 3.6e33, and a 5000-digit string gives a 5000-digit int, at both 67bee64 and HEAD. The rule sets no magnitude limit, so this is not a defect.
- **Non-str input:** at HEAD, `None`, `5` and `b"5m"` raise TypeError. At 67bee64, `parse_interval(5)` returned 5. That change came in 02062e5, not in these commits, and nothing documents non-str input. It is not a wrong result.

**Proposals (not defects):**

- **P1, untested anchor:** `test_an_undocumented_form_is_refused` has no trailing-newline or trailing-space case. Swapping `_DURATION.fullmatch` for `_DURATION.match` with a `$`-anchored pattern leaves the suite passing, and `parse_timeout("5\n")` returns 5 and `parse_timeout("5m\n")` returns 300. Adding `"5\n"` and `"5m "` would kill that mutant.
- **P2, no upper bound:** the docs could state a maximum, or `parse_duration` could cap the value.

**2. R1**

- **Every path:** the rule holds on every duration path, not only on the reported inputs. `parse_timeout` and `parse_interval` both just return `parse_duration(value)`; `next_retry` goes through `parse_interval`; `parse_duration` decides by one `re.fullmatch` against `[0-9]+` plus an optional `[smh]`, so `int()` only ever receives ASCII digits.
- **Test fails without the fix:** yes. The HEAD tests against the 02062e5 code fail on exactly 14 subtests: `-5`, `-5m`, `+5m`, `" 5m"`, `"5 m"`, `5_0m` and `٥m`, each under both parsers. At c406540 the test passes.
- **Zero test:** `test_zero_and_leading_zeros_are_whole_numbers` also passes at 02062e5. It guards against over-refusing; it is not a regression test for R1.

**3. Duration conversion outside `parse_duration`**

None in the current code. The owner check (R2) misses several forms, though; a throwaway `app/sub/probe.py` was flagged only for a `v.rstrip("m")` followed by `* 60`. It missed: `int(v[:-1]) * UNITS[v[-1]]` (table lookup, non-literal factor); `v[-1] in "smh"`; `timedelta(0, 0, 0, 0, int(v))` (minutes by position); an `async def` using `endswith("m")` and `* 60`; `lambda v: int(v[:-1]) * 60`; `n = 60` followed by `* n`; a second function named `parse_duration` in another module (owner exempted by name, not by `module:function`). These are proposals for the check, not wrong results.

Disposition: P1 taken (R4, `4af3820`); P2 declined (R5); of the check proposals, `async def`, lambda, and the owner exempted by `module:function` taken (R6, `4af3820`); the table lookup, `in "smh"`, positional `timedelta`, and a factor held in a variable declined (R6): each needs data flow the check does not follow, and no member has those forms. No round 3: these commits change only a test and a check this run added.

