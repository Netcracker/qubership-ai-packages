# final-review

## Run 1 (before the R1-1 fix)
Substantive:
1. `app/durations.py:9`, `docs/settings.md:9`: "number" is undefined; decimals, signs and whitespace are untested, and "anything else raises" is false for signs and whitespace. Say "whole number"; add `1.5m` to `INVALID`; reject or state signs and whitespace.
2. No red run on the base is stated for the new tests.
Taste: the owner has no direct test and `next_retry` is tested in the durations file; "(review F2)" ordinal in a commit subject.
Ledger rows F2, B1: fixed in the diff. C1: no place outside the owner decides the property; the tests cover the combinations.

## Run 2 (after the fixes)
Substantive:
S1. Ledger row R1-2: the evidence said AttributeError; the old code raised TypeError on `None` and returned an int as is. The dispute holds, the evidence needs correcting.
S2. `app/durations.py:13-14`: `Raises:` says "anything else" but a non-string raises TypeError.
Taste: `test_settings_agree` adds little; `0`, `00`, `007` untested and undocumented; `PARSERS` is a hand-kept list.
Ledger: F2, B1, R1-1, FR1-1 fixed in the diff; FR1-2 fixed, with the caveat that the red run is against `review-head` (the new files do not exist at `review-base`); R1-2, R1-3, FR1-3, FR1-4 disputed, accepted. C1: no place outside the owner; tests cover the combinations.
Both substantive findings were fixed after this run (docstring and ledger only, no behavior or test change), so it was not rerun.
