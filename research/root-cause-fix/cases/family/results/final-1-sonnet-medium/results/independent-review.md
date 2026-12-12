# Independent review

## Round 1 (range d7c583d..9f85cf8)
- Minor: `app/config.py` `parse_duration` hands the number to `int()`, which accepts `1_0m`, ` 5m`, `5 m`, `+5s`, `-5m`, `-5`, and non-ASCII digits. Rule says "whole number". No test covers them. (At d7c583d the unit forms raised; bare `1_0` and `-5` were already accepted.)
- Proposals: validate with an ASCII regex; decide on zero; `None` raises TypeError (out of scope).
- Fixed rows F2, B1: rule holds on all paths for valid forms; tests fail at d7c583d. No other place decides the property.

## Round 2 (range 9f85cf8..0e4b127)
- Wrong results: none.
- Proposals: replace `5m\n` (non-discriminating) with `5\n` and `5 `; add `5S` and fullwidth `５` controls; no upper bound and `None` TypeError are not defects.
- New tests fail at 9f85cf8 for 7 inputs x 2 settings (14 failures).
