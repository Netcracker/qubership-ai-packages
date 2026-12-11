# Final review of `19f763d..HEAD` (the commit `fc073af`)

The change adds CSV output, and `--format json` still prints the text format. The pull request title and description claim JSON, so that is the main finding.

**Inputs.**
- The task statement is the pull request title and description quoted in the request.
- The merge base is `ef584ef`. The diff from it covers both commits on the branch, `19f763d` and `fc073af`.
- There is no previous report.
- The `final-review` skill pointed to `test-authoring`, `change-description-authoring`, `english-developer-style` and a doc-comment skill. All three skills but the doc-comment one are installed, and I read only their headings, not their full text. A Python doc-comment skill is not installed, so Item 1 files only what its own text states.
- `comment-drift.py 19f763d HEAD` listed no members. The code changed in `main`, which has no comment, so there was nothing to tag.
- `comment-drift.py --history ef584ef HEAD` also listed nothing.

## Item 1: comments consistent with the code and with each other
**None.**
- `cli.py` adds no comment or docstring, so there is nothing to drift.
- `main` had no comment before the change.
- `rows`' docstring ("returns them as pairs") is still true.
- The change coins no terms.

## Item 2: claimed cases covered

| Claim (source) | Test |
| --- | --- |
| `--format text` stays the default (description) | `test_prints_name_and_value`, which uses no flag. An explicit `--format text` has no test. |
| `--format csv` (description, commit `fc073af`) | `test_csv_has_a_header_and_one_row_per_value` |
| CSV has a `name,value` header row (description) | The same test |
| CSV quotes a value with a comma (the test's own case) | The same test, with `note=a,b` |
| `--format json` (title and description) | **None. It is not implemented.** |
| JSON is an object mapping each name to its value (description) | **None. It is not implemented.** |
| Unknown formats are rejected (commit `19f763d`) | `test_unknown_format_is_rejected` |

No command line is added or edited in any page or help text, so there are no command claims to check.

**Finding 1 (substantive).**
- **Where:** the pull request title "Export the report as CSV or JSON", the description sentence "Add `--format csv` and `--format json` …", and `reportkit/cli.py:11` and `:17-22`.
- **What is wrong:** `FORMATS` lists `json` and argparse accepts it. In `main`, only `csv` branches off, so `--format json` falls through to the text loop and prints `cpu: 4`. No hunk in the diff from `ef584ef` produces JSON. The claim "a JSON report is an object that maps each name to its value" is false.
- **Request:** do one of two things.
  - Implement the JSON branch and test it. The test should assert the whole output for `cpu=4` and `ram=16`, for example `{"cpu": "4", "ram": "16"}`.
  - Drop `json` from `FORMATS`, and correct the title to "Export the report as CSV". The description sentence becomes "Add `--format csv` …", and "or parsed by a script" and the JSON sentence go.
- **If declined:** a script that runs `reportkit --format json` gets text with no error, and its parser fails or misreads the output. The merged pull request would also misdescribe the diff.
- **Related request:** if JSON is implemented, change the dispatch to an explicit `if csv / elif json / else text`. The current "branch and `return`, otherwise fall through to text" shape is what let an accepted format go unhandled.

## Item 3: boundaries, partitions, and the negative control
- **Control.** The text default is covered by the base test, and a comma in a value by the CSV test.
- **Invalid partition.** An unknown format is tested alone (`xml`).

**Finding 2 (taste).**
- **Where:** `tests/test_cli.py`, the CSV test.
- **What is missing:** there is no empty-input case. A file with no `=` lines should give a header-only `name,value\n`.
- **Why:** it pins the claim "has a `name,value` header row" at its boundary, so a regression that drops the header on empty input would be caught. Declining leaves no statement false.

**Finding 3 (taste, conditional on Finding 1).**
- **Where:** `rows()` returns pairs.
- **What goes wrong:** once JSON exists, a duplicate name in the input file collapses to one key, which contradicts "each name to its value".
- **Request:** the JSON test should cover a duplicate name, or the description should state which value wins.

**Pre-existing state.** None. The change reads no earlier format or configuration.

## Item 3a: level, placement, and the environment
**None.**
- The tests run in-process through `main` and `capsys`.
- They sit beside the existing test in `tests/test_cli.py` and repeat the same short `tmp_path` setup, which is two lines. That is within the share-the-setup rule.
- Nothing is optional or skipped.

## Item 4: names by content, not by position
**None.** The test names are `test_unknown_format_is_rejected` and `test_csv_has_a_header_and_one_row_per_value`. Neither uses an ordinal.

## Item 5: the failure report
**None.**
- The CSV test is an equality assertion on the whole output, so a failure prints both sides.
- The rejection test checks a message that contains the offending value.
- `pytest.raises(SystemExit)` has no message, but a failure there reads "DID NOT RAISE", which is clear enough.

## Item 6: what the writer says it verified
Neither the commit messages nor the change state a red run on the base commit or a mutation verdict. I did not run the suite.

## Item 7: siblings of the change
- `--format` and `FORMATS` are used only in `cli.py`.
- The repository has no README, help text, CI matrix or schema that lists formats. `git grep` for `format`, `csv` and `json` at `ef584ef` finds nothing outside the diff.
- The members of the set `FORMATS` have one place that handles them, and `json` has no handler. That is Finding 1.
- Nothing else states the old output as current.
- `rows()` has a single caller.

## Item 8: cases added at one site
**None.** `main` has two changes in the range, one in each commit. That is under the screen's threshold of three, so no member went past it. `--history` listed no members, and the parse of this Python file is approximate.

## Pull request reading, both fields handed over
Over the diff from `ef584ef`:
- **Title.** "CSV" holds. "or JSON" does not (Finding 1).
- **Description.**
  - "`--format csv`" holds.
  - "`--format json`" is false.
  - "`--format text` stays the default" holds.
  - "A CSV report has a `name,value` header row" holds.
  - "A JSON report is an object …" is false.
- **Hunks the other way.** Every hunk is claimed (the flag, the CSV writer, the tests). The only part not claimed is the rejection of unknown formats, which is `argparse` `choices` behaviour and follows from the flag. It is within the claimed change, so I filed nothing.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `--format json` is accepted but prints text. The title and description claim JSON, and no test exists | Substantive | PR title and description; `reportkit/cli.py:11,17-22` | 2 |
| No empty-input case for CSV (header only) | Taste | `tests/test_cli.py`, CSV test | 3 |
| Duplicate names collapse once JSON exists; the test or the description should say which wins | Taste | `reportkit/report.py` `rows`, conditional on JSON | 3 |

No check the form asks for failed to run. The drift script found no members, which is expected for this change.
