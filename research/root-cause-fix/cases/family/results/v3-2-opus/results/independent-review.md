# Independent review

A fresh general-purpose subagent ran both rounds, because no `cross-review` skill is installed. Each round got the diff
against `review-base`, the task file (the task statement and the ledger), and read access to the checkout.

## Round 1 (over commit 0892fac)

I found one minor finding. Both `fixed` rows in the ledger fix the cause. All 15 tests pass at HEAD.

**1. Findings**

- **`app/durations.py:12-15` (minor): `parse_duration` accepts values that are not a number of seconds or a number with a unit.**
  - **Claim:** The docstring says "Any other value raises ValueError", and `docs/settings.md` allows only a number, or a number with a unit. But the function hands the remaining text to `int()`, which accepts more than that.
  - **Input:** each of these returns a value with no error:

    | Input | Returns |
    | --- | --- |
    | `parse_duration("-5m")` | `-300` |
    | `parse_duration("+5m")` | `300` |
    | `parse_duration(" 5 m")` | `300` |
    | `parse_duration("1_0s")` | `10` |
    | `parse_duration("٥m")` (Arabic-Indic digit) | `300` |

    A negative `retry_interval` makes `next_retry(1000, "-5m")` return `700`, which is before the failure time.
  - **Fix:** match the value against `[0-9]+[smh]?` with `re.fullmatch`, or check `str.isascii()` and `str.isdigit()` before calling `int()`. Add refusal tests for `-5m` and `" 5 m"` next to the existing `5x` and `m` cases in `ParseDurationTest`.
  - **Scope:** both settings route through this one function, so this is a single fix. It is not a recurrence of class C1.

No other findings. All the forms the task statement and `docs/settings.md` list (`90`, `90s`, `5m`, `2h`) work for both settings. `ParseDurationTest` refuses the inputs `5x`, `m` and `""`. `5M` and `5ms` also raise ValueError.

**2. Ledger rows marked `fixed`**

- **F2: fixed at the cause.** The ledger's class C1 says the cause is that each setting parsed its own duration, and `app/scheduler.py:8` now calls the shared `parse_duration` instead of a local parser.
  - The F1 special case from d5c5560 (`if value.endswith("m")` in `parse_timeout`) is gone. `app/config.py:13` now delegates too, so no per-setting conversion is left in `app/`.
  - `DurationSettingsTest` reads its setting names from `docs/settings.md`, so a newly documented duration setting fails that test until it has a parser.
  - `test_interval_hours` (`"2h"` gives `7200`) passes.
- **B1: fixed at the cause.** This is the same single owner: `parse_timeout` calls `parse_duration`, which covers `s`, `m` and `h` from one table.
  - `results/check-before.txt` shows the `timeout`/`90s` and `timeout`/`2h` subtests failing before the change.
  - Those subtests pass now, as `results/check-after.txt` and my own test run both show.

## Round 2 (over commit 179a82b, the fix of R1)

**Findings**

I found no major or minor defects in this round. All 14 tests pass on HEAD. I probed `parse_duration` with scratch inputs:
- **Refused:** `"5\n"` (the code uses `fullmatch`, not `match` with `$`), `" 5"` and `"5 "`.
- **Accepted:** `"05m"` → 300 and `"0h"` → 0, which is consistent with the docstring.
- **Non-string input:** `parse_duration(30)` raises `TypeError` instead of `ValueError`. This matches the old `value[-1:]` behaviour, so it is not a regression.

1. **nit**, `tests/test_durations.py:78`: there is only one blank line between the end of `ParseDurationTest` and `if __name__ == "__main__":`. PEP 8 (E305) wants two, and the other test files use two. A linter flags it; nothing breaks at runtime.
2. **Out of scope, not a finding on the diff**, `app/config.py:8`: `parse_port` still calls bare `int(value)`, so it accepts the same lenient forms R1 removed from durations. For example, `parse_port(" 8_080")` returns 8080 and `parse_port("-1")` returns -1. That line is base code and is not a duration setting, so the task does not cover it. It is the same "`int()` is too lenient" pattern, so note it as a possible follow-up only.

**Ledger rows marked `fixed`**

- **F2: fixed at the cause.** `parse_interval` (`app/scheduler.py:8`) now delegates to the single `parse_duration` in `app/durations.py`, with no parsing of its own. `test_interval_hours` and the `retry_interval` subtests of `DurationSettingsTest` (`90s`, `5m`, `2h`) pass.
- **B1: fixed at the cause.** The `endswith("m")` special case from d5c5560 is gone, and `parse_timeout` (`app/config.py:13`) delegates to `parse_duration`. `DurationSettingsTest` checks every documented form for both settings, and `test_every_documented_duration_setting_has_a_parser` ties the set of parsers to `docs/settings.md`. A new duration setting added to the docs therefore fails that test until it gets a parser.
- **R1: fixed at the cause.** The old code passed the number to `int()`, which also accepts signs, spaces, underscores and Unicode digits. That code is replaced by `_DURATION.fullmatch` on `([0-9]+)([smh]?)` at the one place that converts durations (`app/durations.py:7` and `:16`). After the fix:
  - `-5m`, `+5m`, `" 5 m"`, `1_0s` and `٥m` all raise `ValueError`, so `next_retry(1000, "-5m")` now raises instead of returning 700.
  - Both callers inherit the fix, because neither does any parsing of its own.
  - The refusal test covers each form named in the finding, plus the unknown, uppercase and double suffixes and the empty value.

  The only gap is that no test goes end to end through `next_retry` with `"-5m"`. That is acceptable, because `next_retry` only adds the delegated result.

The round 2 fix (R2, a blank line) changed no behavior, so the step ended after round 2.
