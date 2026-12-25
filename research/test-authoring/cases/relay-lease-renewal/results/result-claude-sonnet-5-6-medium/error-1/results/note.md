This adds tests for 9b1f215 (keeping the lease while a handler runs). Only `tests/test_worker.py` changes; `relay/` is untouched.

**Please look at this first: a worker can still acknowledge a message it no longer holds.** If every extension raises until the lease expires, a second worker or consumer can take the message. `extend` never returned `False`, so the first worker reports `"done"` and calls `ack`, and `MemoryQueue.ack` removes the message "whoever holds it". I reproduced this with a queue whose `extend` always raises: the second holder took the message, the first worker returned `"done"`, and the message was gone. The code matches the README's wording (only `False` means lost), but the commit message describes this kind of acknowledgement as part of the problem being fixed. I did not change the code or add a test that locks in either behaviour.

**What the new tests cover** (`LeaseTest`):
- A second worker gets nothing while a handler runs past the lease.
- Extensions go out every third of the lease, for the full lease length.
- An extension that raises is tried again at the next interval.
- When `extend` returns `False`, the outcome is `"lost"` and the new holder keeps the message, whether the handler returns or raises.
- `run_once` waits for an extension already in flight and acts on its answer.
- No extension is sent after the handler returns or is interrupted by `KeyboardInterrupt`.

**Evidence**
- All 9 tests pass. They also passed in 200 sequential runs and 200 runs made 8 at a time.
- Against the `base` version of `worker.py`, 5 test methods fail, with 6 failures because both `subTest` rows of the lost-lease test fail. The one new test that passes there checks that no extension follows the handler, which is trivially true without renewal. That run takes about 50 s, because the fake clock waits 5 s each time nothing is waiting on it. A passing run takes under a second.
- I made 11 hand-written mutants of the current `worker.py` (interval, lease length, retry, lost handling, join, `finally`), and each one failed at least one test. No mutation tool was run.

**Limits**
- `FakeClock` assumes a single thread waits on it, the renewer of the worker under test.
- The in-flight test watches for 0.2 s that `run_once` has not returned. Correct code cannot fail it, but on a very slow machine a missing `join` might slip through.
- No test lets `SystemClock.wait` time out for real, so renewal on the machine clock is not exercised end to end.
