I added tests for the lease change in `tests/test_worker_lease.py` and left `relay/` as it is. There is one gap in the fix that you should look at.

**The gap: a worker can still acknowledge a message it no longer holds.** The worker learns that a lease is lost only when an extension returns `False`. If the lease expires and the handler ends before the next extension, the worker carries on as the holder. With a second holder on `MemoryQueue`:

- handler returns: outcome `"done"`, and `ack` removes the message from under the new holder;
- handler raises: outcome `"released"`, and `release` frees the new holder's lease, so a third worker can take it.

I reproduced both with a throwaway script, using a clock that gives the extending thread no turn before the handler ends. From reading the code, extensions that keep raising until the lease expires lead to the same place. In real use this needs a stall or an outage, but it is the failure the commit message describes.

A last `extend` before `ack` or `release` would narrow the window. Closing it needs `ack` and `release` to check the receipt, as `extend` does. I have not added a test for this, since it would fail on the current code.

**What the tests cover:** extensions every third of the lease and to its full length, the message staying held past the lease, retry after a raising extension, a lost lease (handler returning or raising), and no extensions after the handler returns, raises or is interrupted.

**Results:** all 13 tests pass (`python3 -m unittest discover -s tests -t .`, Python 3.9.12), with no failures in 100 repeated runs. I broke `worker.py` in 10 ways on a scratch copy, and the suite failed for each.

The tests use a hand-driven clock, so they do not exercise `SystemClock.wait` with real delays. `.claude/skills/` is empty, so I used no project skill.
