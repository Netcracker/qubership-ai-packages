# Final review of `19f763d..HEAD` (`fc073af` "Write the report as CSV with --format csv")

**Inputs used:**
- **Task statement:** the pull request description you handed over.
- **Pull request:** the title and description you handed over, with merge base `ef584ef`. I computed the diff from `ef584ef` to `fc073af`.
- **Commit messages:** subject lines only, with no body in either `fc073af` or `19f763d`.
- **Test comments:** the tests have no module or function comments.
- **Previous report:** none.
- **Skills loaded:** `test-authoring` (§3, §4, §7, §9), `change-description-authoring` and `english-developer-style`.
- **Skill not installed:** there is no doc-comment skill for Python docstrings, so item 1 files only what its own text states.
- **Drift script:** `comment-drift.py` parses only Java, Kotlin, Groovy and Scala, and printed nothing in either mode. I found the changed members and their history by hand.

## Item 1: Comments consistent with the code and with each other

The change adds or edits no comment or docstring. `cli.main` changed and has no docstring (`code-changed, no-comment`). `report.rows` and its docstring did not change. The change coins no terms.

One added expression has no comment and a reader could find it arbitrary:

- **`reportkit/cli.py:17`, `csv.writer(sys.stdout, lineterminator="\n")` (substantive).**
  - The `csv` module ends each row with `\r\n` by default, and RFC 4180 asks for CRLF. Choosing `\n` departs from both, and nothing says why.
  - **Request:** a comment that answers "why `\n` rather than the CSV default `\r\n`?" For example, it could say that `sys.stdout` is a text stream that already translates newlines, so `\r\n` would come out as `\r\r\n` on Windows.
  - **If declined:** the next reader may "correct" it back to the default. The only thing that catches that is the literal `\n` in `test_csv_has_a_header_and_one_row_per_value`, and then the reader has to guess which side is wrong.

## Item 2: Claimed cases covered

**Claimed cases** (task statement, commit subjects; tests from any commit count):

| Claimed case | Test |
| --- | --- |
| `--format text` stays the default | `test_prints_name_and_value` (exists at base, no flag) |
| `--format csv` writes the report as CSV | `test_csv_has_a_header_and_one_row_per_value` |
| A CSV report has a `name,value` header row | `test_csv_has_a_header_and_one_row_per_value` |
| `--format json` writes a JSON object mapping each name to its value | **none, and not implemented** |
| `--format` accepts only text, csv or json (`19f763d` subject) | `test_unknown_format_is_rejected` |

**Finding (substantive): the JSON format is a claimed case the change does not cover.**
- **Where:** `reportkit/cli.py:7,13,16-22` and the task statement's words "Add `--format csv` and `--format json`" and "a JSON report is an object that maps each name to its value".
- **What happens:** `FORMATS` includes `"json"`, so argparse accepts `--format json`. But `main` has no JSON branch, so the command falls through to the text loop and prints `cpu: 4`. It exits 0, so a script that parses the output as JSON fails with no hint from `reportkit`.
- **Request:**
  - Implement the JSON branch, for example `json.dump(dict(data), sys.stdout)` plus a newline.
  - Add a test that `--format json` prints `{"cpu": "4", "ram": "16"}`, including a value that needs JSON escaping, such as one containing `"`.
  - Or, if the caller says the task has narrowed to CSV, remove `"json"` from `FORMATS` and correct the title and description (see below).
- **If declined:** the pull request ships a documented option that silently produces the wrong format.

**No commands** in a page, help text or recipe were added or edited.

**The pull request** (diff `ef584ef..fc073af`: `reportkit/cli.py`, `tests/test_cli.py`):
- **Title "Export the report as CSV or JSON":** the "or JSON" part is false against this diff. **Request:** implement JSON as above. Otherwise the title becomes "Export the report as CSV".
- **Description:** the sentences "Add … `--format json` …, so the report can be … parsed by a script" and "a JSON report is an object that maps each name to its value" are false against this diff, because `--format json` prints the text format. This is the same finding as above, read as the task statement. If the task narrows instead, the request is to delete `--format json`, "or parsed by a script", and the JSON sentence.
- **Reading the other way:** every hunk in the diff (the `--format` option, `FORMATS`, the CSV branch and the three tests) is claimed by the title and description or is the test of a claimed change. No unclaimed hunk.

## Item 3: Boundaries, partitions, and the negative control

**Input varied: `--format`.** Its partitions are default, `text`, `csv`, `json` and an invalid value.
- Default is tested, `csv` is tested, and an invalid value (`xml`) is tested on its own.
- Explicit `text` is the same partition as the default.
- `json` has no test. That is filed under item 2.
- The text-default test is the control that stays green on the base commit.

**Input varied: the report contents under `--format csv`.** A plain value and a value that needs quoting (`a,b`) are tested.

**Finding (substantive): the empty report is untested for CSV.**
- **Where:** `tests/test_cli.py:21-25`. The file has no test for a report with no `name=value` lines.
- **Why it matters:** the claimed behavior there is a header row with nothing after it, `name,value\n`. That is the boundary where a header written only alongside data rows, or no output at all, would go unnoticed.
- **Request:** a test that writes an empty file and asserts that the output is exactly `name,value\n`.
- **If declined:** a regression that drops the header on empty input ships.

**Other checks:**
- **State from an earlier version:** none. No persisted format or configuration is read.
- **Existing setting reaching a new consumer:** none.
- **Mechanism replaced:** none.
- **Limit set or moved:** none.
- **Bug fix:** this is a feature, not a bug fix, so the `test-authoring` §4 bug-fix rule does not apply.

## Item 3a: Level, placement, and the environment

None. The new tests call `main` in-process, through `tmp_path`, the same way their neighbor does. They sit beside the existing test in `tests/test_cli.py` with the same shape. The two-line file setup is repeated with the varying input visible, which `test-authoring` §9 (DAMP) allows. There is no helper in the file to reuse, and no optional prerequisite.

## Item 4: Names by content, not by position

None. Every test name says what it covers (`csv_has_a_header_and_one_row_per_value`, `unknown_format_is_rejected`), and nothing refers to a test by its position.

## Item 5: The failure report

None. The tests use plain `assert ==` and `assert ... in ...` under pytest, whose assertion rewriting prints both operands. There are no boolean wrappers, no redundant messages and no index-only parameterized ids.

## Item 6: What the writer says it verified

Neither commit message, nor the pull request description, says whether the CSV test was seen failing before the CSV code was added (on `19f763d`), or reports a mutation check. No evidence that the tests can fail is stated.

## Item 7: Siblings of the change

- **Members of the `FORMATS` set:**
  - `git grep` for `json`, `csv` and `format` finds `FORMATS` (`cli.py:7`), the argparse `choices` that read it, and the format branch (`cli.py:16`).
  - The branch handles `csv`, and everything else falls through to text, so `json` has no handler.
  - That is the defect filed under item 2. It is not filed again here.
  - There are no docs, README or help text that list the formats.
- **Callers of `rows(`:** one, at `cli.py:15`.
- **Text that states the old behavior:** none outside the diff.

## Item 8: Cases added at one site

None. The only member outside the tests that changed in `ef584ef..fc073af` is `cli.main`, with 2 commits (`19f763d`, `fc073af`). It is below the screen of three changes, so no member reached step 3.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `--format json` is accepted but prints the text format, and has no test; title and description claim JSON | Substantive | `reportkit/cli.py:7,16`; PR title and description | 2 |
| Empty report under `--format csv` (header row only) is untested | Substantive | `tests/test_cli.py:21` | 3 |
| `lineterminator="\n"` departs from the CSV default with no comment saying why | Substantive | `reportkit/cli.py:17` | 1 |

Two checks could not be done as the form describes. `comment-drift.py` does not parse Python, so I found the changed members and their history by hand. No Python doc-comment skill is installed.
