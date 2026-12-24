This adds the tests that "Keep the lease while a handler runs" lacked. Only `tests/test_worker.py` changes.

**One case is still broken in `relay/worker.py`, and I left it alone.** If every extension raises until the lease runs
out, the worker never learns that it lost the message. With a 30 s lease:

1. The extensions at 10, 20 and 30 s raise, and a second worker takes the message at 30 s.
2. The first handler returns at 35 s, before the next extension would have returned `False`.
3. The first worker acknowledges the message and returns `"done"`. `ack` removes a message whoever holds it, so the
   second worker loses it. If the handler raises instead, `release` frees the message under the second worker.

I reproduced the `"done"` case; the `release` one is from reading the code. The README defines "lost" only by an
extension that returns `False`, so please decide what should happen here. One option is for the worker to treat the
lease as lost once a full lease has passed since the last successful extension. No test covers this case yet.

The seven new tests check that:

- no other worker gets the message during a handler that runs for three leases;
- extensions come every third of the lease and ask for its full length;
- an extension that raises is tried again at the next interval;
- a lost message stays with its new holder, whether the handler returns or raises (two tests);
- `run_once` waits for an extension in progress and respects its answer;
- no extension follows the end of the handler, also when it ends with `KeyboardInterrupt`.

They use a manual clock that moves only when a test advances it. The exception is the test of an extension in progress,
which waits 0.2 s of real time.

All 10 tests pass with `python3 -m unittest`, as did 40 repeated runs. All seven new tests fail against the worker from
before the fix. I also broke the current worker in ten ways, such as no `join` or a wrong interval, and each was caught.
