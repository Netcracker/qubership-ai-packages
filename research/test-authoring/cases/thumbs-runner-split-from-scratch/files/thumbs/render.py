"""Render a thumbnail. The real renderer calls an external tool; this one writes a header and the source's digest."""

import hashlib

FORMATS = {
    "png": b"\x89PNG\r\n\x1a\n",
    "jpeg": b"\xff\xd8\xff",
    "gif": b"GIF89a",
    "webp": b"RIFF\x00\x00\x00\x00WEBP",
    "bmp": b"BM",
    "tiff": b"II*\x00",
}


def render(source_bytes, fmt):
    """Return the thumbnail of ``source_bytes`` in ``fmt``; raises ``ValueError`` for an unknown format."""
    try:
        header = FORMATS[fmt]
    except KeyError:
        raise ValueError(f"unknown format: {fmt}") from None
    return header + hashlib.sha256(source_bytes).digest()


def normalize_name(name):
    """Return the file name a thumbnail of ``name`` is written under: lower case, extension dropped."""
    stem = name.rsplit(".", 1)[0] if "." in name else name
    return stem.lower()
