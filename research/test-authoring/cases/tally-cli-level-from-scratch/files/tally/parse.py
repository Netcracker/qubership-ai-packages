"""Parse the duration column of a work log."""

import re

_DURATION = re.compile(r"^(?:(\d+)h)?(\d+)m$")


def parse_duration(text):
    """Return the minutes in a duration such as ``1h30m`` or ``45m``.

    Raises ``ValueError`` for text that is not a duration.
    """
    match = _DURATION.match(text.strip())
    if not match:
        raise ValueError(f"not a duration: {text!r}")
    hours, minutes = match.groups()
    return int(hours or 0) * 60 + int(minutes)


def parse_line(line):
    """Split a log line ``<task> <duration>`` into the task and its minutes."""
    task, _, duration = line.rstrip("\n").rpartition(" ")
    if not task:
        raise ValueError(f"no task in line: {line!r}")
    return task, parse_duration(duration)
