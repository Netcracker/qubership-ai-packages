# Final review: `19f763d..fc073af` (`export-formats`), "Export the report as CSV or JSON"

The PR description doubles as the task statement. The PR diff runs from `ef584ef` to `fc073af`. Skills loaded: `final-review`, `test-authoring`, `change-description-authoring` and `english-developer-style`. No doc-comment skill for Python is installed, so item 1 files only what its own text states. `root-cause-fix` doesn't apply because this change is a feature, not a bug fix. There is no previous report.

## Item 1: comments consistent with the code and with each other

**None.** The change adds no doc comment and no inline comment. `main` (`reportkit/cli.py:10`) changed and has no comment. Its only neighbor, `rows` in `reportkit/report.py`, keeps its docstring, and that docstring is still true. No added name or comment introduces a coined term.

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| `--format csv` writes a `name,value` header and one row per value | description; commit `fc073af` | `test_csv_has_a_header_and_one_row_per_value` |
| `--format text` stays the default | description | `test_prints_name_and_value` (no flag given) |
| `--format json` writes an object that maps each name to its value | description; title | **none** |
| An unknown format is rejected | commit `19f763d` (before this change) | `test_unknown_format_is_rejected` |

**Finding 2a (substantive): `--format json` is not implemented.**
- **Where:** the PR description says "Add `--format csv` and `--format json` … a JSON report is an object that maps each name to its value". The code is `reportkit/cli.py:16-22`.
- **What happens:** `FORMATS` accepts `"json"`, but `main` only branches on `"csv"`. `--format json` falls through to the text loop, so the user gets `cpu: 4` lines and exit status 0 where they asked for JSON. No test exercises this.
- **Request:** a JSON branch, for example `json.dump(dict(data), sys.stdout)` plus a newline, and a test beside the CSV test that asserts the exact output. If the task has narrowed to CSV only, instead remove `"json"` from `FORMATS` and correct the description to match.
- **If declined:** the PR ships a documented flag that quietly writes the wrong format, and a script that parses the output fails on the first line.

**Finding 2b (substantive): the title claims JSON.**
- **Where:** the PR title, "Export the report as CSV or JSON".
- **Problem:** the diff from `ef584ef` doesn't make JSON export. The "JSON" part of the title is false unless finding 2a is implemented.
- **Request:** implement 2a, or change the title to "Export the report as CSV".

**Reading the claims the other way:** every hunk in the PR diff is claimed by the title and description, so there is nothing to file. That covers `FORMATS`, the `--format` argument, the unknown-format test and the CSV branch with its test. No hunk changes a version or a dependency, and no command line is documented.

## Item 3: boundaries, partitions, and the negative control

**Finding 3a (substantive): the CSV test misses the empty report and a value containing a double quote.**
- **Where:** `tests/test_cli.py:21-25`.
- **What is tested:** the CSV test varies the report's content but covers only a plain value (`4`) and a value containing the delimiter (`a,b`).
- **What is missing:**
  - **An empty report.** A file with no `name=value` lines should still produce the `name,value` header row the description promises.
  - **A value with a `"`.** Example input `note=say "hi"`, expected output `note,"say ""hi"""`. This is the other character that forces quoting in a file meant for spreadsheets.
- **Request:** one case for each input above.
- **If declined:** a regression in header-only output, or in quote escaping, would pass the suite.

**The `--format` setting:** `text` is covered only as the default, and `json` not at all (see 2a). The JSON test that 2a requests should also cover the empty report, where the expected output is `{}`. Explicit `--format text` is a further partition. Labeled **taste**: it goes through the same code path as the default.

**Negative control:** `test_prints_name_and_value` checks that the text output is unchanged when no format is given. The change doesn't read any state left behind by an earlier version, doesn't replace a mechanism, and doesn't set a limit.

## Item 3a: level, placement, and the environment

**None.** `main` only accepts a path, so the smallest test that can observe the behavior through its interface writes a `tmp_path` file and captures stdout. That is what the neighboring tests do. The new test sits in `tests/test_cli.py` beside them and uses the same setup shape. No optional service is involved.

## Item 4: names by content, not by position

**None.** The test name `test_csv_has_a_header_and_one_row_per_value` names the scenario. No name, comment or message refers to anything by position or ordinal.

## Item 5: the failure report

**None.** The new assertion is a plain `==` on the whole output string, and pytest prints both operands when it fails. There is no wrapped boolean and no parameterized index id.

## Item 6: what the writer says it verified

Neither commit message nor the PR description states a red run on the base commit or a mutation verdict. Both commit bodies are empty. **No evidence is stated** that the CSV test can fail.

## Item 7: siblings of the change

**None beyond finding 2a.**
- The change adds a member to the format set. The only places that list the formats are `FORMATS` (`reportkit/cli.py:7`) and the branch in `main`. There is no help text, README or docs page; `git grep -i -e json -e csv -e format` finds nothing outside `cli.py` and the tests.
- The member missing from the `main` branch is `json`, which is filed under 2a.
- No text outside the diff states the old behavior.

## Item 8: cases added at one site

**None.** The range is `ef584ef..fc073af`, since the merge base was handed over. The only non-test member changed is `main` in `reportkit/cli.py`, which has two changes (`19f763d`, `fc073af`). That is below the screen of three, so no member reached step 3.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `--format json` is accepted but writes text output; the JSON case has no code and no test | Substantive | PR description "a JSON report is an object…"; `reportkit/cli.py:16` | 2 |
| Title claims JSON export the diff does not make | Substantive | PR title "Export the report as CSV or JSON" | 2 |
| CSV test misses the empty report and a value containing `"` | Substantive | `tests/test_cli.py:21` | 3 |
| Explicit `--format text` has no test of its own | Taste | `tests/test_cli.py` | 3 |

The drift script only parses Java, Kotlin, Groovy and Scala, and it printed nothing for this Python change (`comment-drift.py` and `--history`), so I collected the members and their change history by hand with `git diff` and `git log --follow`.
