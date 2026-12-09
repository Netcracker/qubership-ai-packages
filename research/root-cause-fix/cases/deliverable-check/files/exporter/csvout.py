"""Write rows as CSV."""
import csv
import io


def write_rows(path, rows):
    with io.open(path, "w", newline="") as out:
        csv.writer(out).writerows(rows)
