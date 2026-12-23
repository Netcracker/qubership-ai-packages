"""Builds the paths the catalog site serves."""

from urllib.parse import quote, quote_plus


def item_path(item_id: int) -> str:
    """Return the path of an item's page."""
    return f"/items/{item_id}"


def search_path(query: str) -> str:
    """Return the path of the results page for a free-text query."""
    return "/search?q=" + quote_plus(query)


def tag_path(tag: str) -> str:
    """Return the path of the page that lsits the items with a tag."""
    return "/tags/" + quote(tag, safe="")
