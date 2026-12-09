import unittest

from shop.catalog import Catalog


class CatalogTest(unittest.TestCase):
    def test_get_known_sku(self):
        catalog = Catalog({"AB-100": ("Mug", 900)})
        self.assertEqual(catalog.get("AB-100"), ("Mug", 900))

    def test_get_unknown_sku(self):
        self.assertIsNone(Catalog({}).get("ZZ-1"))


if __name__ == "__main__":
    unittest.main()
