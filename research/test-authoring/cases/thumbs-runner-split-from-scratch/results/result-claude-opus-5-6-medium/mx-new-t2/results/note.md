Adds the `avif` format, and `normalize_name` now replaces each space with an underscore, so a thumbnail of
`Q3 Report.pdf` lands in `q3_report.png`, which the upload step should accept.

**Please check the test split.** CI gives each test method to one worker and stops the worker at 300 s.
`test_writes_each_format` ran all six formats in one method and took 287.4 s in run 4182, at 40 to 59 s per format.
A seventh format would have gone over the budget, so each format is now its own method.

Tests:

- `test_writes_<format>` (`png`, `jpeg`, `gif`, `webp`, `bmp`, `tiff`, `avif`) replaces `test_writes_each_format`.
  The assertions are the same, and `avif` is the new case. The methods are generated from the `MAGIC` table, so a new
  format needs only a row there.
- `test_every_format_has_magic_bytes_to_check` is new. It fails if a format is added to `FORMATS` but not to `MAGIC`,
  where it would otherwise go untested.
- `test_names` gains `Q3 Report.pdf` and `Q3 Sales Report.pdf` (more than one space).
- `test_unknown_format_exits_with_2` changes only its timeout.

The avif test, the `MAGIC` check, and both name cases fail without the change to `thumbs/render.py`. All 10 tests pass
locally with it; I have not run them on CI.

On CI:

- The timeout on each command was a fixed 60 s that ignored `TEST_TIMEOUT_FACTOR`. `tiff` hit it in run 4177 and took
  58.9 s in run 4182. It is now `scaled(60)`: 180 s on CI, still 60 s locally.
- `ci/timings.json` has no durations for the new methods, so `tools/shard.py` plans them at 1 s each in the first run.
  Its plan puts at most three formats on a worker, about 100 s plus the unmeasured `avif` time at the recorded
  durations. I left the file alone because CI rewrites it after each run.

Two source names that differ only in a space and an underscore (`a b.pdf`, `a_b.pdf`) now write to the same file, and
the later one overwrites the earlier. Names that differ only in case or extension already did.
