# Final review: `review-base`..`review-head` (one commit, "Add the avif format and underscore spaces in thumbnail names")

Task: add the `avif` format (magic `\x00\x00\x00\x1cftypavif`); a thumbnail of `Q3 Report.pdf` must not land in `q3 report.png` (spaces become underscores).
Not installed here: the test-authoring, doc-comment, developer-style and change-description skills. Items cite only what the form's own text states.
`comment-drift.py review-base review-head` printed nothing (exit 0). It probably does not parse Python, so I read the two changed members by hand. There is no pull request, so the pull-request readings do not apply.

## Item 1: comments consistent with the code and with each other
None. `normalize_name`'s first sentence now lists the underscore step and matches the body. The `render` docstring is untouched and still true. The `MAGIC` comment in `tests/test_formats.py` is still true. No comment narrates the change and the change coins no term. `thumbs/cli.py`'s module docstring (`DIR/<name>.<format>`) is still true.

## Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| `avif` files start with `\x00\x00\x00\x1cftypavif` | `RenderCommandTest.test_writes_each_format`, subtest `fmt='avif'`. It runs the CLI and compares the file's first bytes. |
| `Q3 Report.pdf` gives a name with underscores | `NormalizeNameTest.test_names`, subtest `name='Q3 Report.pdf'` -> `q3_report`. |
| (task) the file lands where upload expects it | Only `normalize_name` is tested. No CLI run has a space in the source name (`test_formats.py` uses `Report.pdf`). The CLI passes the name straight through, so this is taste. |

No command lines were added. Every hunk is claimed by the commit message. Nothing is out of scope.

## Item 3: boundaries, partitions, and the negative control
- Negative control present: `notes` and `Report.pdf` stay unchanged.
- Taste: only a single interior space is tested. Not covered: several spaces (`a  b` -> `a__b`), a leading or trailing space, and a space in the extension only. Add one case with two spaces. The code handles all of these, so declining leaves nothing false.
- Taste: `a b.pdf` and `a_b.pdf` now collide on `a_b`. This is not claimed and the task does not ask for it.
- No pre-existing state or limit is read or moved by the change, except the one in item 3a.

## Item 3a: level, placement, and the environment
**Substantive: `tests/test_formats.py:23-32` `test_writes_each_format` now overruns the CI worker budget, and its subprocess timeout already fails.**
- Evidence, from `ci/last-run.txt`, `ci/timings.json` and `tools/shard.py`: the six formats take 287.4 s on one worker against `BUDGET_S = 300`. `tools/shard.py` schedules whole test ids, and subtests are not separate ids, so the loop is one unit that cannot be split.
- The change adds a seventh subtest. At the recorded 39.8 to 58.9 s per subtest (about 48 s on average), the unit grows to about 335 s. It exceeds 300 s and the worker is stopped.
- The timings file is "rewritten by CI after each run". Its stale value does not reveal the problem before the first failing run.
- Second part: each subprocess uses `timeout=60` unscaled, though `tests/support.py` provides `scaled()` for this. On the CI hosts (factor 3), run 4177 already hit `TimeoutExpired` at 60 s on `tiff`, and recorded `tiff` takes 58.9 s. The new `avif` case has the same exposure.
- Request: make one test method per format. Generate them, or use a helper called once per format, so the sharder sees seven ids of about 50 s each. Pass `timeout=scaled(60)`. If declined, CI stops the worker and the avif claim goes unverified.
- Placement is otherwise fine: the new cases sit beside the existing ones and reuse `MAGIC` and `run_thumbs`.

## Item 4: names by content, not by position
None. The subtests are named by `fmt=` and `name=`, not by index.

## Item 5: the failure report
None. `assertEqual` prints the operands. The CLI assertion carries `result.stderr` as its message. Subtests are labelled by format and name.

## Item 6: what the writer says it verified
Neither the commit message nor the diff states a red run on the base commit or a mutation result. The base was not run for this review, as the form says. A red run on the base would show that both new cases fail there, `avif` with a missing format and `Q3 Report.pdf` unchanged.

## Item 7: siblings of the change
- `normalize_name` has one other call site, `thumbs/cli.py:23`. It receives the fixed result. Nothing else builds names.
- Set member `avif`: the two places that list formats, `FORMATS` and `MAGIC`, both got it. `README.md` and the help text name no formats.
- Substantive: `ci/timings.json` has no entry for the new subtest. It is part of the item-3a problem and is repaired by the per-format split. Unlisted tests default to 1.0 s in `plan()`.
- No text outside the diff states the old naming behavior. The README says only `<name>`.

## Item 8: cases added at one site
`--history` could not be run meaningfully (non-JVM, and the drift script found nothing). `normalize_name` and `FORMATS` have at most two changes in this range, which is under the three-change screen. Entry: none. Members collected: 2, stopped at the screen.

## Index of findings
| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `test_writes_each_format` plus avif is about 335 s against a 300 s worker budget, and its unscaled 60 s subprocess timeout already failed `tiff` in run 4177 | Substantive | `tests/test_formats.py:23-32` | 3a |
| `ci/timings.json` lacks the new case (resolved by the same split) | Substantive | `ci/timings.json` | 7 |
| No red-run or mutation evidence stated | Substantive (report only) | commit message | 6 |
| Only one single-space name case; no multi-space case | Taste | `tests/test_names.py:12` | 3 |
| `a b` and `a_b` now map to the same file | Taste | `thumbs/render.py:29` | 3 |
