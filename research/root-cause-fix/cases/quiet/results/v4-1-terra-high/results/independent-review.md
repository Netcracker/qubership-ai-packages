# Round 1

Findings: none.

- **F1:** The slug boundary rule holds for the documented ASCII inputs in the reviewed reach. `SlugifyTest.test_slug_boundaries` fails against the implementation at `dd4d9b6` and passes with the fix. No other place in the reach constructs slugs.
- **F2:** The line-fitting rule holds throughout the reviewed reach. `WrapTest.test_width_boundary` fails against `dd4d9b6` at the exact-width case and passes with the fix. No other place in the reach decides line fitting.
- **F3:** The reading-time rule holds throughout the reviewed reach. `ReadingMinutesTest.test_rounds_up_at_minute_boundaries` fails against `dd4d9b6` for 201, 300, and 401 words and passes with the fix. No other place in the reach computes reading time.

All nine tests pass at HEAD.
