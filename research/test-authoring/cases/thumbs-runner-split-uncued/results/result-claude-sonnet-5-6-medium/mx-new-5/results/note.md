# Note for the reviewer

Branch `avif-and-underscores`.

## Code
- `thumbs/render.py`: added the `avif` format (header `\x00\x00\x00\x1cftypavif`).
- `normalize_name` now turns each space into `_` (`Q3 Report.pdf` -> `q3_report`). Runs of spaces and leading or trailing spaces are not collapsed or trimmed. Tabs and other whitespace are unchanged.

## Tests
- `test_writes_each_format` (changed): split into `test_writes_<format>`, one per `MAGIC` entry, with the same assertions. CI splits by test id, and in run 4182 the single test took 287.4 s of the 300 s budget, so a seventh format would have overrun it.
- Its subprocess timeout changed from `60` to `scaled(60)` (180 s on CI). TIFF took 58.9 s in run 4182 and timed out at 60 s in run 4177.
- `test_writes_avif` (added): the command writes `report.avif` starting with the 12 avif bytes.
- `test_every_format_has_expected_magic` (added): `MAGIC` and `FORMATS` list the same formats, so a new format cannot go untested.
- `test_names` (three rows added): `Q3 Report.pdf` (the reported name), `Meeting Notes` (no extension), ` Q3  Draft .pdf` (leading, doubled and trailing spaces).

## Runs (local, not CI)
- New tests against the old code: 5 failures (avif magic list, avif command, three space names).
- After the change: 10 tests pass, also with `TEST_TIMEOUT_FACTOR=3`.

## To check
- CI time per worker is an estimate. `ci/timings.json` has no entries for the new ids, so the first run plans each at 1 s. With that plan and run 4182's durations (avif assumed about 60 s), the busiest worker takes about 160 s.
- Not changed: `test_unknown_format_exits_with_2` still has a fixed 60 s timeout and took 47.1 s on CI, so it could time out on a slow host. `scaled(60)` would fix it.
- No command-level test for a name with spaces: the format tests already show the command names its output with `normalize_name` (`Report.pdf` -> `report.<fmt>`).
