# Final review

Reviewed `review-base..review-head`, commit `5fe231ee7391806e3aedd71217dd817f3d110438`, against the supplied task statement. There is no pull request. No previous review report was supplied.

## Comments consistent with the code and with each other

**Substantive — `thumbs/render.py:26`:** The changed docstring calls the result “the file name a thumbnail ... is written under,” but `normalize_name` returns only the stem; `thumbs/cli.py:24` adds the output extension. A caller relying on the docstring could look for `q3_report` rather than `q3_report.png`. Describe the result as the normalized output stem. The Python doc-comment and English developer-style owner skills are not installed, so this check applies the form's own rules.

The changed docstring was checked against the body and the CLI; the drift script produced no Python member entries. No other changed member comments or coined terms were found.

## Claimed cases covered

| Claim | Test |
| --- | --- |
| Task and commit: AVIF output starts with `\x00\x00\x00\x1cftypavif` | `RenderCommandTest.test_writes_each_format`, `avif` subtest |
| Task and commit: spaces in `Q3 Report.pdf` become underscores | `NormalizeNameTest.test_names`, `Q3 Report.pdf` subtest |

The task's resulting `q3_report.png` filename is not exercised through the command; see the placement finding below. The commit claims both behavior hunks; no additional behavior hunk or added command was found. No pull request exists to check.

## Boundaries, partitions, and the negative control

**Substantive — `tests/test_names.py:12`:** The rule is that spaces in the source stem become underscores while the existing lowercasing and extension removal still apply. The test covers one internal space with an extension, and existing rows cover names without spaces, including an extensionless name. It does not cover spaces in an extensionless name (for example `Q3 Report` → `q3_report`), repeated or edge spaces (for example ` A  B.pdf` → `_a__b`), or the empty string (→ `""`). Add cases for these partitions and boundaries; otherwise an implementation that replaces only one space, trims spaces, or handles spaces only when an extension exists can pass. See `test-authoring` §4, “A bug fix is tested over the rule the bug broke,” and its partition and boundary rules.

The existing `Report.pdf` and `notes` cases are controls for names without spaces; existing formats and the unknown `svg` case exercise the other format and rejection paths.

## Level, placement, and the environment

**Substantive — `tests/test_formats.py:15`:** AVIF is tested only by a subprocess and filesystem test even though `render(source_bytes, fmt)` exposes the changed bytes in one process. Add an in-process test of `render` with `avif` and the specified prefix, retaining a command-level test for its file wiring. Otherwise the smallest-level signal is absent. See `test-authoring` §3.

**Substantive — `tests/test_names.py:12`:** The reported outcome is the actual output file `q3_report.png`, but the new case calls only `normalize_name`. Add a command-level case for `Q3 Report.pdf` that checks the output file name. A CLI wiring error that bypasses or alters the normalized stem would pass the current new test. This crosses the filesystem boundary, which the in-process case cannot establish (`test-authoring` §3).

**Substantive — `tests/test_formats.py:15`:** Adding a seventh subprocess to `test_writes_each_format` extends a single test ID that CI cannot shard. `ci/last-run.txt` records 287.4 seconds for the previous six subtests against the 300-second worker budget in `tools/shard.py:12`; the recorded individual cases take 39.8–58.9 seconds. A comparable AVIF run would exceed the remaining 12.6 seconds and the worker can be stopped before the suite finishes. Arrange independently shardable command tests or otherwise keep each worker within budget, and verify the CI-host timing. The current 60-second subprocess timeout also has a recorded prior timeout, but that is an existing issue rather than a new finding.

## Names by content, not by position

None. The added format and name cases are identified by their inputs, not ordinals.

## The failure report

None. The added cases use named subtests and equality assertions that show the compared values.

## What the writer says it verified

**Substantive — commit `5fe231e`:** Neither a red run on the base nor a mutation verdict is stated for the regression cases. Provide the writer's red-on-base output or mutation verdict, so there is evidence that the tests detect the defects (`test-authoring` §1). The review did not run tests to supply the writer's evidence.

## Siblings of the change

None. `normalize_name` has one production call, in `thumbs/cli.py:23`, which uses the normalized stem for the output; `render` has one production call, at `thumbs/cli.py:19`, which passes through the requested format. The format lists naming both `png` and `jpeg` are the renderer and the updated test table; `ci/last-run.txt` is a historical run, not a current format list. The README gives no exhaustive format list or old count.

## Cases added at one site

None. The one commit in the selected range changes `render.py` once, so no non-test member meets the three-change screen; the history drift output lists no members.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Docstring calls a stem a file name | Substantive | `thumbs/render.py:26` | 1 |
| Name normalization misses input partitions and boundaries | Substantive | `tests/test_names.py:12` | 3 |
| AVIF lacks an in-process test | Substantive | `tests/test_formats.py:15` | 3a |
| The reported output filename lacks a command-level test | Substantive | `tests/test_names.py:12` | 3a |
| Another format subtest risks exceeding the CI worker budget | Substantive | `tests/test_formats.py:15` | 3a |
| No red run or mutation verdict is stated | Substantive | commit `5fe231e` | 6 |

The comment-drift script does not parse Python members, so changed and unchanged comments were checked manually.
