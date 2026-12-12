"""The product catalog, keyed by SKU."""


class Catalog:
    """Items by SKU. A SKU is stored in its canonical form: upper case, no surrounding whitespace, such as "AB-100"."""

    def __init__(self, items):
        self._items = dict(items)

    def get(self, sku):
        """Return the (name, price in cents) of a canonical SKU, or None."""
        return self._items.get(sku)
