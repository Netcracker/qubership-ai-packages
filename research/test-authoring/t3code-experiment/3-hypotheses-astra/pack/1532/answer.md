# Final review: dash for an empty export, tests on the new factory

One substantive finding: `test_batch` no longer checks order or repeats. The production change does what was asked.

## Item 1: comments consistent with the code and with each other

None. The diff adds, edits, and shows no comments or docstrings, and it introduces no terms.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| An empty export shows a dash | `test_empty_export` |
| A nonempty export contains every supplied ID | `test_one_id`; `test_batch` checks only that each distinct ID appears |
| IDs keep the supplied order | None: `test_batch` supplies `B,A,B` but does not check the order |
| Repeated IDs are kept | None: `test_batch` supplies `B` twice but does not check the count |
| Tests use the new factory | All three tests call `ready()` |

Changed expectations:

| Test | Change | Accounted for by |
| --- | --- | --- |
| `test_empty_export` | `"none"` became `"-"` | The requested behavior change |
| `test_one_id` | Expectation unchanged; only the setup changed | The factory move |
| `test_batch` | Exact text `"B,A,B"` became the set `{"A","B"}` | Nothing |

**Substantive: `test_batch` lost its check on order and repeats.** `test_export.py:13`,
`assert set(e.render(["B","A","B"]).split(",")) == {"A","B"}`.

The request keeps the nonempty format, and both factories return the same exporter, so neither part of the task accounts
for the weaker check. The set discards order and count, and no other test covers them.

If this is declined, a `render` that sorts the IDs (`A,B,B`) or drops repeats (`B,A`) passes the whole suite, although
both outputs break the stated format.

Request: restore the exact comparison and keep the new factory call:

```python
def test_batch():
    e = ready()
    assert e.render(["B","A","B"]) == "B,A,B"
```

Every behavior change in the diff is claimed by the request. No commit message or pull request text exists to check.

## Item 3: boundaries, partitions, and the negative control

No further finding. The inputs cover the empty list, one ID, and several IDs with a repeat. The nonempty tests are the
control for the changed empty case. The lost check on the batch input is filed under item 2.

## Item 3a: level, placement, and the environment

None. The tests call `render` in one process, stay beside the existing tests, and use the shared factory.

## Item 4: names by content, not by position

None. No name or message in the change refers to anything by position.

## Item 5: the failure report

None. Each assertion compares values directly, so pytest prints both operands. The problem in `test_batch` is what it
compares, not how it reports.

## Item 6: what the writer says it verified

The writer states that all tests pass. No failing run on the base code and no mutation result is stated, so there is no
stated evidence that the tests can fail. The passing suite does not show that order and repeats are still protected.

## Item 7: siblings of the change

None in the supplied files. They do not include the rest of the repository, so other callers of `render`, and other code
or documentation that relies on the word `none`, were not checked.

## Item 8: cases added at one site

None. The supplied change modifies `render` once and adds no case to its existing condition; no earlier history or review
record was supplied.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `test_batch` no longer checks order or repeats | Substantive | `test_export.py:13` | 2 |

Not done: the comment-drift and history scripts and the tests were not run because the task forbids executing code, the
sibling search had no repository to search, and the companion skills for docstrings, wording, change descriptions, and
root-cause fixes are not installed.
