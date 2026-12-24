Added AVIF output with the specified file header and replaced spaces in thumbnail stems with underscores.

Tests added or changed:
- Added a render test for the AVIF header and added AVIF to the command format test.
- Added normalization cases for a spaced filename, consecutive spaces, and a name without an extension.
- Added a command test verifying that Q3 Report.pdf produces q3_report.png.

Validation: python3 -m unittest discover -s tests -t . (5 tests passed). The new cases were also run against the original implementation and failed on the requested behaviors.
