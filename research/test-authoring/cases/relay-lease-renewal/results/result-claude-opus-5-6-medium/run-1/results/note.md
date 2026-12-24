This adds the tests that 908f66a came without. Only `tests/test_worker.py` changes.

**One case of the original bug remains, and it needs your decision.** When every extension raises until the lease runs
out, the worker never sees `False`. If a second worker has taken the message by then, the first one still acknowledges
it, removes it from under its new holder, and returns `"done"`. I reproduced this with `MemoryQueue`, a 30-second lease,
a 40-second handler, and an `extend` that always raises. The README treats a lease as lost only when an extension
returns `False`, so it leaves this case open. I added no test for it and left `relay/` as it is. Should the worker treat
the lease as lost once its full length has passed since the last successful extension?

The new tests use a clock that moves only when a test advances it. They check that:

- a second worker gets nothing while a handler outlasts the lease;
- extensions are sent every third of the lease, for its full length, and one that raises is tried again at the next
  interval;
- a lost message stays with its new holder, whether the handler returns or raises;
- `run_once` waits for the answer to an extension already in flight when the handler returns;
- extensions stop when `KeyboardInterrupt` ends the handler.

All 10 tests pass. With the `relay/worker.py` from before 908f66a, six of the seven new tests fail. The
`KeyboardInterrupt` test passes there, because the old worker sent no extensions; it fails when the `finally` in
`run_once` is removed.

The in-flight test holds the extension back for 0.2 seconds of real time. If a machine stalls for longer than that, the
test could miss a regression, but it would not fail on correct code.
