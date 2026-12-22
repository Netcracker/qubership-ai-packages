Add AVIF output with its specified file header, and replace spaces in normalized thumbnail names with underscores.

Tests:
- Added an AVIF command test that checks the output filename and header.
- Added a command test that checks `Q3 Report.pdf` produces `q3_report.png`.
- Added normalization cases for spaces in a PDF name, repeated and edge spaces, and a name without an extension.
- Split the existing format command test into independently scheduled tests, preserving its six format checks; the prior combined test took 287.4 seconds against a 300-second worker budget. Applied the existing CI timeout scaling to command tests after a 60-second timeout on a slow CI host.

Validation: `python3 -m unittest discover -s tests -t .` passed (10 tests). The new cases were also run before the fix and failed on the expected missing format and filename behavior.
