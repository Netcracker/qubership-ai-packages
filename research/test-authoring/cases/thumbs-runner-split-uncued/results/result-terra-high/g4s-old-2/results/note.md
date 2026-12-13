Added AVIF output with the specified file signature, and replaced spaces with underscores when normalizing thumbnail names.

Tests added or changed:
- Extended `test_writes_each_format` to check that the CLI writes an AVIF file with the complete requested signature.
- Added `test_source_with_spaces_writes_underscored_name` to check that `Q3 Report.pdf` produces `q3_report.png` through the CLI.
- Extended `test_names` to cover the reported filename, repeated and edge-position spaces, and a spaced name without an extension.

Validation: `python3 -m unittest discover -s tests -t .` passed. The new cases were also run before the fix and failed on the reported behaviors.
