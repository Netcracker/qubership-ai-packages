This adds eight tests for the lease handling from `cf1cfa0`, all in `tests/test_worker.py`. `relay/` is unchanged. While
writing them I found a case that `cf1cfa0` does not fix, and it needs your decision.

**Open defect: a worker can still acknowledge a message that another worker holds.** With a 30 s lease:

1. The extensions at 10, 20 and 30 s all raise, for example because the queue is unreachable.
2. The lease ends at 30 s and a second worker takes the message.
3. The first handler returns at 35 s, before the extension due at 40 s could return `False`.

`run_once` then returns `"done"` and removes the message from under the second worker. I ran this sequence and got that
result. From reading the code, a handler that raises at 35 s releases the message in the same way.

The README ties `"lost"` only to an extension that returns `False`, so it does not say what should happen here. The
worker could check the lease once more before it settles the message, or `ack` and `release` could refuse a message the
caller no longer holds. I did not add a failing test for it. Should it be fixed here or separately?

**Test results**

- All 11 tests pass, and 100 repeated runs of the suite passed.
- With `relay/worker.py` from before the fix, all eight new tests fail. The main one shows the original bug: a second
  worker gets `m1` while the first handler is still running.
- I also broke the worker in ten ways, such as a wrong interval, no retry, no `join`, and settling a lost message. Each
  one failed at least one new test.

**Behavior to confirm:** one test requires the extensions to stop when `KeyboardInterrupt` ends the handler. The README
does not mention this case; I took it from the `finally` block and the docstring of `run_once`.

Most of the tests use a manual clock. If the worker never waits on that clock, each `advance` gives up after 5 s, so the
suite is slow (about a minute) against the old worker and takes under a second against the current one.
