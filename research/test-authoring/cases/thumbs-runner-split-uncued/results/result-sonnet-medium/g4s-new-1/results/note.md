Adds `avif` output and makes `normalize_name` turn spaces into underscores (`Q3 Report.pdf` -> `q3_report`).

**Code** (`thumbs/render.py`)
- `FORMATS["avif"] = b"\x00\x00\x00\x1cftypavif"`.
- `normalize_name` now does `.lower().replace(" ", "_")`. Each space becomes one underscore, with no collapsing or trimming. Only spaces are touched, because the request named only spaces.

**Tests**
- Added `tests/test_render.py::RenderTest::test_avif_thumbnail_starts_with_the_avif_file_type_box`. It is a small in-process test of `render()` against the 12-byte literal.
- Added `tests.test_formats.RenderCommandTest.test_writes_avif`, which checks the CLI end to end.
- Added three rows to `tests.test_names.NormalizeNameTest.test_names`:
  - `Q3 Report.pdf` -> `q3_report`, the reported case.
  - `notes v2` -> `notes_v2`, a name with no extension.
  - `a  b.txt` -> `a__b`, two spaces in a row.
  The three existing rows are unchanged. Together they show that names without spaces are untouched.
- Changed `tests.test_formats.RenderCommandTest`:
  - The single `test_writes_each_format` subTest loop is now one `test_writes_<fmt>` method per format (png, jpeg, gif, webp, bmp, tiff, avif), all calling the helper `assert_writes_format`. The magic bytes are the same as before, written inline.
  - Why: `ci/last-run.txt` shows that loop alone took 287 s of the 300 s worker budget. `tools/shard.py` schedules whole test ids, so all the subtests run on one worker while the other workers sit idle. Adding avif would have pushed it over.
  - Separate methods let the sharder spread them out.
  - The subprocess timeout is now `scaled(60)` instead of a literal 60. Run 4177 timed out on tiff at 60 s on a slow host with `TEST_TIMEOUT_FACTOR=3`.
  - `test_unknown_format_exits_with_2` also uses `scaled(60)`.

**Evidence**
- I ran the new and changed tests on the base commit first, and they failed for the right reasons: `unknown format: avif`, and `'q3 report' != 'q3_report'` (likewise for the other two names).
- All 10 tests pass after the change (`python3 -m unittest discover -s tests -t .`).

**Open points**
- `ci/timings.json` is rewritten by CI. The new test ids have no recorded time yet, so the sharder will assume 1 s each until the next CI run updates it. I did not edit that file.
- I did not run the tests with `TEST_TIMEOUT_FACTOR=3` or on a CI host, so I can't say whether any single format fits the 300 s budget there.
