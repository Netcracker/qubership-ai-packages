Tests for 7181f4b, "Keep the lease while a handler runs". Only `tests/test_worker.py` changes; `relay/` and the three existing tests are as they were.

**Covered**
- A handler that outlasts the lease keeps its message.
- The lease is extended to its full length every third of it.
- A raising extension is tried again at the next interval.
- A lost lease gives `"lost"`, whether the handler returns or raises, and the new holder keeps the message.
- `run_once` waits for an extension in progress and heeds its answer.
- No extension follows `run_once`, after a normal return or a `KeyboardInterrupt`.

The tests move a manual clock in step with the renewal thread, so no lease is waited out. One test does wait 0.2 s of real time to see that `run_once` has not returned during an extension.

**Results** (Python 3.9.12, `python3 -m unittest discover -s tests -t .`)
- All 9 tests pass, with no failure in 100 repeated runs or in 20 shuffled orders.
- With the worker from before the fix, five of the new tests fail. The sixth, "no extension after `run_once`", passes, as expected of a worker that never extends. That run takes about 62 s, because the clock waits 5 s of real time for a renewal thread that never comes.
- I broke the worker by hand in 8 ways (interval, extension length, renewing only once, giving up after an error, ignoring a lost lease, checking it only on success, no `join`, stop not in `finally`). At least one test failed each time.

**Open problem in the code, not fixed here**
The worker can still acknowledge a message it no longer holds. It learns of a loss only when `extend` returns `False`. If every extension raises until the lease has ended, and the handler finishes before any call succeeds, the outcome is `"done"`.

I reproduced this: with `extend` always raising and a 31 s handler on a 30 s lease, a second `take` got the message, then the first worker returned `"done"` and `ack` removed it. A renewal thread that is stalled past the lease should end the same way; I did not run that case.

This matches the README's wording about `False`, but not the aim in the commit message. No test asserts either behavior. One possible fix is a last `extend` before `ack` or `release`, treating anything but `True` as lost. `ack` checking the receipt would also close the gap between that check and the `ack`.
