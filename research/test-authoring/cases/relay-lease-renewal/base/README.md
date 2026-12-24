# relay

`relay` runs handlers for messages taken from a queue under a lease. `Worker(queue, handler, clock).run_once()` takes
one message, calls the handler with its body, and returns the outcome: `"done"` where the handler returned and the
message was acknowledged, `"released"` where it raised and the message was released, and `None` for an empty queue.

`MemoryQueue` keeps the messages in the process. `SystemClock` is the clock of the machine; the queue and the worker
take any object with the same two methods.

Run the tests with `python3 -m unittest discover -s tests -t .`.
