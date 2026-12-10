"""Read the README template of an export."""
from pathlib import Path


def readme_template(directory):
    return (Path(directory) / "README.tmpl").read_text(encoding="utf-8")
