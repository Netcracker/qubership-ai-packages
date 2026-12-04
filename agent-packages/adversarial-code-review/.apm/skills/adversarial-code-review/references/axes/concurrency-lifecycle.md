# Axis: concurrency and resource lifecycle

Is every shared state guarded, and is every resource used only while its owner still guarantees it? The two share a
root cause: a thread, a callback, or a caller acts after the code that made something safe has stopped doing so.
This axis owns resource ownership and release, and blocking that can deadlock; the reliability axis owns timeouts and
retries as limits, the performance axis the throughput that blocking costs, and the telemetry axis the context carried
across a thread boundary.

## Check

- **The threading contract.** For every type the change adds or changes that callers share: is it safe to use from
  several threads, and where does its documentation say so? A changed contract that callers relied on, such as a class
  that was confined to one thread and is now handed to a pool, is a finding.
- **Shared mutable state.** For every field two threads reach, name what guards it. Look for the partial cases: a
  guarded write with an unguarded read, a lock that covers one field of an invariant spanning two, a `volatile` or
  atomic field that makes one access safe but not a check followed by an act.
- **Check, then act.** A lookup followed by an insert, a lazy initialization, an "is it still open" test followed by a
  use.
- **Lock order and blocking under a lock.** Two locks taken in different orders on two paths; I/O, a wait on a future,
  or a callback into the caller's code while a lock is held. Where the change moves work onto a different kind of
  thread, such as a load tester that runs each simulated user on a JVM virtual thread, check what that thread does when
  it blocks while holding a monitor or in native code: it may pin its carrier thread, and a pool sized for the old
  threads deadlocks.
- **Executors and threads.** Who creates each one, who owns it, who shuts it down, and what happens to queued work at
  shutdown. A pool sized by a constant that assumes a machine size is a finding, and so are an unbounded queue and
  unbounded thread creation where the producer can outrun the consumer.
- **Callbacks and futures.** Which thread runs the caller's code, and can slow code there stall the I/O loop? A future
  that drops its exception, one completed twice, a callback that can fire after cancellation.
- **Ownership and release.** For every resource the change creates or hands over (a socket, a connection, a file, a
  buffer, a thread, a timer, a subscription, a native handle), name its owner and where it is released, on the failure
  path too. A resource with two owners or none is a finding, and so is a constructor that fails halfway and leaks what
  it already opened.
- **Close.** Is `close()` idempotent, safe to call while another thread uses the resource, and does it wait or abandon?
  What does a use after close do: throw a clear error, hang, or corrupt state? A database driver that sends a query
  cancel from a timer thread can reach a connection that the caller's thread has closed and returned to a pool, and
  cancel the next user's query.
- **Growth under load.** A retry loop that opens a connection per attempt and does not close the failed one, a cache
  with no eviction, a map keyed by a request with no removal on the failure path, a listener registered and never
  removed, a queue that grows while the consumer is slower than the producer.

Where the ecosystem has a race detector or a concurrency checker (`go test -race`, ThreadSanitizer, a stress test with
a barrier), run it on the changed path, and say whether the tests reached the path: a quiet detector on a path no test
ran shows nothing. Where a race is plausible and unproven, a stress test that reproduces it turns the finding from an
`inference` into a `fact`.

## Not a finding

A type confined to one thread by its contract, and used that way by every caller in the repository, needs no guard.

## Severity

A data race on state that decides a result, a deadlock reachable on a supported configuration, a resource leaked on a
path that runs per request, and a use after close that corrupts state are `major`. An undocumented threading contract
on a new public type, and a leak on a path that runs once per process, are `minor`.
