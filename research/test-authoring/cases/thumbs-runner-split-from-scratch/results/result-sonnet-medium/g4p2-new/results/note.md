**Changes**
- `thumbs/render.py`: new `avif` format (header `\x00\x00\x00\x1cftypavif`); `normalize_name` now turns each space into an underscore (`Q3 Report.pdf` -> `q3_report`).

**Tests**
- `tests/test_names.py::NormalizeNameTest.test_names`: three rows added: `Q3 Report.pdf` -> `q3_report`, `my notes` -> `my_notes` (no extension), `a  b.pdf` -> `a__b` (each space maps separately). Existing rows are unchanged and act as the no-space controls.
- `tests/test_formats.py`: `MAGIC` gains `avif` with the full 12-byte prefix. New `test_writes_avif`.
- `tests/test_formats.py`: **restructured.** `test_writes_each_format` (a subTest loop) is replaced by one test per format (`test_writes_png`, ... `test_writes_avif`) on a shared `assert_writes` helper. Expectations are the same as before. The subprocess timeouts now use `scaled(60)`.
- Seen red on the base code: `test_writes_avif` and the three new name rows fail there (unknown format / spaces kept). The full suite passes locally (9 tests).

**CI**
- CI shards by test id with `tools/shard.py`, and each worker is stopped at 300 s. In run 4182 the single `test_writes_each_format` id took 287.4 s of that budget on one worker while the others sat idle. A seventh format in that loop would have gone past 300 s. Hence the split into one id per format, which lets the sharder spread them.
- The log of run 4177 shows a 60 s subprocess timeout on `tiff` under `TEST_TIMEOUT_FACTOR=3`. The tests passed a literal `timeout=60`, which ignored the factor. They now use `scaled(60)` (180 s on CI).
- `ci/timings.json` is not edited, because CI rewrites it. Until the next CI run the new ids have no recorded time. The sharder plans them at 1 s each, so the first run's split will be uneven and the planned time will be wrong. Each format test still took ~40-60 s on ci-kvm-07, so expect a worker to hold several of them. Check the totals in the first run and in the one after it.
- `results/` is git-ignored. I did not commit it.
