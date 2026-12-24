"""Builds the paths the catalog site serves."""


def item_path(item_id: int) -> str:
    """Return the path of an item's page."""
    return f"/items/{item_id}"
