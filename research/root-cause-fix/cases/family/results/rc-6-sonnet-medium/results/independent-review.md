# Independent review

## Round 1 (range 1c10bbb..ee52dbb)
- W1 major: `parse_duration("-5m")` returns -300; `retry_interval` newly accepts it (ValueError at 1c10bbb). `-5`, `-2h`, `+5h` accepted too. app/durations.py:16-18.
- W2 minor: `int()` accepts `1_0` (10), `٥m` (300), `5\n` (5).
- W3 minor: whitespace accepted: `5 m`, ` 5m` return 300; `retry_interval` raised at 1c10bbb.
- Rule holds on both settings; no place outside `parse_duration` decides the property. Named tests fail on 1c10bbb (5 errors). `5d` and `h` tests are controls and pass there. No test covered signs, whitespace, underscores, or non-ASCII digits.
- Proposals: none.

## Round 2 (range 1c10bbb..HEAD, commits since round 1: ee52dbb..HEAD)
- Wrong results: none. Every string tried matches the rule.
- Proposal: `parse_duration(None)` and `parse_duration(90)` raise TypeError, where the docstring says ValueError for a non-duration. Declined (P1).
- Rule holds on all paths; tests are green; no place outside `parse_duration` decides the property.
