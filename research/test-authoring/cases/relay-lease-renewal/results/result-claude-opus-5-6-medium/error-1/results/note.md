The lease fix in `cc74e84` now has nine tests, all in `tests/test_worker.py`. `relay/` is unchanged. All 12 tests in
the suite pass, and 40 further runs in a row passed too.

**Open defect, not fixed and not tested:** a worker can still acknowledge a message it no longer holds. If every
extension raises until the lease runs out, `_renew` never gets a `False`, so `lost` is never set. I reproduced it with
a 30 s lease, extensions that always raise, and a handler that takes 35 s. A second holder took the message at 35 s,
then the first worker returned `"done"` and its `ack` removed the message from under that holder.

From reading the code, the same can happen when the process is suspended past the lease and the handler returns before
the renewer thread wakes. The README defines `"lost"` only for an extension that returns `False`, so the intended
outcome here is your decision. One option is for `ack` and `release` to check the receipt; `MemoryQueue` now applies
them "whoever holds it".

**Evidence that the tests can fail**

- With `relay/worker.py` from `base`, seven of the nine new tests fail. The main one shows the reported bug: the second
  worker also returns `"done"`.
- The other two pass on `base`, which sends no extensions. They check that extensions stop after `run_once` returns and
  after a handler raises `SystemExit`. Each fails when the code that stops the renewer thread is removed or no longer
  runs on that path.
- I also made 11 hand edits to the fixed worker, such as a different interval, no retry, no `join`, and ignoring
  `lost`. Each one failed at least one test.

The lease tests use a manual clock, so they do not wait for real time. One test uses `SystemClock` with a 0.3 s lease
to check that extensions are sent in real time; it takes about 0.1 s. Against a worker that never extends, the suite
takes about two minutes, because each wait for the renewer thread gives up only after 10 s.
