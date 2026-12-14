"""Helpers for the text of blog posts."""


def truncate(text, limit):
    """Return text cut to at most limit characters, ending with "..." when it was cut; limit is at least 3."""
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."
