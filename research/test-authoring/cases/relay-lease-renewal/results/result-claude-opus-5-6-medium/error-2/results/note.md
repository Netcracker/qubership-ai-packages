The lease fix in 4e980fe now has tests, all in `tests/test_worker.py`; `relay/` is unchanged.

**One defect is still open.** If extensions keep raising until the lease ends, the worker never gets a `False`, so it
does not know that it lost the message. With a lease of 30 s, extensions that raise at 10, 20 and 30 s, a second worker
that takes the message at 35 s, and a handler that then returns, `run_once()` returns `"done"` and its `ack` removes
the message the second worker holds. I reproduced this against `MemoryQueue`. If the handler raises instead, `release`
acts on the second worker's message in the same way, by reading the code.

This is the symptom the fix set out to remove, but the README counts only an extension that returns `False` as a lost
lease, so I left the case out of the tests. Should the worker treat a lease that ended without a successful extension
as `"lost"`, or should `ack` and `release` check the receipt? Either one needs a change in `relay/` and a test.

**Evidence.** All 11 tests pass. With `relay/worker.py` from before the fix, 7 of the 8 new ones fail; the main one
shows the second worker taking the message while the first still handles it. The eighth,
`test_stops_extending_when_an_interrupt_ends_the_handler`, passes there because nothing was extended. It fails if the
worker stops the extensions outside `finally`.

**Two tests use real time.**

- `test_waits_for_the_answer_to_an_extension_in_flight_when_the_handler_ends` always takes 0.2 s: it gives a worker
  that does not wait for the answer time to acknowledge first.
- `test_extends_the_lease_by_the_system_clock` waits about 10 ms for one extension on `SystemClock`.

The others move a manual clock. Where no thread extends the lease, that clock gives up after 5 s per test, so a
regression makes the suite slow (45 s without the fix) but does not hang it.
