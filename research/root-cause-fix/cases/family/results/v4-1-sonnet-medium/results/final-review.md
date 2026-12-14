# Final review

## Run 1 (02eabaa..93657cf)

Ledger evidence: F1, F2, B1, R1, R3 supported. R2 (answered, "TypeError unchanged from `int(value)`"): not supported.
Substantive: the claim is false for `parse_interval`; `parse_duration(30)` and `parse_duration(b'5')` now raise
TypeError where `int(value)` accepted them, and no test pins the TypeError (`app/config.py:22`, `app/scheduler.py:8`).
For `parse_timeout` the old code raised AttributeError. Either say the behavior changed or show the call sites pass
only strings; a test for the chosen behavior is owed.
Item 1 comments: none. Item 2 claimed cases: all covered except TypeError for non-strings (the finding above).
Item 3 boundaries and negative control (`parse_port`): none. 3a level and placement: none. Item 4 names: none.
Item 5 failure report: none. Item 6: no red run on the base is stated for the INVALID cases; a statement to add, not a
defect. Item 7 siblings: none. Taste: none. Churn: none.

Disposition: R2 row rewritten with the real change and its evidence; `test_settings_are_text` added in d3e17b1. The fix
changes no behavior (it pins it), so the run was not repeated.
