Added AVIF output with the specified magic bytes, and replace spaces in normalized thumbnail stems with underscores.

Tests:
- `RenderTest.test_avif_starts_with_its_magic_bytes` checks the AVIF header in the renderer.
- `RenderCommandTest.test_writes_avif` checks that the command writes an AVIF file with that header.
- `NormalizeNameTest.test_names` now covers the reported name, repeated and edge spaces, and a name without an extension.
- `RenderCommandTest.test_source_with_spaces_writes_underscored_name` checks the actual PNG output path and header.
- Split the existing format command test into independently runnable tests while retaining all six existing format checks. The unknown-format check is unchanged.

`python3 -m unittest discover -s tests -t .` passes (11 tests). The new AVIF and space cases failed against the original implementation before the fix.

CI shards test IDs across four workers with a 300-second budget per worker. The previous combined format test took 287.4 seconds in the last run, so adding another format to it would risk exceeding the budget. Separate test IDs allow CI to distribute the cases. CI sets `TEST_TIMEOUT_FACTOR=3`; the subprocess helper now applies it, addressing the 60-second timeout seen in an earlier CI run. New test IDs initially have default one-second timing estimates, so the current shard plan is provisional until CI records their actual durations; CI itself was not run here.
