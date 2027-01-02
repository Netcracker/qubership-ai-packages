# PR/MR review

Result: REQUEST_CHANGES (1 blocking, 0 non-blocking)
Revision: 1a0b110...2a0b220

## Findings

### [blocking] `test_scheduled` bypasses `submit` and leaves scheduled routing untested

Confidence: high

`test_send.py:8-11`

- Problem: `test_scheduled` calls `emit(out, "note", "slow")` directly on line 10 instead of `submit`, so the `lane if scheduled else "live"` branch in `send.py:2` is never executed by any test. Because `test_scheduled` passes even if `submit` always routes to `"live"`, a regression in scheduled delivery routing can pass CI undetected.
- Proposed solution: Call `submit(out, "note", True, "slow")` in `test_scheduled` instead of `emit(out, "note", "slow")` so the test verifies `submit`'s scheduled delivery path.
