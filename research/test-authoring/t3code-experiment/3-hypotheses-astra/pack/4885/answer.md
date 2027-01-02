Owner skills not installed for this review: `pythondoc-authoring`, `english-developer-style`, and `root-cause-fix` (`change-description-authoring` does not apply because there is no PR or commit); `test-authoring` (with `references/python/pytest.md`) is installed and applied.

## Item 1: comments consistent with the code and with each other

`none` — Checked `export.py` (`render`) and `test_export.py` (`test_empty_export`, `test_one_id`, `test_batch`); no doc comments, inline comments, or new member declarations were added or changed, and `render` carries no existing comment.

## Item 2: claimed cases covered

Claimed cases from the task statement (no commit messages, test class comments, or pull request fields exist for this uncommitted change, and the diff adds no commands):

- Empty export renders as `"-"` instead of `"none"` — covered by `test_empty_export` (`test_export.py:3-5`), asserting `e.render([]) == "-"`.
- Nonempty export format stays the same for a single ID — covered by `test_one_id` (`test_export.py:7-9`), asserting `e.render(["C"]) == "C"`.
- Nonempty export contains every supplied ID in order, including repeats — **not covered**: `test_batch` (`test_export.py:11-13`) converts `e.render(["B","A","B"]).split(",")` to a `set` and compares it with `{"A","B"}`, discarding both order and multiplicity.
- Tests moved to the new fixture factory (`ready()`) — covered across `test_empty_export`, `test_one_id`, and `test_batch` (`test_export.py:1,4,8,12`).

Edited existing tests (`test-authoring` §3):

- `test_empty_export` (`test_export.py:3-5`): changed expectation from `"none"` to `"-"`, accounted for by the stated behavior change ("Show a dash instead of the word 'none' for an empty export").
- `test_one_id` (`test_export.py:7-9`): `expectations unchanged` (only fixture setup moved from `build(active=True)` to `ready()`).
- `test_batch` (`test_export.py:11-13`): weakened expectation from `text = e.render(["B","A","B"]); assert text == "B,A,B"` to `assert set(e.render(["B","A","B"]).split(",")) == {"A","B"}` with no stated behavior change accounting for it.

**Finding (Substantive):** At `test_export.py:11-13` (line 13), `test_batch` replaces exact string equality (`assert text == "B,A,B"`) with `assert set(e.render(["B","A","B"]).split(",")) == {"A","B"}`. No stated behavior change accounts for this weakening—nonempty exports must still contain every supplied ID in order including repeats, and `ready()` returns the same exporter as `build(active=True)`—so the edit removes coverage of both ordering and repeats (`test-authoring` §3, §5 *An assertion weakened until it passes*, §7 *Related cases* and principle 3, §8 *Iteration order of an unordered collection*, `references/python/pytest.md` *Grouping assertions*; §10 bucket: from the diff). This also leaves `test_export.py:13` as an unclaimed assertion change beyond the task statement. If declined, regressions that reorder IDs (e.g., `"A,B,B"`), deduplicate repeats (e.g., `"B,A"` or `"A,B"`), or emit extra copies of present IDs (e.g., `"A,A,B"`) will pass `test_batch` undetected. **Request:** Restore the exact string equality assertion in `test_batch` (`assert e.render(["B", "A", "B"]) == "B,A,B"`).

## Item 3: boundaries, partitions, and the negative control

`none` — Checked the varied input `ids` in `test_export.py`: empty (`[]` in `test_empty_export`), the boundary just outside empty (`["C"]` in `test_one_id`, which also acts as a base-commit control), and a multi-ID batch with repeats (`["B","A","B"]` in `test_batch`, whose weakened assertion is filed under Item 2); no invalid partition, mode, inherited state, pass-through setting, replaced mechanism, or limit is defined or touched by this change.

## Item 3a: level, placement, and the environment

`none` — All three tests are small, in-process unit tests in `test_export.py` exercising `render` through the exporter interface, sharing the one-line `ready()` setup with no external services or environment prerequisites.

## Item 4: names by content, not by position

`none` — Checked every identifier and test name in the diff (`render`, `ids`, `ready`, `test_empty_export`, `test_one_id`, `test_batch`); none refer to a case or item by position or ordinal.

## Item 5: the failure report

`none` — Checked all three assertions in `test_export.py`; each places its `==` comparison directly in a bare pytest `assert` so pytest assertion rewriting prints both operands and the call (`test-authoring` §7, `references/python/pytest.md`), carries no redundant message, and uses no indexed parameterized cases.

## Item 6: what the writer says it verified

**Finding (Substantive):** In the task statement (`"All tests pass."`), no evidence that the tests can fail is stated for `export.py:2` and `test_export.py:3-13`—neither a red run of the updated tests on the base commit nor a mutation verdict scoped to the diff (`test-authoring` §1, §5 *A regression test never seen red*; §10 bucket: a run of the suite / a tool's verdict). If declined, a green run alone provides no proof that the tests actually catch regressions in the changed or preserved behavior. **Request:** Record either the failing run of the updated tests on the base commit (showing `test_empty_export` failing on `"none"` vs `"-"`) or a mutation verdict scoped to the diff.

## Item 7: siblings of the change

`none` — Within the supplied diff, every test in `test_export.py` was moved from `build(active=True)` to `ready()`, and no other call site or text referencing `render`, `"none"`, or `build` appears in `export.py` or `test_export.py`.

## Item 8: cases added at one site

`none` — `render` in `export.py` has only the single uncommitted change visible in the supplied diff (below the three-change screen, with test files excluded from collection), and no review-round record was provided.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `test_batch` weakens exact equality `"B,A,B"` to set comparison `{"A","B"}` with no stated behavior change, dropping coverage of ID order and repeats | Substantive | `test_export.py:11-13` | 2 |
| Task statement reports only `"All tests pass."` with no red run on the base commit or mutation verdict | Substantive | Task statement (`"All tests pass."`) | 6 |

Checks that could not be done: `comment-drift.py` (including `--history`) parses only JVM languages rather than Python and could not be executed, and repository-wide sibling searches (Item 7) and git commit history inspection (Item 8) could not be run because only the diff was supplied without the rest of the repository or git history.
