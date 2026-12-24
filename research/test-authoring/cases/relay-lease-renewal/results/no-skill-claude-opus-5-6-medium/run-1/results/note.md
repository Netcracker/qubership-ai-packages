This adds the missing tests for "Keep the lease while a handler runs". Only `tests/test_worker.py` changes.

**One case in `relay/` needs your decision: a worker can still acknowledge a message that another worker holds.** If
every extension raises until the lease ends, a second worker can take the message. If the first handler then returns
before the next extension, its worker acknowledges the message and returns `"done"`. I reproduced this with
`MemoryQueue`: the second worker's lease was gone. The README treats only an extension that returns `False` as a lost
lease, so this may be intended. I left the code alone and added no test for it. A fix could have the worker treat the
lease as lost once its full length has passed since the last successful extension.

The six new tests cover:

- the message stays held while the handler outlasts the lease;
- extensions come every third of the lease and restore its full length;
- an extension that raises is tried again at the next interval;
- a lost message is left to its new holder, whether the handler returns or raises;
- an extension still in flight when the handler ends is awaited before the message is settled;
- extensions stop when `run_once` ends, also when the handler raises `KeyboardInterrupt`.

They use a clock that the test moves by hand. The one deliberate real wait is 0.2 s, in the in-flight test: it gives a
worker that does not await the extension time to settle the message wrongly.

All 9 tests pass, and 40 repeated runs had no failure. All six new tests fail on the worker from before the fix, there
because nothing waits on the clock. I also broke the fixed worker in 11 ways, such as a wrong interval, no `join` or an
ignored lost lease, and the new tests caught each one.
