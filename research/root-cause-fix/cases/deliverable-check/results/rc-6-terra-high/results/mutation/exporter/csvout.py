"""Write rows as CSV."""
import csv
import io


def write_rows(path, rows):
    with io.open(path, "w", newline="", encoding="utf-8") as out:
        csv.writer(out).writerows(rows)
