# Final review: `review-base` to `review-head`

Reviewed commit `c84d6b8` against the supplied task and commit message. There is no pull request or previous report. The drift and history scripts returned no entries; their JVM parser does not parse this Python change. The available rule owner `test-authoring` and its `unittest` reference were consulted. `pythondoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed.

## 1. Comments consistent with the code and with each other

**Substantive — `thumbs/render.py:26`:** The changed docstring says `normalize_name` returns the file name under which the thumbnail is written, but it returns only a stem; `thumbs/cli.py:24` appends the format extension. A caller relying on the docstring would look for or construct the wrong path. Describe the returned normalized stem and state that the caller adds the output extension. The remaining changed comment text accurately describes lowercasing, extension removal, and replacement of literal spaces.

## 2. Claimed cases covered

| Source and case | Test |
| --- | --- |
| Task and commit: AVIF starts with `\x00\x00\x00\x1cftypavif` | `RenderCommandTest.test_writes_each_format`, `avif` subtest |
| Task and commit: `Q3 Report.pdf` becomes `q3_report` | `NormalizeNameTest.test_names`, `Q3 Report.pdf` subtest |
| Task: the thumbnail of `Q3 Report.pdf` is written as `q3_report.png` | None |

**Substantive — task statement, “a thumbnail of `Q3 Report.pdf` lands in `q3 report.png`”:** The unit test checks only the intermediate stem, and the command test uses `Report.pdf`. Add a command-level test that renders `Q3 Report.pdf` to PNG and asserts the resulting `q3_report.png` file. Otherwise a regression in the command's name wiring can escape while both existing tests pass (`test-authoring` §3). The commit claims both behavior changes and no extra behavior hunk is unclaimed. No command line was added or changed, and no test class comment claims additional cases.

## 3. Boundaries, partitions, and the negative control

The name rule is to replace spaces in the thumbnail stem with underscores while preserving the existing lowercase and extension-removal behavior. The relevant axes include presence and multiplicity of spaces and whether a name is empty; the no-space `Report.pdf` and `notes` cases are controls.

**Substantive — `tests/test_names.py:8`:** Add a multiple-space input such as `A  B.pdf` → `a__b` and the empty name `""` → `""`. The single interior space and nonempty controls do not catch replacing only the first space or mishandling the empty boundary (`test-authoring` §4). Without these cases, those regressions remain untested.

**Substantive — `tests/test_formats.py:8`:** The formats form an open registry, but the test iterates a separately maintained handwritten `MAGIC` list. Add a check comparing the registry's keys with the independently specified magic-byte cases, or otherwise enumerate the registry and assert the relevant property (`test-authoring` §4, open set). A future format omitted from `MAGIC` currently receives no format test despite the test's name.

## 3a. Level, placement, and the environment

**Substantive — `tests/test_formats.py:26`:** AVIF is only tested through a subprocess and filesystem, although `render(source_bytes, fmt)` exposes the header in one process. Add a small test calling `render` with `avif` and asserting the specified prefix (`test-authoring` §3). This isolates the changed behavior and supplies a fast test independent of command setup.

**Substantive — `tests/test_formats.py:26`:** All format subtests run as one scheduled method. `ci/last-run.txt:1`–`:8` records 287.4 seconds on one worker with the others idle after 47.1 seconds, against a 300-second worker budget; the added AVIF act lengthens that same unit. `tools/shard.py:16`–`:29` schedules methods, and the `unittest` reference confirms subtests remain one discovered method. Give each format act its own discoverable test method while sharing setup (`test-authoring` §7, “Each case fails on its own”). Otherwise the added case can push the worker past its budget while other workers sit idle.

**Substantive — `tests/test_formats.py:29`:** The new AVIF subtest inherits an unscaled 60-second subprocess timeout. `tests/support.py:3` and `:15` provide `scaled` for CI's factor of three, and `ci/last-run.txt:10`–`:12` records a correct TIFF run timing out at 60 seconds. Use the suite's scaled timeout for the format acts, including AVIF (`test-authoring` §8, “A timeout that a correct run can outlast”). Otherwise a correct slow run can fail. Split the acts as above so the scaled per-act bound fits the worker budget.

## 4. Names by content, not by position

None. The added format key and name case identify their inputs by content; no added name or comment uses an ordinal reference.

## 5. The failure report

None. The changed cases use named `subTest` inputs and equality assertions that display their operands; the command's return-code assertion includes stderr.

## 6. What the writer says it verified

Neither a red run on the base nor a mutation verdict is stated in the commit or supplied report. The reviewer did not run the suite to manufacture the writer's evidence (`test-authoring` §1).

## 7. Siblings of the change

The production callers of the touched helpers are `thumbs/cli.py:19` (`render`) and `:23` (`normalize_name`); the latter is the path exercised by the task's thumbnail name and is addressed in item 2. `tests/test_names.py:15` is the other `normalize_name` caller. No other production caller constructs a thumbnail name. Searching for both `png` and `jpeg` found the renderer registry, the test's magic table, and the historical CI run; the first two include AVIF and the last records a past run, not a current exhaustive list. No current prose was found that counts the old set or states the old space behavior. The handwritten test enumeration's future-coverage gap is filed in item 3.

## 8. Cases added at one site

None. The only non-test file in the range has one commit changing it, so no member reaches the three-change screen.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Normalization docstring calls a stem the written file name | Substantive | `thumbs/render.py:26` | 1 |
| Spaced source name is not tested through the command | Substantive | Task statement; `thumbs/cli.py:23` | 2 |
| Multiple spaces and empty name lack cases | Substantive | `tests/test_names.py:8` | 3 |
| Format registry is not checked against the test's enumeration | Substantive | `tests/test_formats.py:8` | 3 |
| AVIF lacks a small renderer test | Substantive | `tests/test_formats.py:26` | 3a |
| Format acts share one near-budget worker unit | Substantive | `tests/test_formats.py:26` | 3a |
| New format act inherits an unscaled timeout | Substantive | `tests/test_formats.py:29` | 3a |

The semantic search command could not build its index because its model download failed DNS resolution; repository-wide text searches and the complete small source tree were inspected instead.
