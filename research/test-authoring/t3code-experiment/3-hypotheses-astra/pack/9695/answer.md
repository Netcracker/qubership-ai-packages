# PR review

Result: APPROVE (0 blocking, 1 non-blocking)
Revision: 1a0b110...2a0b220

## Findings

### [non-blocking] `test_scheduled` does not exercise the scheduled path

Confidence: high

`test_send.py:8-11`

- Problem: `test_scheduled` calls `emit` directly and supplies `"slow"` itself, so it never runs the lane selection that this PR changes in `submit`. If `submit` sent scheduled deliveries to `"live"` again, as it did before this PR, both tests would still pass.
- Proposed solution: Call `submit(out, "note", True, "slow")` in `test_scheduled` and keep the assertion `out == [("slow", "note")]`.
