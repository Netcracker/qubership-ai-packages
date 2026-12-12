# final-review

## Run 1
- Substantive: `docs/settings.md:9` says "a number" but the parser takes only whole numbers; say so and name rejected forms.
- Taste: uppercase and trailing-whitespace forms untested (`tests/test_durations.py:7`).
- Taste: `review/review.json` F2 `proposed_solution` names `parse_interval`, the fix is in `parse_duration`.
- Taste: older per-setting tests duplicate the table tests.
Ledger: F2 fixed; F1 (earlier round) subsumed. No other decider outside the owner.
