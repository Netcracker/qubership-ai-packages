# Final review: `review-base..review-head` (`a195356`)

Three substantive findings, one taste finding. The implementation in `thumbs/render.py` does what the task asks; the
substantive findings are all about the tests, and the first one breaks CI.

## Item 1: comments consistent with the code and with each other

None. The one changed doc comment, `normalize_name` (`thumbs/render.py:26`), matches its body: lower case, extension
dropped, spaces replaced. The docstring of `render`, the module docstring of `thumbs/cli.py`, and the comment above
`MAGIC` are still true. The change adds no inline comment and coins no term.

## Item 2: claimed cases covered

None. The task statement and the commit message claim the same two cases:

| Claimed case | Test |
| --- | --- |
| `avif` output, starting with `\x00\x00\x00\x1cftypavif` | `RenderCommandTest.test_writes_each_format`, subtest `fmt='avif'`; the expected bytes are a literal equal to the task's |
| `Q3 Report.pdf` gives the name `q3_report` | `NormalizeNameTest.test_names`, subtest `name='Q3 Report.pdf'` |

That the command writes its file under the normalized name is covered by `test_writes_each_format`, which reads
`report.<format>` for the source `Report.pdf`. The change adds or edits no command line, and every hunk is claimed.

## Item 3: boundaries, partitions, and the negative control

**Substantive: no test has a name with more than one space** (`tests/test_names.py:12`). The rule the bug broke is
"every space in the name becomes an underscore". Its axis is the number of spaces, and the tests cover zero
(`Report.pdf`, the control) and one (`Q3 Report.pdf`).

- Untested case: `Q3 Sales Report.pdf`, expected `q3_sales_report`. The code handles it today (read, not run).
- If declined: a change to `replace(" ", "_", 1)` keeps the suite green, and the upload step again rejects names
  with two spaces.
- Request: add the row `("Q3 Sales Report.pdf", "q3_sales_report")` to the table in `test_names`.

The unknown-format control for `avif` exists (`test_unknown_format_exits_with_2`). The change sets no limit and replaces
no mechanism. Not a finding, but a consequence of the requested rule: `Q3 Report.pdf` and `q3_report.pdf` now write to
the same file in one output directory.

## Item 3a: level, placement, and the environment

Both cases sit beside the existing tests of the same unit and use their setup. Two findings concern the CI environment.

**Substantive: the `avif` subtest pushes `test_writes_each_format` past the CI worker budget**
(`tests/test_formats.py:15`, the loop at `:27`).

- CI assigns whole test methods to workers (`tools/shard.py:1`) and stops a worker at `BUDGET_S = 300`
  (`tools/shard.py:13`). All subtests of one method therefore run on one worker.
- Run 4182 took 287.4 s for six formats, which leaves 12.6 s (`ci/last-run.txt:3`). The fastest format took 39.8 s
  and the average is 47.9 s, so seven formats need about 327 to 335 s.
- In the same run, workers 2 to 4 were idle from 47.1 s (`ci/last-run.txt:8`).
- `tools/shard.py` still plans 287 s for the method, because `ci/timings.json` holds the six-format time. The plan does
  not warn about the overrun.
- If declined: the worker is stopped before the last format finishes. `avif` is last in `MAGIC`, so the new case is the
  one that is cut off.
- Request: give each format its own `test_*` method (`test_writes_png`, …, `test_writes_avif`), each calling one shared
  helper that takes the format and its magic bytes. Raising `BUDGET_S` or shortening the list of formats does not fix it.
- Check of the request: I ran `plan` from `tools/shard.py` on the split ids, taking `avif` to cost as much as the
  slowest format (58.9 s, an assumption). The busiest worker gets about 156 s with today's `ci/timings.json`, which
  lacks the new ids, and about 100 s once CI has recorded them.

**Substantive: the `avif` case runs under a fixed 60 s timeout that correct CI runs can outlast**
(`tests/test_formats.py:29`).

- The literal `timeout=60` ignores `TEST_TIMEOUT_FACTOR`, which CI sets to 3. The suite already has the helper for this,
  `scaled` (`tests/support.py:15`), and nothing calls it.
- `tiff` took 58.9 s in run 4182 and hit the 60 s timeout in run 4177 (`ci/last-run.txt:4` and `:11`). The literal
  predates this change, but the change puts one more format under it.
- If declined: `avif` can fail on a slow host with nothing wrong in the code, as `tiff` already did. Splitting the
  method does not help, because the timeout applies to each command.
- Request: pass `timeout=scaled(60)`, and import `scaled`. On CI that is 180 s, still inside the 300 s budget. Do the
  same at `tests/test_formats.py:35`, where the command took 47.1 s.

## Item 4: names by content, not by position

None. The subtests are labelled by format and by source name, and no added text refers to anything by position.

## Item 5: the failure report

None. Both new cases go through `assertEqual`, which prints both values, inside a `subTest` that names the row.

## Item 6: what the writer says it verified

The commit message states no evidence that the new tests can fail: neither a red run on the base commit nor a mutation
verdict. I did not produce that evidence. The suite passes at `review-head` on this machine (3 tests, 0.245 s), which
is only a consistency check and says nothing about CI timing.

## Item 7: siblings of the change

**Taste: no test ties `MAGIC` to `FORMATS`** (`tests/test_formats.py:8`, `thumbs/render.py:5`). The change had to add
`avif` to both by hand. A format added only to `FORMATS` would ship untested with a green suite. An
`assertEqual(set(MAGIC), set(FORMATS))` would report the missing one; if the formats become separate methods, the
helper's table of magic bytes can stay as the thing compared.

Otherwise nothing. `normalize_name` has one production caller, `thumbs/cli.py:23`, which gets the fix for every format.
`FORMATS` has one reader, `render`. No page, help text, or CI file claims to list the supported formats, and none
states that spaces are kept; `README.md:3` and `thumbs/cli.py:1` write only the placeholder `<name>`.

## Item 8: cases added at one site

None. The range has one commit, so no member reaches the three changes needed to be read further.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The `avif` subtest pushes its method past the 300 s worker budget | Substantive | `tests/test_formats.py:15` | 3a |
| The `avif` case runs under an unscaled 60 s timeout | Substantive | `tests/test_formats.py:29` | 3a |
| No test has a name with more than one space | Substantive | `tests/test_names.py:12` | 3 |
| No test ties `MAGIC` to `FORMATS` | Taste | `tests/test_formats.py:8` | 7 |

`comment-drift.py` does not parse Python and listed nothing, so I read the members and their history from the diff and
`git log`; `pythondoc-authoring`, `english-developer-style`, `root-cause-fix`, and `change-description-authoring` are
not installed, so their checks were limited to what the form itself states.
