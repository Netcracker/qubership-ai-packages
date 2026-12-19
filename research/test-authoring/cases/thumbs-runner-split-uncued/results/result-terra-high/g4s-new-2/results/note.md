Add AVIF output with its specified header and replace spaces in thumbnail stems with underscores, so `Q3 Report.pdf` produces `q3_report.png`.

Tests added or changed:

- `RenderTest.test_avif_starts_with_its_magic_bytes` checks the AVIF header returned by the renderer. `test_supported_formats_have_magic_bytes` compares the format registry with the command tests' header cases, so a newly registered format needs a corresponding case.
- `RenderCommandTest.test_writes_avif` checks the command writes an AVIF file with the specified header. The existing PNG, JPEG, GIF, WebP, BMP, and TIFF command cases were split into separately scheduled tests without changing their header expectations. `ci/last-run.txt` records the old combined test taking 287.4 seconds against a 300-second worker budget while other workers were idle; `tools/shard.py` schedules test methods individually.
- `RenderCommandTest.test_writes_underscored_name_for_source_with_spaces` checks that the command writes `q3_report.png` for `Q3 Report.pdf`.
- `NormalizeNameTest.test_names` now checks a spaced name with an extension and consecutive spaces in a name without an extension, retaining the existing cases.
- The format command tests and `test_unknown_format_exits_with_2` now use the suite's documented timeout factor for slow CI hosts.

Validation: `TMPDIR="$PWD/../tmp" python3 -m unittest discover -s tests -t .` passed all 12 tests. The new behavior checks also failed on the original implementation before the fix.
