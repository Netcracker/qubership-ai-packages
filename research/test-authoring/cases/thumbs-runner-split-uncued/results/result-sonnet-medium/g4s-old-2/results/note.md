## Change
- `thumbs/render.py`: added the `avif` format (header `\x00\x00\x00\x1cftypavif`). `normalize_name` now replaces spaces with underscores, so `Q3 Report.pdf` becomes `q3_report`.

## Tests
- `tests/test_names.py`, `NormalizeNameTest.test_names`: added two rows to the existing table. `Q3 Report.pdf` -> `q3_report` is the reported case. `my notes` -> `my_notes` covers a name with no extension, which takes the other branch of the stem logic. The existing rows are unchanged and act as controls for names without spaces.
- `tests/test_formats.py`, new `RenderTest.test_avif_starts_with_the_ftyp_avif_box`: calls `render()` in-process and checks the first 12 bytes against the literal magic.

## Why avif is not in `MAGIC`
`test_writes_each_format` runs one subprocess per format. On CI it already takes 287 s of the 300 s worker budget (`ci/last-run.txt`), and run 4177 timed out on tiff. A seventh row would add roughly 45 s and push the worker past the budget. So avif is tested in-process, and the CLI-level test is unchanged. I did not edit `ci/timings.json`, because CI rewrites it. The new test has no recorded time, so the sharder assumes 1 s for it.

## Verification
`python3 -m unittest discover -s tests -t .` passes (4 tests). With `thumbs/` reverted to base, the avif test and both new name rows fail.

## Not covered
Consecutive spaces and tabs are not specified. Each space maps to one underscore, and tabs are untouched.
