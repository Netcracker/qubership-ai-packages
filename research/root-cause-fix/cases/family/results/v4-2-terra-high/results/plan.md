# Plan

## C1: duration conversion

**Rule.** Both duration settings convert a number of seconds or a number suffixed with `s`, `m`, or `h` to seconds.
**Findings.** F2, B1.
**Change.** Replace separate conversions with a shared duration parser used by both settings; remove the earlier minutes branch. Shape: `removes_cause`.
**Layer.** One shared conversion owner; a type cannot prevent string inputs from needing conversion.
**Cousins.** Searched timeout, interval, duration, and their callers in app, tests, and docs. `parse_timeout` and `parse_interval` are the two conversion sites; `next_retry` consumes the latter. `parse_port` converts a different property and stays independent.
**Axes.** Both settings by plain seconds, seconds suffix, minutes suffix, and hours suffix; invalid suffixes.
**Tests.** A table of documented values for each public parser and invalid-unit controls, plus a scheduler test for a suffixed interval.
**Boundary.** An unknown suffix remains invalid; port parsing remains integer-only.
**Check.** The shared table exercises the conversion rule across both sites and unit axes. Run `python3 -m unittest tests.test_durations`; it covers C1 and runs in discovery.
**Replaces.** The minutes-specific branch added in 560038a is replaced by the shared conversion; its test remains.

**Results.** Before: the check reported both conversion sites and five failing unit combinations, plus the scheduler path. After: all four tests pass. The timeout cousin is fixed by the shared converter; the scheduler uses it through `parse_interval`.

**Round 1 extension.** F3: the same owner must accept fractional strings and numeric inputs. Extend the check across integer and fractional values, both settings, and suffixes. Convert numeric strings without discarding fractions; retain numeric inputs. The integer-only port control remains. Shape: `removes_cause`.

**Final review round 1.** F4 adds zero, empty, and suffix-only partitions to the same check. F5: the shared cross-parser table stays together because it checks one rule across both parsers; existing unit tests remain in place.
**Results of extension.** The expanded check fails on review-head for both parsers and passes after 0f3ca85; all nine discovery tests pass.

**Round 2 extension.** F6: preserve numeric values and use decimal conversion when a string overflows float; test numeric precision and large strings through both parsers. F5: move parser and scheduler cases to their existing unit classes. Shape: `removes_cause`.

**Round 2 results.** 5567160 preserves numeric objects and avoids floating overflow for numeric strings; the expanded cases fail on 0f3ca85 (see results/round2-before.txt) and pass after. The check now runs as `python3 -m unittest tests.test_config tests.test_scheduler`, included in discovery. Tests are beside their respective units. F4 adds coverage for existing behavior.

**Round 3 extension.** F7: parse non-integral numeric strings as exact fractions and make the scheduler handle decimal intervals and float overflow without losing their values. Test tiny and large exponents, long mantissas, and float timestamps. Shape: `removes_cause`.

**Round 3 results.** Exact fraction conversion removes context rounding and float underflow; the scheduler adds decimal intervals and handles float overflow. New cases fail on 5567160 (results/round3-before.txt); all 13 discovery tests pass.

**Round 4 extension.** F8: add finite float timestamps and intervals as exact fractions so silent float rounding and overflow cannot erase an interval. Test tiny and ordinary fractional intervals and a finite overflowing sum. Shape: `removes_cause`.

**Round 4 results.** Exact addition covers finite float operands. New scheduler cases fail on 8320d1d (results/round4-before.txt); all 14 discovery tests pass.

**Round 5 extension.** F9: return a float for an exactly representable finite sum when a float operand was supplied; otherwise keep the exact fraction. F10: cover a numeric float interval with integer timestamp. Shape: `removes_cause`.

**Round 5 results.** 3db2546 preserves usable float results where exact. The timestamp consumer test fails on ad35296 (results/round5-before.txt); the numeric float test covers an existing branch. All 16 tests pass. The skill stops before a sixth independent review; this commit has not received independent or final review.
