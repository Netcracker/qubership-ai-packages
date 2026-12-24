"""The key a test command's cached result is stored under."""

import hashlib


def cache_key(command, tool_version, source_digest):
    """Return the key for running ``command`` with ``tool_version`` over sources whose digest is ``source_digest``."""
    digest = hashlib.sha256()
    for part in (command, tool_version, source_digest):
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()
