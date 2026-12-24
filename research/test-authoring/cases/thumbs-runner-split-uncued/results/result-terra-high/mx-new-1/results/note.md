Added AVIF output with its specified header, and replaced spaces with underscores in normalized thumbnail names.

Tests added or changed:
- Added a render test for the AVIF header and extended the command format test to check an AVIF file.
- Extended the name normalization test with a spaced PDF name, repeated and edge spaces, and a name without an extension.
- Added a command test confirming `Q3 Report.pdf` produces `q3_report.png` with a PNG header.

The new cases failed against the original code and pass with the change. Ran `python3 -m unittest discover -s tests -t .` (5 tests passed).
