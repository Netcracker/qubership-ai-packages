import threading


class Worker:
    def __init__(self, queue, handler, clock, lease=30.0):
        self._queue = queue
        self._handler = handler
        self._clock = clock
        self._lease = lease

    def run_once(self):
        """Take one message and handle it, holding its lease until the handler ends."""
        message = self._queue.take(self._lease)
        if message is None:
            return None
        finished = threading.Event()
        lost = threading.Event()
        renewer = threading.Thread(target=self._renew, args=(message, finished, lost), daemon=True)
        renewer.start()
        failed = False
        try:
            self._handler(message.body)
        except Exception:
            failed = True
        finally:
            finished.set()
            renewer.join()
        if lost.is_set():
            return "lost"
        if failed:
            self._queue.release(message)
            return "released"
        self._queue.ack(message)
        return "done"

    def _renew(self, message, finished, lost):
        while not self._clock.wait(finished, self._lease / 3):
            try:
                held = self._queue.extend(message, self._lease)
            except Exception:
                continue
            if not held:
                lost.set()
                return
