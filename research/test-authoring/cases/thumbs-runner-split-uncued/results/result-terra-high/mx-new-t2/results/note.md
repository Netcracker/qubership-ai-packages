Added AVIF output with the requested file signature, and replaced spaces with underscores when normalizing thumbnail names.

Tests added or changed:

- Extended `test_writes_each_format` to check that the CLI writes an AVIF file with the specified header.
- Added `test_source_with_spaces_writes_underscored_name` to check that `Q3 Report.pdf` produces `q3_report.png` with a PNG header.
- Extended `test_names` with names containing a single space, repeated and edge spaces, and a name without an extension.

Ran `python3 -m unittest discover -s tests -t .` successfully. The new cases failed against the original implementation before the fix.
