This adds tests for the lease renewal in 49fd9ae ("Keep the lease while a handler runs"). Only `tests/test_worker.py` changes; `relay/` is untouched.

**What is covered** (9 new tests, using a fake clock so that no test sleeps through a lease):

- A second worker cannot take the message while a long handler runs.
- A long handler that raises still has its message released.
- Each extension is for the full lease, every third of it.
- No extension is sent after `run_once` returns, or after a `KeyboardInterrupt` leaves the handler.
- An extension that raises is tried again.
- A lost lease gives `"lost"`, with no ack or release, whether the handler returns or raises.
- A loss reported by an extension still in flight when the handler ends is counted.

**Results**

- `python3 -m unittest discover -s tests -t .`: all 12 tests pass (Python 3.9.12), and 30 repeated runs all passed.
- With `relay/worker.py` from `base`, 6 of the new tests fail on wrong outcomes, extension records or a second worker taking the message. The other 3 pass there, as `base` never extends. That run takes about 100 s, because the fake clock waits 10 s each time for a renewal thread that does not exist.
- I broke the worker on purpose in eight ways (no join, no stop, no `finally`, wrong interval, hard-coded lease, giving up after a raising extension, ignoring a loss, releasing before checking for a loss). At least one test failed each time.

**One thing to check in review:** the in-flight test sleeps 0.1 s to give a worker without the `join` time to go wrong. Correct code cannot fail because of the sleep, but on a very slow machine a missing `join` could slip through.

**A gap in the code, not fixed or tested here:** a lease lost after the last extension goes unnoticed. I ran a handler that hands the message to a second holder and returns before the next extension: the outcome was `"done"`, and the second holder no longer held the message. `MemoryQueue.ack` and `release` act "whoever holds it", so the first worker can remove or free another worker's message. The same path is open if extensions keep raising until the lease expires. The README only promises `"lost"` when an extension returns `False`, but the commit message describes acknowledging an unheld message as part of the bug. Closing it probably means having `ack` and `release` check the receipt. I can do that as a separate change.
