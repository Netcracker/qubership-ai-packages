"""Copy the images of an export."""
from pathlib import Path


def copy_asset(src, dst):
    with Path(src).open("rb") as source, Path(dst).open("wb") as target:
        target.write(source.read())
