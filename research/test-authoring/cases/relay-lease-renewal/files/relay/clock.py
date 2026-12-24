import time


class SystemClock:
    def now(self):
        return time.monotonic()

    def wait(self, event, seconds):
        """Wait until the event is set or the seconds pass, and return whether the event is set."""
        return event.wait(seconds)
