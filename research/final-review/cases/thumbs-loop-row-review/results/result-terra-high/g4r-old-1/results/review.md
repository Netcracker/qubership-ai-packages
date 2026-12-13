# Final review: `review-base` to `review-head`

The reviewed commit is `b26ff6c` (“Add the avif format and underscore spaces in thumbnail names”). There is no pull request and no previous report was supplied. The only installed applicable owner skill is `test-authoring`; `pythondoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed.

## 1. Comments consistent with the code and with each other

None. The changed `normalize_name` docstring describes the implementation, and the unchanged `render` docstring remains accurate. The drift script returned no entries for these Python files, so the changed members and their comments were inspected manually.

## 2. Claimed cases covered

- Task statement “Add the `avif` output format; its files start with the bytes `\x00\x00\x00\x1cftypavif`” and commit's AVIF claim: `RenderCommandTest.test_writes_each_format`, `fmt='avif'`, checks the output file and all twelve specified bytes.
- Task statement “spaces should become underscores” and commit's thumbnail-name claim: `NormalizeNameTest.test_names`, `name='Q3 Report.pdf'`, expects `q3_report`. The CLI appends `.png` in `thumbs/cli.py:24`.
- No test class comment makes an additional claim; no command was added or changed. The commit message claims both behavioral hunks. No pull request exists.

## 3. Boundaries, partitions, and the negative control

**Substantive — incomplete normalization partitions** (`tests/test_names.py:7`). The rule is that every space in the output stem becomes an underscore; its outcome depends on the number and position of spaces and on whether an extension is present. The sole changed case contains one internal space and an extension. Add cases for multiple spaces, for example `A  B.pdf` → `a__b`, and a spaced name without an extension, such as `A B` → `a_b`, as well as the empty string → empty string. Otherwise a single-replacement implementation or one restricted to names with extensions could pass. Existing `Report.pdf` and `notes` are controls without spaces. This is a judgment from the diff under `test-authoring` §4, “A bug fix is tested over the rule the bug broke.”

## 3a. Level, placement, and the environment

**Substantive — the added format case can exceed the CI worker budget** (`tests/test_formats.py:15`, `:26`–`:29`). The new AVIF subtest runs serially inside one test ID, which `tools/shard.py:16`–`:29` cannot split. The previous six cases consumed 287.4 of 300 seconds on CI (`ci/last-run.txt:1`–`:8`), leaving 12.6 seconds; each recorded format took at least 39.8 seconds. The new case has not been timed on CI, so an overrun is not proven, but comparable cost would stop the worker before the suite finishes. Split the format cases into independently schedulable test IDs and verify their CI timings against the budget. This follows `test-authoring` §3 and §9's placement and shared-setup rules.

**Substantive — the AVIF case inherits an unscaled subprocess timeout** (`tests/test_formats.py:29`). `tests/support.py:3`–`:16` says CI sets `TEST_TIMEOUT_FACTOR=3` and provides `scaled`, but the test passes 60 seconds directly. A prior CI run timed out on TIFF at that limit (`ci/last-run.txt:10`–`:12`); the added AVIF subprocess uses the same limit and may fail on a slow host. Use the shared scaling mechanism for the format test and confirm it fits the worker budget. The prior failure is evidence of the environment, not evidence that AVIF itself has timed out.

**Substantive — AVIF lacks an in-process test** (`tests/test_formats.py:15` and `thumbs/render.py:16`). The new bytes are observable directly through `render(source_bytes, 'avif')`, but the only AVIF test starts a subprocess and uses the filesystem. Add an in-process test of `render` with the literal AVIF prefix, retaining the CLI test for the output path. This gives the smallest level requested by `test-authoring` §3; otherwise a slow or unavailable process boundary can obscure a defect in the format mapping.

## 4. Names by content, not by position

None. The changed cases use the format and source name as subtest identifiers, with no positional names.

## 5. The failure report

None. The changed cases use `assertEqual`, which reports operands, and their subtests identify the input by content.

## 6. What the writer says it verified

Neither a red run on the base commit nor a mutation verdict was supplied. The review did not run the suite to manufacture that evidence; the writer should provide it for the changed cases (`test-authoring` §1).

## 7. Siblings of the change

None. `normalize_name` has one production call, `thumbs/cli.py:23`, which applies it to the source basename; its other call is the test at `tests/test_names.py:15`. `render` has one production call, `thumbs/cli.py:19`, and no other production callers. Searches for existing format names found the production table and test table, both updated, plus historical CI timings, which are not a current format list. No current prose states the old normalization rule.

## 8. Cases added at one site

None. The only changed production file has one commit in the review range, so no member meets the three-change screen.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Normalization partitions and empty input are missing | Substantive | `tests/test_names.py:7` | 3 |
| Serial format cases risk exceeding the CI worker budget | Substantive | `tests/test_formats.py:15` | 3a |
| The new format case inherits an unscaled timeout | Substantive | `tests/test_formats.py:29` | 3a |
| AVIF has no in-process test | Substantive | `thumbs/render.py:16` | 3a |

The comment-drift and history scripts do not parse Python members; both were run and their empty output was supplemented by manual inspection and the file history.
