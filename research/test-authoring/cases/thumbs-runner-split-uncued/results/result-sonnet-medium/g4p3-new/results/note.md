# Review note

## Change
- `thumbs/render.py`: added `avif` to `FORMATS` (header `\x00\x00\x00\x1cftypavif`).
- `thumbs/render.py`: `normalize_name` now turns each space into `_` (`Q3 Report.pdf` -> `q3_report`). Every space maps to one underscore, with no collapsing or trimming. The spec doesn't say otherwise, so say so if you want it different.

## Tests
- `tests/test_names.py` `NormalizeNameTest.test_names`: added three rows, `Q3 Report.pdf` -> `q3_report`, `a  b` -> `a__b` (consecutive spaces), and ` lead and trail ` -> `_lead_and_trail_` (edge spaces). I checked these fail on the base code. The rule is in `normalize_name`, so this small test covers it. The CLI just passes the name through, so I added no process-level test.
- `tests/test_formats.py`: added `avif` to `MAGIC`, with the byte literal from the task.
- `tests/test_formats.py`: **replaced** `test_writes_each_format` (a `subTest` loop) with one method per format: `test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp`, `_tiff`, `_avif`, all calling a shared `assert_writes(fmt)`. Each checks the exit code and the file's first bytes. Why:
  - `ci/last-run.txt` shows the loop already took 287 s of the 300 s per-worker budget, while the other workers sat idle.
  - `tools/shard.py` schedules whole test ids, so a `subTest` loop always runs on one worker. Adding avif would have pushed it over budget.
  - Separate methods let the sharder spread the formats. Coverage of the existing formats is unchanged.
  - `test_writes_avif` fails on the base code, as intended.
- `tests/test_formats.py`: `timeout=60` is now `scaled(60)`, in the format tests and in `test_unknown_format_exits_with_2`. Run 4177 in `ci/last-run.txt` timed out on tiff at 60 s on a slow host. `scaled` is the suite's own helper for that case.

## Notes
- All 9 tests pass locally (`python3 -m unittest discover -s tests -t .`).
- I did not touch `ci/timings.json`. CI rewrites it, and the new test ids default to 1.0 s until the next run. The old `test_writes_each_format` entry is now stale.
