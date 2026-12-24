This adds the missing tests for "Keep the lease while a handler runs". Only `tests/test_worker.py` changes; `relay/` is as it was.

**Open problem in the fix: please look before closing it out.** The worker can still acknowledge a message it no longer holds. It learns of a lost lease only when `extend` returns `False`. If the lease lapses and the handler ends before any extension returns `False`, it acks. I reproduced this with every extension raising for 35 s against a 30 s lease: a second taker got the message, the first worker returned `"done"`, and `MemoryQueue.ack` removed the message from under the new holder. A raising handler would likewise release it. A process pause just before the handler ends should do the same, but I did not run that case. The README only promises `"lost"` after a `False`, so you may consider this intended. I added no test for it, either way.

**What is covered:** a handler outlasting the lease; extensions to the full length every third of it; a retry after a raising extension; `"lost"` for a handler that returns or raises, with the new holder keeping the message; an extension in flight when the handler returns; no extension after `run_once` ends, including on `KeyboardInterrupt`.

**Results** (Python 3.9, `python3 -m unittest discover -s tests -t .`):
- 9 of 9 pass, in 200 repeated runs and in 100 shuffled orders.
- With `relay/` from `base`, five of the six new tests fail (six failures, as one test has two subtests). The one that passes, "no extension after `run_once` ends", has nothing to catch there.
- I broke `worker.py` by hand in nine ways; the tests caught eight. The survivor removes the `return` after `lost.set()`, so extensions continue after a `False`. The README does not say they stop, so I did not pin it.

**Worth knowing when reading the tests:**
- `FakeClock` moves time only when a test tells it to. It still uses a 5 s real-time limit so that a missing or stuck renewal thread cannot hang it. This is why the run against `base` takes about 70 s.
- The in-flight test waits 0.2 s of real time to see that `run_once` has not returned. A very slow host could let a broken worker pass it, but should not fail a correct one.
