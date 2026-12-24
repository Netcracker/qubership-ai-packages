"""Builds the paths the catalog site serves."""


def item_path(item_id: int) -> str:
    """Return the path of an item's page."""
    return f"/items/{item_id}"


def search_path(query: str) -> str:
    """Return the path of the results page for a free-text query."""
    return "/search?q=" + query.replace(" ", "+")


def tag_path(tag: str) -> str:
    """Return the path of the page that lists the items with a tag."""
    return "/tags/" + tag.replace(" ", "%20")
