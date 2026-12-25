Tests for the lease renewal in 41ee77e, which came without any. Only `tests/test_worker.py` changes; `relay/` is as it
was. The commit is on branch `test/lease-renewal`.

**Run:** `python3 -m unittest discover -s tests -t .` on Python 3.9.12: 9 tests pass (3 existing, 6 new), and passed in
30 repeated runs.

**Can they fail?** On scratch copies:

- With `worker.py` from `base`, all 6 new tests fail except the `KeyboardInterrupt` one, which guards a path the fix
  could have broken. That run takes about 40 s, because the manual clock gives up after 5 s when nothing waits on it.
- Ten hand-made breakages of the fixed worker were each caught: no `join`, renewal not stopped on a `BaseException`,
  wrong interval (two variants), wrong extension length, a raising extension ending renewal or counting as lost, and
  "lost" ignored or applied to only one handler outcome. No mutation tool was run.

**Worth a look in the tests:**

- `ManualClock` drives the renewer thread without sleeping through lease time.
- The in-flight extension test holds `extend` for 0.5 s of real time. Correct code always passes; code without the
  `join` could slip through only if the test thread stalled for that long.

**Open defect in the code, not fixed or tested here:** if every extension *raises* until after the lease has ended, the
worker never learns that the lease is lost. In a script with a 30 s lease, `extend` always raising and a 35 s handler,
a second holder took the message, and the first worker still returned `"done"` and acknowledged it. `MemoryQueue.ack`
removes a message whoever holds it, so the new holder lost it. A handler that raised would likewise release the other
holder's lease. This matches the README's wording (only `False` means lost), but it is the symptom the commit set out to
fix. One option is for the worker to treat the lease as lost once a full lease has passed without a successful
extension. That is a behavior change, so I left it for you to decide.
