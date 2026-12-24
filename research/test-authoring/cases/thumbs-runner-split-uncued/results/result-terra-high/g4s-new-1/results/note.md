Added AVIF output with the `\x00\x00\x00\x1cftypavif` header, and changed thumbnail stems to replace spaces with underscores after dropping the extension and lowercasing.

Tests:
- Added `RenderTest.test_format_headers` to check the AVIF header directly, with PNG as a control.
- Added `RenderCommandTest.test_writes_avif` to check the command writes an AVIF file with that header.
- Added `RenderCommandTest.test_writes_name_with_spaces_as_underscores` to check that `Q3 Report.pdf` produces `q3_report.png`.
- Extended `NormalizeNameTest.test_names` with the reported name, consecutive spaces, and leading and trailing spaces; the existing no-space cases remain controls.
- Split `RenderCommandTest.test_writes_each_format` into separate tests for PNG, JPEG, GIF, WebP, BMP, and TIFF, preserving their checks. CI schedules methods individually: the previous combined test took 287.4 seconds against a 300-second worker budget while other workers were idle. Command tests now use the documented CI timeout factor; a previous CI run timed out TIFF at the unscaled 60-second limit.

The new cases failed against the original implementation with the reported symptoms. `python3 -m unittest discover -s tests -t .` passes (11 tests).
