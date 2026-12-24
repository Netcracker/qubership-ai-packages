import unittest

from linkkit.links import item_path, search_path, tag_path


class ItemPathTest(unittest.TestCase):
    def test_path_ends_with_the_item_id(self):
        self.assertEqual("/items/7", item_path(7))


class SearchPathTest(unittest.TestCase):
    def test_a_space_in_the_query_becomes_a_plus(self):
        self.assertEqual("/search?q=red+shoes", search_path("red shoes"))


class TagPathTest(unittest.TestCase):
    def test_a_space_in_the_tag_is_percent_encoded(self):
        self.assertEqual("/tags/on%20sale", tag_path("on sale"))


if __name__ == "__main__":
    unittest.main()
