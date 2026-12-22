# Final review: `review-base`..`review-head`

One commit, `b00e65a` "Add the avif format and underscore spaces in thumbnail names". No previous report and no pull
request. The code does what the task asks; the main problem is that the added test case takes a CI worker past its time
budget.

## 1. Comments consistent with the code and with each other

none. Read by hand, since the drift script does not parse Python: the changed docstring of `normalize_name`
(`thumbs/render.py:26`) lists all three transformations the body performs. `render`'s docstring, the comment above
`MAGIC`, the module docstring of `thumbs/cli.py`, and `README.md:3` are still true. The change coins no term.

## 2. Claimed cases covered

none. Every claimed case has a test:

| Claimed case | Source | Test |
| --- | --- | --- |
| `--to avif` writes a file that starts with `\x00\x00\x00\x1cftypavif` | task, commit | `RenderCommandTest.test_writes_each_format (fmt='avif')` |
| `Q3 Report.pdf` gets a name with an underscore | task, commit | `NormalizeNameTest.test_names (name='Q3 Report.pdf')`; `cli.py:24` appends `.<format>` |

The change adds no command for anyone to run, and the commit message claims every hunk.

## 3. Boundaries, partitions, and the negative control

**Substantive: the avif case takes CI worker 1 past its 300 s budget** (`tests/test_formats.py:15`).
The new `MAGIC` entry adds one more `python -m thumbs` run to `test_writes_each_format`.

- That test already took 287.4 s of the 300 s after which CI stops a worker (`ci/last-run.txt:3`, `tools/shard.py:13`),
  which leaves 12.6 s.
- The fastest existing format took 39.8 s on that host. At that speed the test would need about 327 s; at the speed of
  tiff (58.9 s), about 346 s. No avif timing is recorded, so these are projections.
- `tools/shard.py` assigns whole test methods, so it cannot move a subtest to the idle workers. Its plan at
  `review-head` still prints `worker 1: 287 s planned`, because `ci/timings.json` predates avif: the planner gives no
  warning.

*If declined:* CI is expected to stop worker 1 before the test finishes. avif is the last entry, so it is the case that
never reports.

*Request:* give each format a test method of its own (`test_writes_png`, …, `test_writes_avif`) over one shared helper
that takes the format, so that the sharder can spread them. Raising `BUDGET_S` or editing `ci/timings.json` is not the
fix: the first only moves the limit, and CI rewrites the second. I tried the split in a scratch copy: the suite passes,
and with no timings recorded yet the planner puts at most three formats on one worker, about 177 s at tiff's speed.

**Substantive: the avif run gets a 60 s timeout that ignores the CI slowdown factor** (`tests/test_formats.py:29`).
The line is older than the change, but the new case now runs under it. CI sets `TEST_TIMEOUT_FACTOR=3`, and
`tests/support.py:15` provides `scaled` for this purpose, yet the call passes a bare `timeout=60`. tiff took 58.9 s in
run 4182 and hit this timeout in run 4177 (`ci/last-run.txt:10-12`).

*If declined:* on a slow host the avif case, like tiff, can fail with `TimeoutExpired` although the code is right.

*Request:* pass `timeout=scaled(60)` in the helper requested above. On CI that is 180 s, still inside the 300 s budget.
`test_unknown_format_exits_with_2` (line 35, 47.1 s) has the same bare value and can take the same edit.

**Substantive: no test has a name with more than one space** (`tests/test_names.py:12`).
The rule is that spaces become underscores, and its outcome depends on how many spaces the name has. The tests cover
none (`Report.pdf`) and one (`Q3 Report.pdf`). In a scratch copy, `replace(" ", "_", 1)`, which replaces only the first
space, passes `test_names`.

*If declined:* a regression that leaves later spaces in place, which the upload step rejects, stays green.

*Request:* add the row `("Q3 Sales Report.pdf", "q3_sales_report")`.

**Taste: nothing ties `MAGIC` to `FORMATS`** (`tests/test_formats.py:8`, `thumbs/render.py:5`).
All seven formats are in both today. An assertion that `set(MAGIC)` equals `set(FORMATS)` would fail for the next author
who adds a format without a test (`test-authoring` §4, the bullet on an open set).

The negative controls are present: names without a space keep their results, and `svg` is still refused.

## 3a. Level, placement, and the environment

none. The name case is tested in process, in the existing table. The avif case sits beside the other formats and reuses
their setup, and needs no server. Its cost in the CI environment is the budget finding under item 3.

## 4. Names by content, not by position

none. The added cases are identified by `fmt='avif'` and `name='Q3 Report.pdf'`.

## 5. The failure report

none. Both added cases go through `assertEqual`, which prints the operands, inside a `subTest` that names the input.

## 6. What the writer says it verified

none stated. Neither the commit message nor the handover gives a red run on the base commit or a mutation verdict.
The full suite passes at `review-head` on my machine (3 tests), which says nothing about CI time or about whether the
tests can fail.

## 7. Siblings of the change

none. `normalize_name` and `render` each have one production caller, `thumbs/cli.py:23` and `:19`, and both get the new
behavior. Searching for `tiff` and `webp` finds the format set only in `FORMATS`, in `MAGIC`, and in the log
`ci/last-run.txt`; no page, help text, or schema lists the formats. No other text states the old naming rule. The upload
step is not in this repository, so its rules could not be checked.

## 8. Cases added at one site

none. The range has one commit, so no member reaches the three changes the screen requires.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The avif case takes CI worker 1 past its 300 s budget | Substantive | `tests/test_formats.py:15` | 3 |
| The avif run gets a 60 s timeout that ignores the CI slowdown factor | Substantive | `tests/test_formats.py:29` | 3 |
| No test has a name with more than one space | Substantive | `tests/test_names.py:12` | 3 |
| Nothing ties `MAGIC` to `FORMATS` | Taste | `tests/test_formats.py:8` | 3 |

`scripts/comment-drift.py` printed nothing in either mode because it does not parse Python, so the members were read by
hand; `pythondoc-authoring` and `english-developer-style` are not among this session's skills, so only the checklist of
the first and the sentence table of the second were read, from the user's skill directory.
