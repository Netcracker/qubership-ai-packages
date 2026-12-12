import unittest

from app.config import parse_port


class ParsePortTest(unittest.TestCase):
    def test_port(self):
        self.assertEqual(parse_port("8080"), 8080)


if __name__ == "__main__":
    unittest.main()
