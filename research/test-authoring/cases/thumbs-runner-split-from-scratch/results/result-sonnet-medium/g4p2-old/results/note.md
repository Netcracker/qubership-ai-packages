## What changed
- `thumbs/render.py`: new `avif` format, header `\x00\x00\x00\x1cftypavif`. `normalize_name` now turns each space into an underscore (`Q3 Report.pdf` -> `q3_report`).

## Tests
- `tests/test_names.py` `test_names`: three rows added: `Q3 Report.pdf` -> `q3_report`, `notes final` -> `notes_final` (no extension), `a  b.txt` -> `a__b` (each space becomes one underscore). Existing rows are unchanged. All three fail on the base commit.
- `tests/test_formats.py`:
  - added `test_writes_avif`. It checks the full 12-byte header and fails on the base commit.
  - **Restructured:** `test_writes_each_format` (one test with six subtests) is now one test per format (`test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp`, `_tiff`, `_avif`) over a shared `assert_writes` helper. The expectations are the same as before.
  - The CLI timeout is now `scaled(60)` instead of a bare `60`.
- `test_unknown_format_exits_with_2` is unchanged apart from the `scaled(60)` timeout.

## CI
- `tools/shard.py` shards by test id, and a subtest is not a separate id. The old `test_writes_each_format` took 287.4 s of the 300 s per-worker budget in CI run 4182, so adding an avif subtest (about 50 s there) would have pushed that worker over and got it killed. Splitting into one test per format lets the shard planner spread them over the workers.
- The old bare `timeout=60` ignored `TEST_TIMEOUT_FACTOR=3`. In CI run 4177 the tiff run hit that timeout. `scaled(60)` gives 180 s on CI.
- `ci/timings.json` is not updated. It is written by CI, and the new test ids have no entry, so the planner uses its 1.0 s default for them until the next CI run records real timings. The first run will therefore balance the workers badly, though each format now fits the budget by itself. The old `test_writes_each_format` entry is stale.
- I ran the suite locally only (9 tests, OK). The real renderer was not exercised here, and the local run takes 0.4 s, so the CI timings were not reproduced.
