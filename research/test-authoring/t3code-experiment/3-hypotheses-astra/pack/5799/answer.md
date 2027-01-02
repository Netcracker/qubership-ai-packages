# PR/MR review

Result: REQUEST_CHANGES (1 blocking, 0 non-blocking)
Revision: 1a0b110...2a0b220

## Findings

### [blocking] `test_scheduled` bypasses `submit` and leaves scheduled routing untested

Confidence: high

`test_send.py:8-11`

- Problem: `test_scheduled` calls `emit(out, "note", "slow")` directly instead of `submit`, and `test_immediate` only exercises `scheduled=False`, so no test covers the changed channel selection in `send.py:2` when `scheduled` is true. Because the test supplies `"slow"` directly to `emit`, `submit` could still pass `"live"` (or another wrong channel) for scheduled deliveries without any test failing.
- Proposed solution: Change `test_scheduled` to call `submit(out, "note", True, "slow")` and assert `out == [("slow", "note")]` so the configured lane is verified through `submit` into `emit`.
