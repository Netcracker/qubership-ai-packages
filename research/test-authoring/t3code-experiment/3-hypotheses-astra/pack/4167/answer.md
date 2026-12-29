# PR review

Result: APPROVE (0 blocking, 1 non-blocking)
Revision: 1a0b110...2a0b220

## Findings

### [non-blocking] `test_scheduled` does not exercise scheduled routing

Confidence: high

`test_send.py:10`

- Problem: `test_scheduled` calls `emit` with `"slow"` directly, so it never reaches the `lane if scheduled else "live"` choice in `submit`. `emit` is unchanged, so the test would also pass on the base revision, and a regression that sends scheduled deliveries to `"live"` again would leave all tests passing.
- Proposed solution: Call `submit(out, "note", True, "slow")` in this test and keep the existing assertion. Drop the `emit` import, which is then unused.
