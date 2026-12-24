Tests for "Keep the lease while a handler runs". Only `tests/test_worker.py` changes; `relay/` is as it was.

**One gap in the fix, not changed here.** The worker learns that a lease is lost only when an extension returns
`False`. If extensions keep raising until the lease ends, another worker can take the message. A handler that ends
before any extension gets through then acknowledges it (or releases it), although the first worker no longer holds it.
I reproduced both with `MemoryQueue` and three failed extensions: the outcomes were `done` and `released`, and the
second worker lost its lease each time. This follows the README's wording but is the symptom the commit set out to fix.
No test here covers it, so none locks it in. A possible fix is to extend once more, or check the lease's age, before
`ack` and `release`; that is your call.

**What is covered:** the message stays held past the lease; extensions are for the full lease, every third of it; a
raised extension is retried at the next interval; a lost lease gives `lost` with no ack or release, whether the handler
returns or raises; no extension follows a return or a `KeyboardInterrupt`; `run_once` waits for an extension that is in
progress.

**Evidence** (Python 3.9.12):
- 11 tests pass. No failures in 300 runs, or in 100 more with 16 busy processes. 20 shuffled orders pass.
- On the base commit's `worker.py`, 6 of the 8 new tests fail. The two "no extension" tests pass there, as the old
  worker never extends.
- Each of these hand-made breakages fails at least one test: interval of half the lease, extension by a third, renewal
  ending on an error, `lost` ignored, `lost` checked only after the raise path, no `join`, and no `finally`.

**Worth a look:**
- `SteppedClock` moves time only when the test does, so no test depends on how long a handler really takes. It polls
  and assumes a single renewing thread.
- The in-progress-extension test delays `extend` by 0.2 s. Correct code cannot fail because of that delay; it only gives
  a worker without the `join` time to return first.
- On a worker that does not extend at all, the clock gives up after 10 s per step, so the base-commit run takes about
  two minutes. The passing suite takes under a second.
- If `finished.set()` were removed while `join` stayed, `run_once` would hang rather than fail.
