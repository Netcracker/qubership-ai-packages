This adds tests for "Keep the lease while a handler runs", which came without any. The change is one new file,
`tests/test_worker_lease.py`; nothing under `relay/` changed.

**Covered:** a second worker can't take the message while the handler runs; the lease is extended to its full length
every third of it; a failed extension is retried; a lost message is neither acknowledged nor released; `run_once` waits
for an extension in flight; renewal stops when the handler returns or is interrupted.

**Results:** `python3 -m unittest discover -s tests -t .` passes 11 tests (3 existing, 8 new) on Python 3.9.12, with no
failures in 200 repeated runs. The new tests also caught each of 11 deliberate breaks of `relay/worker.py`, and fail
against the worker as it was at `base`.

**Worth knowing when reading:** the tests drive time by hand (`ManualClock`) instead of sleeping.
`SystemClock.wait` timing out for real is therefore not exercised.

**A gap in the fix, not addressed here:** if extensions keep raising until the lease has ended, another worker can take
the message, and the first one never hears `False`. I reproduced this with `MemoryQueue` and an `extend` that always
raises: a handler that returned gave `"done"` and removed the second holder's message, and one that raised gave
`"released"` and dropped the second holder's lease. The code does what the README says, but this is the
double-handling and stale acknowledgement the commit set out to stop. From reading the code, a handler that ends after
the lease expired but before the next extension would do the same. No test here asserts either behaviour. Should this
be a follow-up?

The repository's `.claude/skills` is empty, so no repository skill was applied.
