# relay

`relay` runs handlers for messages taken from a queue under a lease. `Worker(queue, handler, clock).run_once()` takes
one message, calls the handler with its body, and returns the outcome.

- While the handler runs, the worker extends the lease to its full length every third of that length, from a second
  thread. No extension is sent after `run_once` returns.
- An extension that raises is tried again at the next interval. An extension that returns `False` means that the lease
  is lost and another worker may hold the message: the worker then neither acknowledges the message nor releases it,
  whatever the handler does, and the outcome is `"lost"`.
- A handler that returns has its message acknowledged, and the outcome is `"done"`.
- A handler that raises has its message released for another attempt, and the outcome is `"released"`.
- With no message in the queue the outcome is `None`.

`MemoryQueue` keeps the messages in the process. `SystemClock` is the clock of the machine; the queue and the worker
take any object with the same two methods.

Run the tests with `python3 -m unittest discover -s tests -t .`.
