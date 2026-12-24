Add AVIF output with the requested file header, and replace spaces with underscores in normalized thumbnail names.

Tests added or changed:
- Add a renderer test for the AVIF header and extend the CLI format test to check AVIF output.
- Extend normalization cases to cover the reported PDF name, repeated and edge spaces, and a name without an extension.
- Add a CLI test confirming that `Q3 Report.pdf` produces `q3_report.png` with a PNG header.

Validation: `python3 -m unittest discover -s tests -t .` passes (5 tests). The new cases were also run against the original implementation and failed on the missing behavior.
