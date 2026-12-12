"""Save the operator's notes next to an export."""
from pathlib import Path


def save_notes(directory, text):
    path = Path(directory) / "NOTES.txt"
    with path.open("w", encoding="utf-8") as out:
        out.write(text)
