Added AVIF output with its specified magic bytes, and replace spaces in thumbnail name stems with underscores.

Tests:
- Added a direct render test for the AVIF magic bytes.
- Extended the format command test to check AVIF output and its header.
- Added a command test confirming `Q3 Report.pdf` produces `q3_report.png` with a PNG header.
- Extended name normalization cases for a space, consecutive spaces, and leading and trailing spaces.

Ran `python3 -m unittest discover -s tests -t .` (5 tests passed).
