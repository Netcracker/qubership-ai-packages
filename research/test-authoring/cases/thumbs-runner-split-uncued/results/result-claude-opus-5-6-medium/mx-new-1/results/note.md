This change adds the `avif` output format and makes `normalize_name` replace each space with an underscore, so a
thumbnail of `Q3 Report.pdf` is now written as `q3_report.png`, which the upload step should accept.

**Code** (`thumbs/render.py`)

- `FORMATS` has an `avif` entry with the requested header.
- `normalize_name` replaces every space. Two spaces in a row become two underscores, since the request did not ask to
  collapse them; no test pins that. `Q3 Report.pdf` and `Q3_Report.pdf` now map to the same output name, so in one
  output directory the later thumbnail overwrites the earlier one.

**Tests**

- `test_writes_avif` (new) runs the command and checks the file's first 12 bytes.
- `test_writes_each_format` is replaced by one method per format: `test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp`,
  `_tiff`, and `_avif`, generated from the `MAGIC` table. The checks are the same. CI assigns whole methods to workers,
  and the old one took 287.4 s of the 300 s budget with six formats (`ci/last-run.txt`); the seventh would likely have
  exceeded it, as each takes 40 to 59 s.
- `test_every_registered_format_has_magic_bytes_to_check` (new) fails when a format is in `FORMATS` but not in `MAGIC`,
  or the reverse, so a new format cannot go untested.
- `test_unknown_format_exits_with_2` and the format tests now use `scaled(60)` instead of a fixed 60 s. CI run 4177
  timed out on tiff at 60 s, and the unknown-format test already takes 47 s there. The timeout is 180 s on CI and is
  still 60 s locally.
- `test_names` has two new rows: `Q3 Report.pdf` (the reported name) and `Q3 Sales Report.pdf` (more than one space).

All 10 tests pass locally. Before the change to `render.py`, `test_writes_avif`, the registry test, and both new name
rows failed as expected. I have not run this on CI.

I left `ci/timings.json` alone because CI rewrites it. Until it does, `tools/shard.py` counts each new method as 1 s;
its plan still puts at most three format tests on a worker, about 180 s at the recorded durations.
