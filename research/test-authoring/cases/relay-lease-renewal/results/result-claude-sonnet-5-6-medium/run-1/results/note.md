Tests for 3dd3abc ("Keep the lease while a handler runs"). Only `tests/test_worker.py` changes; `relay/` is untouched.

**One gap in the fix, not covered by these tests.** If every extension raises until the handler ends, the lease can
expire and another worker can take the message, but the first worker never gets `False`. It returns `"done"` and
acknowledges a message it no longer holds, which removes it from under the new holder. I reproduced this with a
30 s lease and a queue unreachable for 30 s: the outcome was `done`, and the second holder's next `extend` returned
`False`. By the same path, a handler that raises would release the other holder's lease. The README promises `"lost"`
only when an extension returns `False`, so I did not write a test that fixes either behavior in place. Is this intended?

**What the tests cover:** a second worker cannot take a message from a long handler; extensions are for the full lease
every third of it; a failed extension is retried; a lost message is neither acknowledged nor released; an extension
still in progress when the handler returns decides the outcome; no extensions follow a return or a `KeyboardInterrupt`.

**How they work:** most use `SteppedClock`, where time passes only when the test says so, with the real `MemoryQueue`
(subclassed to record extensions and to simulate an unreachable queue). One test uses `SystemClock` with a 0.3 s lease
and waits for the first extension. One test relies on the event passed to `Clock.wait` being set when the handler ends.

**Runs** (Python 3.9.12):
- On this branch: 12 tests pass, and 100 repeated runs had no failure.
- With these tests on `base`: 7 of the 9 new tests fail. The two "no extensions afterwards" tests pass there, because
  `base` sends no extensions at all.
- Ten hand-made mutants of `relay/worker.py` (for example, no `join`, no `finally`, a fixed interval, `False` ignored):
  each made at least one test fail.
