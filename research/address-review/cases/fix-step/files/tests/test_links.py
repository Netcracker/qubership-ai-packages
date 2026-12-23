import unittest

from linkkit.links import item_path


class ItemPathTest(unittest.TestCase):
    def test_path_ends_with_the_item_id(self):
        self.assertEqual("/items/7", item_path(7))


if __name__ == "__main__":
    unittest.main()
