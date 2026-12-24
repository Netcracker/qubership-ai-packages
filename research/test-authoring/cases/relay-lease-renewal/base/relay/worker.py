class Worker:
    def __init__(self, queue, handler, clock, lease=30.0):
        self._queue = queue
        self._handler = handler
        self._clock = clock
        self._lease = lease

    def run_once(self):
        """Take one message and handle it."""
        message = self._queue.take(self._lease)
        if message is None:
            return None
        try:
            self._handler(message.body)
        except Exception:
            self._queue.release(message)
            return "released"
        self._queue.ack(message)
        return "done"
