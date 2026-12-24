import json
import unittest

from stockroom import connect, create_schema, import_batch


class ImportBatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = connect(":memory:")
        cls.addClassCleanup(cls.conn.close)
        create_schema(cls.conn)
        cls.conn.executemany(
            "INSERT INTO items (sku, on_hand) VALUES (?, ?)", [("bolt", 100), ("nut", 40), ("washer", 7)]
        )

    def on_hand(self, sku):
        return self.conn.execute("SELECT on_hand FROM items WHERE sku = ?", (sku,)).fetchone()[0]

    def test_applies_every_line(self):
        result = import_batch(self.conn, "monday", [("bolt", 20), ("nut", -15)])

        self.assertEqual((2, False), result)
        self.assertEqual(120, self.on_hand("bolt"))
        self.assertEqual(25, self.on_hand("nut"))

    def test_queues_a_message_for_the_batch(self):
        import_batch(self.conn, "tuesday", [("washer", 1)])

        payloads = [json.loads(row[0]) for row in self.conn.execute("SELECT payload FROM outbox")]
        self.assertIn({"batch_id": "tuesday", "lines": 1}, payloads)


if __name__ == "__main__":
    unittest.main()
