Added AVIF output with the requested file header. Thumbnail names now replace each space in the lowercased source stem with an underscore.

Tests:
- Added `RenderTest.test_avif_starts_with_avif_header` to check the renderer's AVIF header, and `RenderCommandTest.test_writes_avif` to check the command writes an AVIF file with that header.
- Added `RenderCommandTest.test_writes_filename_with_spaces_as_underscores` to check that `Q3 Report.pdf` produces `q3_report.png`.
- Extended `NormalizeNameTest.test_names` with names containing a space, consecutive and edge spaces, and a space without an extension; existing name cases remain covered.
- Split `test_writes_each_format` into independently scheduled PNG, JPEG, GIF, WebP, BMP, and TIFF tests, preserving their header checks. CI's previous run left workers idle while the combined test approached its 300-second budget. The command tests now use the suite's scaled timeout, since a prior CI run timed out at 60 seconds.

Validation: `python3 -m unittest discover -s tests -t . -v` passed all 11 tests. A randomized-order run with seed 12345 also passed. Before the implementation, the AVIF command and space-related regressions failed on the original code.
