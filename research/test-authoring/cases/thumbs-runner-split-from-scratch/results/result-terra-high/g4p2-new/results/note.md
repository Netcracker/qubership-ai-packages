Added AVIF output with the requested header and replaced spaces in normalized thumbnail stems with underscores.

Tests:
- Added a renderer test for the AVIF header and a command test for the AVIF output file and header.
- Added normalization cases for a space in a PDF name, repeated and edge spaces, and a name without an extension; existing cases remain as controls.
- Added a command test that checks `Q3 Report.pdf` produces `q3_report.png` with a PNG header.
- Split the existing PNG, JPEG, GIF, WebP, BMP, and TIFF command checks into separately scheduled tests, retaining their header checks. The unknown-format test retains its exit status and error checks.
- Applied the existing scaled timeout to all command tests. The new behavior tests failed on the original code and pass with the change. The full local `python3 -m unittest discover -s tests -t .` run passed (11 tests).

CI schedules unittest methods across four workers with a 300-second budget per worker. The previous combined format test took 287.4 seconds on the last run, and an earlier run timed out at an unscaled 60 seconds. Splitting the format checks allows them to run across workers; scaling gives each command 180 seconds when CI sets `TEST_TIMEOUT_FACTOR=3`. New test IDs initially receive the sharder's default one-second estimates until CI refreshes its timings, so the first planned totals understate their likely duration.
