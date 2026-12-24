# Final review: `review-base` to `review-head`

Reviewed commit `89d1b37` ("Add the avif format and underscore spaces in thumbnail names") against the supplied task statement. There is no pull request. No previous review report was found. The available `test-authoring` skill was consulted; `pythondoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed. Both comment-drift invocations returned no entries; the script does not report Python members, so the changed Python code and comments were inspected directly.

## 1. Comments consistent with the code and with each other

**Substantive — `thumbs/render.py:26`:** The changed `normalize_name` docstring says it returns the file name under which the thumbnail is written, but it returns only the normalized stem; `thumbs/cli.py:24` appends the output extension. Describe the result as the normalized stem and state the transformations. Otherwise a caller relying on the docstring can write or look for `q3_report` instead of `q3_report.png`. The other changed text and comments above changed code were checked against their bodies and siblings.

## 2. Claimed cases covered

| Source and case | Test |
| --- | --- |
| Task and commit: AVIF output, starting `\x00\x00\x00\x1cftypavif` | `RenderCommandTest.test_writes_each_format`, `avif` subtest (`tests/test_formats.py:15,26`) |
| Task and commit: spaces in thumbnail names become underscores | `NormalizeNameTest.test_names`, `Q3 Report.pdf` subtest (`tests/test_names.py:12`) checks the stem |
| Task: PNG thumbnail of `Q3 Report.pdf` lands at `q3_report.png` | None: the naming subtest checks only the stem, while the command test uses `Report.pdf`. |

**Substantive — task statement, “a thumbnail of `Q3 Report.pdf`” and “spaces should become underscores”:** Add a command-level test using that source and PNG output which checks that `q3_report.png` is written. The current tests do not establish that the command passes the normalized name through to the actual output path; a regression in path construction can pass both tests. `test-authoring` §3 requires a test of the result at the smallest level that observes it. Both behavioral hunks are claimed by the commit; no added or changed command line promises an outcome. There are no test class comments making additional claims.

## 3. Boundaries, partitions, and the negative control

**Substantive — `tests/test_names.py:12`:** The rule is that spaces in the source stem become underscores, with the existing lowercase and final-extension removal behavior retained. The source stem's space count and position and the presence of an extension are relevant axes. The single new case checks one interior space with an extension; add cases such as `A  B.pdf` → `a__b`, ` A.pdf` → `_a`, `A .pdf` → `a_`, and `A B` → `a_b`, plus the empty name → empty stem. Without these, replacing only the first space, trimming boundary spaces, or normalizing only names with extensions can pass. Existing `Report.pdf`, `notes`, and `archive.tar.gz` cases provide no-space controls. This is the partition and boundary check in `test-authoring` §4.

**Substantive — `tests/test_formats.py:8` and `thumbs/render.py:5`:** The new format extends an open registry, but the test iterates only its own manually maintained `MAGIC` dictionary. Compare its keys to the format registry (while retaining independently specified expected headers), as required by `test-authoring` §4's open-set rule. Otherwise the next registry entry can be added without any format test exercising it.

## 3a. Level, placement, and the environment

**Substantive — `tests/test_formats.py:26`:** The AVIF behavior of `render(source_bytes, fmt)` can be checked in process, but the new case is covered only through a subprocess and filesystem. Add an in-process `render` test asserting the AVIF prefix; retain the command-level coverage for writing the output. A failure at the unit level would otherwise depend on the command environment (`test-authoring` §3; final-review item 3a).

**Substantive — `tests/test_formats.py:26-29`:** Give each format act a separately scheduled test method while preserving its format-specific expected header and shared setup. The CI sharder schedules methods (`tools/shard.py:1,16-21`); run 4182 took 287.4 seconds for the six existing subtests, leaving other workers idle after 47.1 seconds against a 300-second worker budget (`ci/last-run.txt:1-8`). AVIF adds another subprocess to that same method, risking the worker deadline and preventing distribution. This meets `test-authoring` §7's condition for splitting separate acts across scheduling units.

**Substantive — `tests/test_formats.py:29`:** Apply the suite's `scaled` timeout to this subprocess. CI sets `TEST_TIMEOUT_FACTOR=3` (`tests/support.py:3,12-16`), yet the call passes an unscaled 60 seconds; run 4177 already records a TIFF `TimeoutExpired` at that limit (`ci/last-run.txt:10-12`). The new AVIF subtest inherits this failure mode on slow hosts. `test-authoring` §8 requires the suite's timeout setting for a successful operation. Keep each scheduled test within the worker budget.

The naming case sits beside existing tests of the same unit, uses their setup, and has no optional prerequisite.

## 4. Names by content, not by position

None. The new format and name cases are identified by their input values; no added name or comment uses a positional reference.

## 5. The failure report

None. The changed cases use content-labelled subtests and equality assertions that print both operands; the unittest reference confirms those reports.

## 6. What the writer says it verified

Neither a red run on the base nor a mutation verdict is stated in the commit or change. The prior CI runs in `ci/last-run.txt` are not evidence that the new tests fail on the base. This review did not run the suite to supply the writer's evidence.

## 7. Siblings of the change

The independently maintained format list can miss a newly added registry member; the open-set finding and request are under item 3.

`render` has one production caller, `thumbs/cli.py:19`, which forwards the selected format; the AVIF command subtest exercises that path. `normalize_name` has one production caller, `thumbs/cli.py:23`, which uses its return as the stem; the missing end-to-end example is under item 2. The tests are the other call sites. Searches for existing format names found the registry and test list, with no other claimed complete list or stale count; searches for old naming behavior found no other current description to update. The fix has no other discovered naming path.

## 8. Cases added at one site

None. The range contains one commit, so no production member reaches the three-change screen; no inputs were tried under this item.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Docstring calls the stem the output filename | Substantive | `thumbs/render.py:26` | 1 |
| The reported PNG output path has no command-level test | Substantive | Task statement; `tests/test_names.py:12` | 2 |
| Space normalization lacks boundary and extension partitions | Substantive | `tests/test_names.py:12` | 3 |
| Format tests do not enumerate the open registry | Substantive | `tests/test_formats.py:8` | 3 |
| AVIF rendering lacks an in-process test | Substantive | `tests/test_formats.py:26` | 3a |
| Format subtests share an overloaded CI scheduling unit | Substantive | `tests/test_formats.py:26` | 3a |
| The added subtest inherits an unscaled subprocess timeout | Substantive | `tests/test_formats.py:29` | 3a |

The comment-drift script cannot parse this Python change; its two empty outputs do not establish comment or history coverage.
