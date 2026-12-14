# retrykit

Helpers for retrying calls.

`retrykit.backoff.delays(base, factor, attempts, cap=None)` returns the delays to sleep before each retry. No delay
exceeds `cap` when it is given.

Run the tests with `python3 -m pytest -q`.
