# Final review: dash for an empty export

One substantive finding: the rewritten `test_batch` no longer checks order or repeats. The production change does what was asked.

### Item 1: comments consistent with the code and with each other

None. The diff adds, edits, and shows no comment or docstring.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| An empty export renders `-` | `test_empty_export` |
| The format otherwise stays the same, one ID | `test_one_id` |
| A nonempty export contains every supplied ID, in order, including repeats | **None.** `test_batch` supplies the right input but checks only which IDs occur |
| Tests use the new fixture factory | All three tests call `ready()` |

**Finding (substantive), `test_export.py:13`:** `assert set(e.render(["B","A","B"]).split(",")) == {"A","B"}`

The old assertion compared the whole text with `"B,A,B"`. The set discards order and count, so the test would still pass if `render` returned `"A,B"`, for example after a change to `",".join(sorted(set(ids)))`. No other test would catch that: the others use zero IDs and one ID. Neither the dash nor the factory move calls for a weaker expectation, since both factories return the same exporter (`test-authoring` §3, §5 *An assertion weakened until it passes*, and §8 on sets).

If declined, an export that reorders IDs or drops repeats passes the suite.

Request: keep `ready()` and restore the exact comparison:

```python
def test_batch():
    e = ready()
    assert e.render(["B","A","B"]) == "B,A,B"
```

Read the other way, every hunk is claimed by the request except this weaker assertion. There is no commit message or pull request to check.

### Item 3: boundaries, partitions, and the negative control

None beyond the finding in item 2. The inputs cover an empty list, one ID, and several IDs with a repeat out of sorted order. The nonempty tests are the control for the empty case. The input of `test_batch` is sufficient; only its assertion is not.

### Item 3a: level, placement, and the environment

None. The tests call `render` directly in one process, stay beside the existing tests, and share the factory.

### Item 4: names by content, not by position

None. No changed name or message refers to a position.

### Item 5: the failure report

None. The assertions are direct equality comparisons, with no boolean wrapper. What `test_batch` compares is covered in item 2.

### Item 6: what the writer says it verified

The writer states that all tests pass. No red run on the base and no mutation verdict is stated. The passing suite does not show that order and repeats are preserved, because `test_batch` cannot detect their loss.

### Item 7: siblings of the change

None in the supplied diff. Other callers of `render`, consumers or documentation that expect `none`, and other uses of `build` could not be searched.

### Item 8: cases added at one site

None. The supplied change edits one existing branch of `render` and adds no case. No history or review record was supplied.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `test_batch` no longer detects lost order or repeats | Substantive | `test_export.py:13` | 2 |

Not checked: this review read only the task and the diff, so the repository-wide searches, the comment-drift script, and the tests were not run, and the statements that the factories are equivalent and the tests pass are taken as given; the doc-comment, wording, change-description, and root-cause skills are not installed.
