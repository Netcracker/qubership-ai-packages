import threading
from collections import namedtuple

Message = namedtuple("Message", ["id", "body", "receipt"])


class MemoryQueue:
    """A queue in the process; a message is taken again once its lease ends."""

    def __init__(self, clock):
        self._clock = clock
        self._lock = threading.Lock()
        self._bodies = {}
        self._leases = {}
        self._last_receipt = 0

    def put(self, message_id, body):
        with self._lock:
            self._bodies[message_id] = body

    def take(self, lease):
        """Return the first message no one holds, leased for that many seconds, or None."""
        with self._lock:
            for message_id, body in self._bodies.items():
                receipt, ends = self._leases.get(message_id, (None, 0))
                if receipt is None or ends <= self._clock.now():
                    self._last_receipt += 1
                    self._leases[message_id] = (self._last_receipt, self._clock.now() + lease)
                    return Message(message_id, body, self._last_receipt)
        return None

    def extend(self, message, lease):
        """Make the lease end that many seconds from now, and return False where the message is no longer held."""
        with self._lock:
            if not self._holds(message):
                return False
            self._leases[message.id] = (message.receipt, self._clock.now() + lease)
            return True

    def ack(self, message):
        """Remove the message, whoever holds it."""
        with self._lock:
            self._bodies.pop(message.id, None)
            self._leases.pop(message.id, None)

    def release(self, message):
        """Make the message available at once, whoever holds it."""
        with self._lock:
            self._leases.pop(message.id, None)

    def _holds(self, message):
        receipt, ends = self._leases.get(message.id, (None, 0))
        return receipt == message.receipt and ends > self._clock.now()
