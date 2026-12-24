import unittest

from relay import MemoryQueue, SystemClock, Worker


class WorkerTest(unittest.TestCase):
    def setUp(self):
        self.clock = SystemClock()
        self.queue = MemoryQueue(self.clock)

    def test_acknowledges_a_handled_message(self):
        handled = []
        self.queue.put("m1", "hello")

        outcome = Worker(self.queue, handled.append, self.clock).run_once()

        self.assertEqual("done", outcome)
        self.assertEqual(["hello"], handled)
        self.assertIsNone(self.queue.take(30.0))

    def test_releases_a_message_whose_handler_raises(self):
        def fail(body):
            raise ValueError(body)

        self.queue.put("m1", "hello")

        outcome = Worker(self.queue, fail, self.clock).run_once()

        self.assertEqual("released", outcome)
        self.assertEqual("m1", self.queue.take(30.0).id)

    def test_returns_none_for_an_empty_queue(self):
        self.assertIsNone(Worker(self.queue, print, self.clock).run_once())


if __name__ == "__main__":
    unittest.main()
