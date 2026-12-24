This adds the tests that "Keep the lease while a handler runs" came without, in `tests/test_worker.py`. Nothing under
`relay/` changed.

`ManualClock` moves time only when a test tells it to, so the renewing thread runs against `MemoryQueue` without
waiting out a real lease. The eight new tests cover renewal during a handler longer than the lease, the interval and
length of each extension, a retry after an extension raises, a lost lease (handler returns, handler raises, answer
still in flight when the handler ends), and no extension after `run_once` returns or is interrupted.

**Results** (Python 3.9.12): `python3 -m unittest discover -s tests -t .` ran 11 tests, all passing, and passed in 50
further runs. With `relay/worker.py` from `base`, six of the new tests fail. The two "no extension" tests pass there,
as expected with no renewal at all. I also broke copies of the new worker eight ways (interval, extension length, no
retry, a loss ignored, honoured only when the handler returns, or only when it raises, no `join`, stopping outside
`finally`); each
failed at least one test.

**Limits of the tests**

- The in-flight test sleeps 0.1 s so that a worker that skips `join` has time to get it wrong. A correct worker passes
  however long that takes, but the detection of the missing `join` depends on timing.
- A worker that never signals the renewing thread to stop, yet still joins it, would hang the suite instead of failing
  it; `unittest` has no per-test timeout.

**A gap in the code, not fixed or tested here:** the worker learns of a lost lease only from an extension that returns
`False`. If the lease ends and another worker takes the message, and the handler returns before the next extension,
the outcome is `"done"` and `ack` removes the message from its new holder (`MemoryQueue.ack` removes it whoever holds
it). I reproduced this with a clock that jumps past the lease while the renewing thread never wakes. A stalled process,
or extensions that keep raising until the lease ends, could lead there. The README's wording allows it, but it is the
symptom the commit set out to fix, so it may be worth a follow-up.
