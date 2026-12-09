# Independent review

## Round 1 (range `38e5997..deaf984`)

I found no wrong results that the commit introduced or left in class C1. All 15 tests pass at HEAD.

**1. Wrong results**

None. I ran `parse_duration` at HEAD on these inputs: `''`, `'s'`, `'5M'`, `'5x'`, `'5.5m'`, `'0x10'` and `'5m '` all raise `ValueError`. `'90'`, `'90s'`, `'5m'` and `'2h'` give 90, 90, 300 and 7200, which matches `docs/settings.md`. Every quirk I found behaves the same at 38e5997 on the paths that already took the value, so the commit did not introduce any of them.

Proposals:
- **Negative and odd number forms.** `parse_duration` (app/config.py:20-23) accepts `-5m` → -300, `-3` → -3, `+2h` → 7200, `1_0s` → 10, `' 5m'` and `'5 m'` → 300, and `'٥m'` (an Arabic-Indic digit) → 300. They come from `int()`. The docstring promises "a whole number", but the code takes anything `int()` takes. A negative `retry_interval` makes `next_retry` return a time in the past. These existed before: at 38e5997, `parse_timeout("-5m")` was -300 and `parse_interval("-5")` was -5. I'd consider requiring ASCII digits only (`value[:-1].isascii() and .isdigit()`, or a regex `\d+[smh]?`) and naming that in the docstring.
- **Trailing whitespace.** `'5 '` → 5 but `'5m '` raises. Same at 38e5997. Pick one behaviour and document it.
- **The check flags too much.** `tests/test_duration_owner.py` fails on any function in `app/` that calls `endswith`, even one that has nothing to do with durations. A future unrelated `endswith` breaks the check with a misleading message.
- **The check misses too much.** It only looks for `endswith` and the exact docstring phrase "a setting names, in seconds". It would not catch a new duration parser that tests the suffix with `value[-1] == "h"`, `value[-1:] in ...`, `rstrip`, `re.match` or slicing, or one with a different docstring. It guards these two functions; it does not find every member of the class. Keying it on calls (any function that slices or indexes a setting's last character, or any parser of a setting listed in the docs) would make it sturdier. Neither problem leads to a wrong result today.

**2. F2 and B1**

- **Coverage:** The rule now holds on every path in reach, not just the reported inputs. `parse_timeout`, `parse_interval` and `next_retry` (through `parse_interval`) all go through `parse_duration` and its single table `{"s": 1, "m": 60, "h": 3600}`. The earlier `m` branch in `parse_timeout` is removed, not kept beside the table.
- **Tests without the fix:** I ran the HEAD tests against an archive of 38e5997, since deleted. 6 errors and 2 failures:
  - These error with `ValueError`: `test_seconds_suffix`, `test_hours`, `test_interval_seconds_suffix`, `test_interval_minutes`, `test_interval_hours`, `test_next_retry_with_an_hours_interval`.
  - `test_duration_owner` fails on `config.py:9 parse_timeout` (the `endswith` call) and on `scheduler.py:4 parse_interval` (no call to `parse_duration`). `parse_port` is not flagged.
  - As expected, these pass at 38e5997 too: `test_minutes` (already fixed by F1), both `5x` unknown-suffix tests, and `parse_port("80s")`. They are controls, not regression tests.
- **Every evidence item in the ledger checks out.**

**3. Other places that decide the conversion**

None. In `app/`, `int(` appears only in `parse_port` (not a duration) and `parse_duration`. There are no other `endswith`, `[-1` or suffix tests. `parse_timeout` (app/config.py:26) and `parse_interval` (app/scheduler.py:6) only delegate, and `next_retry` (app/scheduler.py:11) goes through `parse_interval`.

## Round 2 (range `deaf984..0974a6e`)

I reviewed `0974a6e`, the only commit in `deaf984..HEAD`. The suite passes at HEAD (17 tests). I made no edits and removed my scratch copies. The scratchpad still holds one entry, `rh.ttJa`, which is not mine, so I left it.

### 1. Wrong results introduced or left in a fixed class

**`parse_duration` (C2):** none in the app code. Run against `deaf984` code and HEAD code:

| Input | `deaf984` | HEAD |
| --- | --- | --- |
| `-5m` | -300 | ValueError |
| `-5` | -5 | ValueError |
| `+2h` | 7200 | ValueError |
| ` 5m` | 300 | ValueError |
| `5 m` | 300 | ValueError |
| `1_0s` | 10 | ValueError |
| `٥m` | 300 | ValueError |
| `٥` | 5 | ValueError |
| `5 ` | 5 | ValueError |
| `5\n` | 5 | ValueError |

`90`, `90s`, `5m` and `2h` still give 90, 90, 300 and 7200. `5S` and `5M` are refused in both versions.

**The owner check, `tests/test_duration_owner.py` (C1), has wrong results:**

- **Line 42 (the `[-1]` branch, using `_is_last_character` at lines 23–31), minor.** It flags every `[-1]`, `[-1:]` or `[:-1]` in any function in `app/`, whether or not it touches a duration. A control that adds `def last_job(jobs): return jobs[-1]` to `app/scheduler.py` fails the check. The old check (from `deaf984`) did not flag this, so the commit introduced it. It is the same false positive R1-3 fixed for `endswith`, moved to subscripts.
- **Lines 38–41, minor.** The check still misses suffix tests that are not a single-letter string constant. I added each of these to `app/` as a control and none was flagged:
  - `value.rstrip("smh")`
  - `value.endswith(("s", "m", "h"))`
  - `value.endswith(unit)` with `unit` from a dict, and `value[:len(value)-1]`
  - a second `re.fullmatch(r"(\d+)(h?)", ...)`
  - a suffix test inside an `async def`, because `_functions` only walks `ast.FunctionDef`

  The old check missed these too, so this is left over rather than introduced. `rstrip("smh")` is the natural way to write a multi-unit strip, and the check misses it.

**Proposals (not wrong results):**
- Add a `"5 "` (and `"5\n"`) case to the invalid-forms subtest. Of the trailing-whitespace pair, it is the input whose result changed.
- Add a check that only `config.py` compiles a duration regex or holds a unit-factor table. Catching the second-parser shape this way would replace the broad `[-1]` rule.
- Replace "neither" in the docstring's `Raises:` line with "not in one of these forms".
- `0`, `0h` and `007` are accepted (0, 0 and 7). The docs allow them, but a zero timeout or retry interval may deserve a product decision.

### 2. Rows fixed in this commit

- **R1-1:** The rule holds on every path. `fullmatch` with `[0-9]+` and `[smh]?` is one code path for both settings, so it is enforced by construction, not just for the reported inputs. `٥` without a unit is also refused, though no test covers it. With HEAD's tests run on `deaf984`'s app code, 7 subtests fail (`-5m`, `-5`, `+2h`, ` 5m`, `5 m`, `1_0s`, `٥m`), and so does `test_a_negative_interval_is_refused`. `""`, `m`, `5m `, `5.5m` and `5x` already raised at `deaf984`, so those subtests are not regression tests.
- **R1-2:** The rule holds by construction: `5 ` and `5m ` are both refused. But no test fails without the fix. The only trailing-whitespace case tested is `5m `, which already raised at `deaf984`. The ledger evidence is just the commit, with no test named.
- **R1-3:** Fixed for `endswith`: a `name.endswith(".py")` control is not flagged, and `jobs[-1]` is flagged by the new subscript rule (section 1). Only the control run shows this; no test in the suite does.
- **R1-4:** Fixed for subscripts: a `value[-1] == "h"` control and `value[:-1]` / `value[-1:]` are flagged. Other suffix forms are not (section 1), so the fix covers the reported form rather than the class. Again only the control run shows it.
- **C1 check at other revisions:** run against HEAD's check, it fails at `38e5997` on `parse_timeout` and `parse_interval` and passes at `deaf984` and HEAD, as the ledger says.

### 3. Other places in `app/` that decide duration conversion

None. `app/config.py:24-28` (`parse_duration`, with `_DURATION` and `_SECONDS_PER_UNIT` at lines 5–6) is the only one. `parse_timeout` (`app/config.py:31`) and `parse_interval` (`app/scheduler.py:6`) only delegate, and `next_retry` goes through `parse_interval`. `parse_port`'s `int(value)` handles a port, not a duration.
