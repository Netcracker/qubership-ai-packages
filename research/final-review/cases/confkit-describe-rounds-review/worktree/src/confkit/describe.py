"""Describes what a new configuration changes."""
import enum

from confkit.parser import parse


class Kind(enum.Enum):
    """How a key differs between two configurations."""

    ADDED = enum.auto()
    REMOVED = enum.auto()
    CHANGED = enum.auto()


def describe(old_text, new_text):
    """Return one line per key whose value differs, sorted by section and key."""
    old, new = _flat(parse(old_text)), _flat(parse(new_text))
    return [_line(name, old.get(name), new.get(name))
            for name in sorted(old.keys() | new.keys()) if old.get(name) != new.get(name)]


def _flat(settings):
    return {(section, key): value for section, keys in settings.items() for key, value in keys.items()}


def _kind(old, new):
    if old is None:
        return Kind.ADDED
    return Kind.REMOVED if new is None else Kind.CHANGED


def _line(name, old, new):
    label = ".".join(part for part in name if part)
    kind = _kind(old, new)
    if kind is Kind.ADDED:
        return f"added {label} = {new}"
    if kind is Kind.REMOVED:
        return f"removed {label} (was {old})"
    return f"changed {label} from {old} to {new}"


def main(paths):
    """Print the differences between two files. Return 1 where there are any, else 0."""
    texts = []
    for path in paths:
        with open(path, encoding="utf-8") as stream:
            texts.append(stream.read())
    lines = describe(*texts)
    for line in lines:
        print(line)
    return 1 if lines else 0
