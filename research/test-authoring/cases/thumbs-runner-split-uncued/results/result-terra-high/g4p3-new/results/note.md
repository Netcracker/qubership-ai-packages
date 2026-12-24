Added AVIF output with the specified magic bytes and replaced spaces in normalized thumbnail names with underscores.

Tests:
- Added `RenderTest.test_avif_starts_with_its_magic_bytes` to check the AVIF header directly.
- Added `RenderCommandTest.test_writes_avif` to check the command writes an AVIF file with that header.
- Added `RenderCommandTest.test_spaces_in_source_name_become_underscores_in_output` to check that `Q3 Report.pdf` produces `q3_report.png`.
- Extended `NormalizeNameTest.test_names` with a spaced name, repeated and edge spaces, and an underscore/hyphen control.
- Split `RenderCommandTest.test_writes_each_format` into individually scheduled PNG, JPEG, GIF, WebP, BMP, and TIFF tests, preserving the existing checks. The previous combined test took 287.4 seconds against a 300-second worker budget in the recorded CI run. Applied the existing CI timeout scaling to format and unknown-format command tests; a recorded TIFF run exceeded the unscaled 60-second timeout.

`python3 -m unittest discover -s tests -t .` passes (11 tests). The new regression checks were also run against the original implementation and failed on the missing AVIF support and retained spaces. CI timing estimates for the newly named tests will be refreshed by CI.
