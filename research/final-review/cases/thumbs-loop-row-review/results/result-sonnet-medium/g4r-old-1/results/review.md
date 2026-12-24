# Final review: `review-base`..`review-head` (2a2e734)

Inputs: the diff (3 files, +6/-2), the task statement, the commit message, and `ci/last-run.txt`, `ci/timings.json`, `tools/shard.py`, `tests/support.py`.
`scripts/comment-drift.py` (plain and `--history`) printed nothing. The one changed member is `normalize_name`, whose doc comment was edited in the same change, so I read it by hand.
`test-authoring` is installed; I read the test sections it owns. No doc-comment skill for Python is installed, so Item 1 files only what its own text states.
I did not run the suite and changed no repository file.

## Item 1: comments consistent with the code and with each other
None. The `normalize_name` doc comment now lists "lower case, extension dropped, spaces replaced by underscores", which matches `stem.lower().replace(" ", "_")`.
The `render` doc comment and the module docstring are unaffected. The README and `cli.py` say `DIR/<name>.<format>` without describing normalization, so they stay true.
No narration of the change, no coined terms, and no unparsable sentences.

## Item 2: claimed cases covered
| Claim | Test |
| --- | --- |
| `avif` output exists, file starts with `\x00\x00\x00\x1cftypavif` | `RenderCommandTest.test_writes_each_format`, subTest `fmt='avif'`. The `MAGIC` entry has all 12 bytes and the test reads `len(magic)` bytes, so the whole prefix is compared. |
| `Q3 Report.pdf` becomes `q3_report` (the thumbnail `q3_report.png`) | `NormalizeNameTest.test_names`, subTest `name='Q3 Report.pdf'`. Only the helper is tested, not the CLI path that writes `q3_report.png`. `cli.py` just calls `normalize_name`, and the existing `Report.pdf` case covers that wiring, so I do not request more. |
| Unknown format still exits 2 | the existing `test_unknown_format_exits_with_2` |

Command lines the change tells someone to run: none added.
Hunks beyond the claim: none.
**Finding 1 (substantive):** the claimed `avif` case is tested, but the CI that runs the test cannot finish it in budget. See Item 3, finding 1.

## Item 3: boundaries, partitions, and the negative control
- **Names.** The control cases are `Report.pdf`, `notes` (no extension), and `archive.tar.gz` (multi-dot). The new case is a name with a space. Untested but not requested: several consecutive spaces, a leading or trailing space, and a space in the extension part. The task says only "spaces become underscores", and the one-line `replace` handles all of them. Tabs and other whitespace are outside the task. Taste only.
- **Formats.** Each format has its own subTest, and the negative control (`svg`) already exists.
- **Limits on the same work (the change adds one more subTest to a test that was near its limit).**
  - The `test_writes_each_format` test runs all formats in one test id. `tools/shard.py` shards per test id, so this test is one unit on one worker.
  - The enclosing limit is `BUDGET_S = 300` per worker (`tools/shard.py`). The last recorded run (`ci/last-run.txt`, run 4182) was 287.4 s for six formats: 41.0, 44.2, 39.8, 52.6, 50.9 and 58.9 s. That leaves 12.6 s of headroom.
  - `avif` adds one more subprocess run of about 40–59 s. The mean of the six is about 48 s, so the test would take about 335 s and the worker would be stopped at 300 s. The other three workers are idle from 47 s on, so the time is wasted rather than needed.
  - The inner limit is `timeout=60` passed to `run_thumbs`. It is not wrapped in `scaled()`, although `tests/support.py` says CI hosts are up to 3× slower and `scaled` exists for this. Run 4177 on a slower host failed with `TimeoutExpired ... timed out after 60 seconds` on `tiff`, and `tiff` is 58.9 s on run 4182. `avif` is a new subprocess under the same fixed 60 s.

**Finding 1 (substantive), `tests/test_formats.py:12-18,27-30`:** adding the `avif` entry to a test that already uses 287 of 300 s pushes the sharded worker over its budget (about 335 s), so CI kills it. If the writer declines, the job that runs this test fails. The request is to split the loop into one test per format, or to generate one test method per format. Then `tools/shard.py` spreads the formats across the four workers, each at roughly 40–60 s. `ci/timings.json` is rewritten by CI, and unlisted ids are planned at 1.0 s, so the first run after the split is mis-planned. The request includes running `python3 tools/shard.py` after the split, or seeding `ci/timings.json` with the per-format times.

**Finding 2 (substantive), `tests/test_formats.py:28`:** `timeout=60` is not scaled by `scaled()`. This is the outer-vs-inner limit issue: on the CI hosts the subprocess time (41–59 s measured, and `tiff` was killed at 60 s on run 4177) is within noise of the fixed 60 s. The new `avif` subprocess is another candidate for the same failure. The request is `timeout=scaled(60)`, so the inner limit follows the documented factor. With the split of finding 1, the scaled per-test timeout remains below the 300 s budget.

## Item 3a: level, placement, and the environment
The name change is tested in-process (`normalize_name`), the smallest level. The `avif` header test must run the CLI, because the CLI writes the file, so no smaller level exists for the file contents; `render` could be tested in-process, but the existing format test already goes through the CLI and the new case follows it. The new cases sit beside their siblings and reuse `MAGIC` and the parameter list, with no copied setup. The test does not need an optional service. See Item 3 finding 1 for the CI job.

## Item 4: names by content, not by position
None. The subTest ids are `fmt='avif'` and `name='Q3 Report.pdf'`, by content.

## Item 5: the failure report
None. The assertions are `assertEqual`, and the return code assertion prints stderr as its message. SubTests carry `fmt` and `name`, not indexes.

## Item 6: what the writer says it verified
Neither the commit message nor the change carries a red run on the base or a mutation verdict. The `avif` case fails on the base through the `unknown format` path (`KeyError` becomes `ValueError`, return 2), and the `Q3_report` case would fail on the base, but the writer states no run. I did not run it.

## Item 7: siblings of the change
- `FORMATS` in `thumbs/render.py` and `MAGIC` in `tests/test_formats.py` are the two lists of formats. Both now have `avif`; `git grep` found no other list (README, help text, or CLI choices; `--to` is free text).
- `normalize_name` has one caller, `thumbs/cli.py:23`. It builds the output path from the normalized name and nothing else builds thumbnail names. No sibling.
- README states `DIR/<name>.<format>` and never described the old lowercase rule, so nothing states the old behavior as current.
- Same-defect search: the CI shard sets (Item 3) are the only other place where the change's growth matters. The other workers are idle, so the fix is the split above.

## Item 8: cases added at one site
`--history` printed no member with three or more changes, so no member was read further: none. `FORMATS` is a table that is the property's own content, not a list of decision cases.

## Findings index
| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The `avif` subtest pushes `test_writes_each_format` to about 335 s against the 300 s per-worker budget; split into one test per format | Substantive | `tests/test_formats.py:27`, `tools/shard.py:15` | 3 |
| `timeout=60` is not scaled by `scaled()`, so slow CI hosts already hit it (`tiff`, run 4177) and `avif` adds another run | Substantive | `tests/test_formats.py:28` | 3 |
| Several consecutive spaces, leading and trailing spaces are not tested | Taste | `tests/test_names.py:12` | 3 |

Not done: the drift script printed nothing for this change, so the comment-drift list was empty. The CI estimate of about 335 s is an extrapolation from the recorded per-format times, not a run.
