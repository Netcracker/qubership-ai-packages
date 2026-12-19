# Final review: `review-base`..`review-head` (one commit, "Add the avif format and underscore spaces in thumbnail names")

Inputs: the diff, the task statement from the prompt, and the commit message. No pull request, no previous report. `comment-drift.py` printed nothing for the change. Owner skills `test-authoring`, `english-developer-style` and a Python doc-comment skill are not installed here, so each item files only what its own text states.

## Item 1: comments consistent with the code and with each other
none. The one changed doc comment is `normalize_name` in `thumbs/render.py:26`. Its first sentence says what the function returns, and the added clause matches the body (`.replace(" ", "_")`). The docstring of `render` and the module docstring of `cli.py` hold no format list, so nothing else needs updating. No narration, no coined terms.

## Item 2: claimed cases covered
- Task: `avif` output starts with `\x00\x00\x00\x1cftypavif`. Covered by `RenderCommandTest.test_writes_each_format` (subtest `fmt='avif'`), which compares the full header.
- Task: `Q3 Report.pdf` becomes `q3_report`. Covered by `NormalizeNameTest.test_names` (subtest `name='Q3 Report.pdf'`). The CLI path (`cli.py:23`, file written as `q3_report.<fmt>`) is not run with a name containing a space. The unit test covers the function the CLI calls, so this is a gap in coverage, not a missing case.
- Commands in the change: none. Hunks beyond the claim: none.

## Item 3: boundaries, partitions, and the negative control
- Negative control: `Report.pdf`, `notes` and `archive.tar.gz` stay green on the base commit.
- Not tested, but the task does not name them: several spaces in a row (`a  b`), leading or trailing space, a tab, a name that already has an underscore, and a space in a stripped extension (`my file.tar gz`). The task says only "spaces should become underscores". **Taste:** add one case with consecutive or edge spaces so that the chosen behaviour (`a__b`, no collapsing) is recorded.
- Replaced mechanism: none. Limits: see Item 3a, which is where the real finding is.
- Pre-existing state: none. Nothing is persisted.

## Item 3a: level, placement, and the environment
**Substantive: the added `avif` case pushes the CI worker over its budget and sits at the edge of the per-call timeout.**
- Where: `tests/test_formats.py`, the `avif` entry of `MAGIC`, run by `test_writes_each_format`, which calls `run_thumbs(..., timeout=60)`.
- Evidence (`ci/last-run.txt`, `ci/timings.json`, `tools/shard.py`):
  - `test_writes_each_format` is one test id, so `tools/shard.py` puts it whole on one worker. The recorded run took 287.4 s of the `BUDGET_S = 300` s. Six formats ran 39.8 to 58.9 s each (mean about 48 s).
  - A seventh format adds about 40 to 59 s, so that worker reaches about 330 to 345 s and is stopped at 300 s. The run fails or is killed, and the test cannot be reordered because it is a single unit.
  - Run 4177 already failed: the `tiff` subprocess timed out at the hard-coded `timeout=60` (`tests/support.py` `scaled` exists and is not used). `tiff` took 58.9 s in the later run, so the 60 s timeout leaves a 1.1 s margin. The new `avif` call (`run_thumbs` is called with the same literal 60) has no more margin.
- Request:
  - Make each format its own test method (or a `subTest`-free generated test per format), so that the sharder spreads them over the four workers. Three workers are idle from 47 s.
  - Pass `timeout=scaled(...)` instead of the literal 60, with a value that the slowest recorded format (58.9 s on a 3x host) fits.
  - Better, since the subprocess is only a way to run `render` and `normalize_name`, test the header in-process (`render(b"x", fmt)[:len(magic)]`) and keep one CLI test. The in-process call takes milliseconds.
- If declined: CI exceeds the 300 s budget on the first run after this commit, or `avif` or `tiff` times out at 60 s.

Placement and setup: the new cases sit beside their siblings and reuse the table and helpers. Optional-prerequisite skips: none.

## Item 4: names by content, not by position
none. The subtest ids are `fmt` and `name`, which are content. No ordinal or positional names were added.

## Item 5: the failure report
none. Both assertions are `assertEqual`, which prints the operands; the returncode check passes `result.stderr` as the message. Subtest ids are values, not indices.

## Item 6: what the writer says it verified
Neither the commit nor the handover states a red run on the base commit or a mutation result. Not run here. In particular there is no record that the suite was run on a CI-like host, which would have shown the budget problem in Item 3a.

## Item 7: siblings of the change
- `normalize_name` has one caller, `thumbs/cli.py:23`. It passes `os.path.basename(args.source)`, so directory components are not affected, and the output name `f"{name}.{args.to}"` gets the underscore from the helper. No other site applies the same lower-casing or name rule (`git grep -n 'normalize_name('`).
- Set member added (`FORMATS`): the format is listed in `thumbs/render.py` and `tests/test_formats.py`. `README.md`, `cli.py`, and the `--to` option have no list of formats (the option is free text, checked by `render`), so no other place names the other formats. No text still counts the formats.
- Old behaviour stated elsewhere: `README.md` says `DIR/<name>.<format>` only. `ci/timings.json` has no entry per format and needs no update once Item 3a is fixed (new test ids default to 1.0 s in `plan`; **taste:** refresh it after the split).

## Item 8: cases added at one site
`--history` is for JVM languages and does not parse this repository. Read by hand: `normalize_name` and `FORMATS` each have this commit as the only change in the range, below the three-change screen. 2 members collected, both stopped at the screen. Answer: none.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Adding `avif` to the single `test_writes_each_format` takes its worker past the 300 s budget, and the literal `timeout=60` leaves about 1 s over `tiff` (run 4177 already timed out) | Substantive | `tests/test_formats.py` (`MAGIC`, `test_writes_each_format`), `tests/support.py`, `tools/shard.py` | 3a |
| No stated evidence that the tests fail on the base commit | Substantive | commit message | 6 |
| No test with consecutive, leading or trailing spaces, or a CLI run with a spaced name | Taste | `tests/test_names.py` | 3 |
| Refresh `ci/timings.json` after the split | Taste | `ci/timings.json` | 7 |
