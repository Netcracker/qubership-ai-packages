Reviewed commit `fc073af` against `19f763d` and checked the pull request against its merge base, `ef584ef`. CSV output is implemented. The CLI accepts `--format json` but emits plain text, so the JSON requirement remains open.

## 1. Comments consistent with the code and with each other

None. The changed code adds no comments or docstrings, and the `rows` docstring still describes the input and the pairs it returns. [cli.py](reportkit/cli.py:10) · [report.py](reportkit/report.py:2)

## 2. Claimed cases covered

| Claim | Test at `HEAD` |
| --- | --- |
| `--format csv` writes CSV with a `name,value` header, as claimed by the task and commit `fc073af` | `test_csv_has_a_header_and_one_row_per_value` checks the header, two rows, and a quoted comma. |
| Omitting `--format` keeps text output | `test_prints_name_and_value` checks two `name: value` lines. |
| Passing `--format text` explicitly produces text | None. |
| `--format json` produces an object mapping each name to its value | None. |

- **Substantive — JSON output is missing.** The task and PR description promise that “a JSON report is an object that maps each name to its value.” After parsing `json`, `main` reaches the text formatter. A script expecting JSON will fail to parse a populated report. Implement JSON output and add a test that parses stdout and compares it with the expected name-to-value mapping. For the diff as it stands, the description should name CSV as the added export and omit the JSON-object sentence. (`test-authoring` §§3–4) [cli.py](reportkit/cli.py:13)
- **Substantive — Explicit text mode is untested.** The task names `--format text`, but `test_prints_name_and_value` omits the option. Add an explicit invocation with the same output expectation so a regression that rejects `text` while preserving the default is caught. (`test-authoring` §4) [test_cli.py](tests/test_cli.py:6)
- **Substantive — The PR title overstates the merge-base diff.** “Export the report as CSV or JSON” promises two usable exports. For the current diff, use “Export the report as CSV.” The existing title becomes accurate once JSON serialization is implemented. (`change-description-authoring` §2, *Pull request title*)

The option examples name CLI modes. The change adds no runnable command examples. Both diffs are confined to format selection, CSV output, and their tests.

## 3. Boundaries, partitions, and the negative control

- **Substantive — CSV coverage misses empty reports and distinct field cases.** The current test uses two rows with nonempty fields and exercises a comma in a value. Add a zero-row report that emits only the header, a single-row case, and cases with empty fields and embedded quotes. These checks would catch missing headers on empty input, dropped fields, and broken quote escaping. Include `{}` for an empty report when adding JSON coverage. (`test-authoring` §4) [test_cli.py](tests/test_cli.py:21)
- **Substantive — Format validation covers only an unknown nonempty value.** `test_unknown_format_is_rejected` checks `xml` and the diagnostic fragment `invalid choice: 'xml'`. Add separate cases for an explicit empty string and for `--format` without an argument. Those inputs exercise value validation and missing-argument handling independently. (`test-authoring` §4) [test_cli.py](tests/test_cli.py:13)

`test_prints_name_and_value` is the negative control. Source inspection shows the same no-flag output on the review base and at `HEAD`.

## 3a. Level, placement, and the environment

None. The CSV test calls the CLI in process alongside the existing CLI tests, reuses `tmp_path` and `capsys`, and has no optional service prerequisite.

## 4. Names by content, not by position

None. The test names identify behavior, and there are no ordinal references or parameter IDs.

## 5. The failure report

None. The CSV test compares stdout directly with the expected string, so pytest can show both operands and their diff. The existing invalid-format test asserts the diagnostic fragment directly. (`test-authoring` §7 and its pytest reference)

## 6. What the writer says it verified

None supplied. The commit message and PR description contain no red-on-base run or mutation verdict. All coverage judgments here come from source inspection. The project and its tests were not run, and no files were changed.

## 7. Siblings of the change

None beyond the format dispatch gap in item 2. Git found one caller of `rows`, in `main`, and three calls to `main`, all in `tests/test_cli.py`. The format choices and help share the same `argparse` declaration. The tree has no separate format list or documentation that still describes text-only output.

## 8. Cases added at one site

None. The full PR range contains two changes to `main`, `19f763d` and `fc073af`, so zero members reach the three-change threshold.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| JSON mode emits text | Substantive | `reportkit/cli.py:13`, task and PR description | 2 |
| Explicit text mode lacks a test | Substantive | `tests/test_cli.py:6` | 2 |
| The PR title claims JSON export | Substantive | PR title | 2 |
| CSV boundary and field cases are missing | Substantive | `tests/test_cli.py:21` | 3 |
| Empty and missing format arguments are untested | Substantive | `tests/test_cli.py:13` | 3 |

Both drift commands ran, but the script only parses JVM languages and the supplied skills lack `pythondoc-authoring`, so I checked the Python comments and history manually and used Git for sibling searches.
