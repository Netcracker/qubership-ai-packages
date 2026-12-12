Fixed all findings for `fixture/family` #1. `timeout` and `retry_interval` now share one parser for bare seconds and the `s`, `m`, and `h` suffixes (`9beb9f8`, `app/durations.py:6`). Nothing was deferred or excluded, pushed, or posted.

- The new tests reproduce seven behavioral errors on `review-head`. The ownership check flags both old parsers and leaves the port control passing. On `HEAD`, the check passes and all 12 tests pass with `python3 -m unittest discover -s tests -t .`.
- One independent review round found no defects. Final review confirmed the ledger evidence and found one unclear docstring. `486b7ea` fixes that wording as F3 without changing the parser’s executable code; no further review round was needed.
- The diff, plan, ledger, review reports, and before-and-after logs are saved in `results/`, including `results/fix.diff:1` and `results/address-ledger.md:1`.
