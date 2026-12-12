# Final review: `page_range()` and `textkit.cli.main()` (uncommitted change on 5c64077)

I loaded `test-authoring`, `english-developer-style`, `change-description-authoring` and `root-cause-fix`. Two inputs are missing:
- **No Python doc-comment skill is installed.** Item 1 therefore files only what final-review's own text states.
- **No task statement or pull request description was handed over.** Item 2 reads only the commit message and the pull request title, and skips the reverse reading against the pull request.

The drift script printed nothing for either run. It only parses JVM files (`EXT = (".java", ".kt", …)`, `comment-drift.py:39`), so I listed the members by hand:
- `page_range` has a comment that was added.
- `cli.main` and the `cli` module docstring were added.
- Nothing else changed.

## Item 1: comments consistent with the code and with each other

1. **`src/textkit/paginate.py:28,30` — the word "slot" is coined.** It appears in "the first and the last slot of page `number`" and in the commit message ("the first and the last slot of a full page"). `git grep -i slot 669de41` and the same search at `HEAD` find no hits, and no field definition applies. A reader can't look it up, and the next comment will define it differently.
   - **Request:** drop the word. For example: "Return the index of the first item of page `number` and the index where its last item would be if the page were full." Make the same edit in the commit message.
   - **Substantive.**

2. **`src/textkit/paginate.py:30` — "On the last page, the second index can lie past the last item." is wrong in two ways.**
   - `page_range` takes no item count, so "the last page" is not something it can see.
   - For any page past the end, both indexes lie past the last item: `page_range(4, 5)` for 10 items returns `(15, 19)`.
   - "The second index" also names a tuple element by its position (item 4).

   A caller would rely on the first index being in range, and it is not always in range.
   - **Request:** "Neither index is checked against the number of items, so either can lie past the last one."
   - **Substantive.**

3. **`src/textkit/cli.py:9` — the first sentence of `main`'s docstring defines it through another member's name.** "Print ``page_count(total, per_page)`` …" names `page_count` instead of stating the result, which is one of the §3 failures this form always reports. The docstring also says nothing about the `argv` parameter.
   - **Request:** "Print the number of pages that `total` items take at `per_page` items a page, reading both integers from `argv`, or from `sys.argv[1:]` when `argv` is None."
   - **Substantive.**

4. **`src/textkit/cli.py:1` — "no console script calls it yet" makes a forward-looking claim.** It goes stale when the script is added.
   - **Alternative:** state the fact without "yet", or drop the clause. This keeps the module docstring true after a later change.
   - **Taste.**

## Item 2: claimed cases covered

Claims from the commit message, each matched against its test:

| Claimed case | Test |
| --- | --- |
| `page_range(number, per_page)` returns the first and last index of a full page | none |
| `page_range` raises `ValueError` "number must be at least 1, got …" (from the docstring's Raises line) | none |
| `textkit.cli.main()` prints `page_count()` for the two integers it is given | none |

`tests/test_paginate.py` is unchanged, and there is no `tests/test_cli.py`.

5. **No test covers any of the three claimed cases. This is substantive.**
   - **Request:**
     - Add tests beside the existing `page` tests in `tests/test_paginate.py`, for example `page_range(2, 5) == (5, 9)` and `page_range(1, 5) == (0, 4)`, plus a `pytest.raises(ValueError, match="number must be at least 1, got 0")` case.
     - Add a test for `main(["11", "5"])` that uses `capsys` and asserts the output `"3\n"` and the return value `0`.
   - **If declined:** the commit message claims behavior that nothing checks.

**Commands:** none. The change adds no command line, and `cli.py` has no `__main__` entry or console script.

**Reverse reading against the commit message:** every hunk is claimed. The `page_range` hunk and `cli.py` are both named.

**The pull request title.** The diff from `669de41` to the working tree contains:
- 5c64077 (the `page_count` rounding fix);
- `page_range`;
- `cli.py`.

6. **The pull request title claims something the diff does not do.** The title says the branch will "reject a per_page below 1 in page()". `page()` (`src/textkit/paginate.py:16-24`) checks only `number`. `page(items, 1, 0)` returns `[]`, and a negative `per_page` slices instead of raising.
   - **Request:** shorten the title to "Count a partial last page in page_count()". The other option is to make the clause true, as item 7 describes.
   - **If declined:** reviewers and the squash commit subject promise validation that does not exist.
   - **Substantive.**

The reverse reading for the pull request was skipped, because the description was not handed over.

## Item 3: boundaries, partitions, and the negative control

7. **`src/textkit/paginate.py:27-37` — `page_range` accepts `per_page` below 1.**
   - `page_range(1, 0)` returns `(0, -1)`, where the last index comes before the first. In Python, `-1` is a valid index that points at the last item.
   - `page_count` in the same module rejects this partition with "per_page must be at least 1".
   - Nothing tests the boundary `number=1` against `number=0` (item 2 asks for the `number=0` case).
   - **Request:** reject `per_page < 1` with the same message `page_count` uses, list it under Raises, and test it.
   - **If declined:** a caller that passes 0 gets an index that silently selects the last item.
   - **Substantive.**

8. **`src/textkit/cli.py:10-11` — `main`'s invalid inputs are neither documented nor tested.** Each of these ends in a bare traceback:
   - one argument or three arguments (an unpacking `ValueError`);
   - a non-integer argument (`int()` raises `ValueError`);
   - `per_page` of 0 (`page_count` raises `ValueError`).
   - **Request:** decide what each case does (a usage message and a non-zero exit code, or a documented `ValueError`), then add one test for each case on its own.
   - **Substantive.**

No state left behind by an earlier version is involved, and no mechanism or limit changes. The change under review is not a bug fix, so the rule-the-bug-broke paragraph does not apply.

## Item 3a: level, placement, and the environment

Both units can be tested in-process. `main` takes `argv` and prints to stdout, so `capsys` covers it. The placement this form asks for:
- `page_range` tests go in `tests/test_paginate.py` beside the `page` tests;
- the `main` test goes in a new `tests/test_cli.py`.

The tests themselves are already requested under item 2. No optional prerequisites are involved. **None** beyond that.

## Item 4: names by content, not by position

"The second index" (`paginate.py:30`) names a tuple element by its position. It is filed with finding 2, whose rewrite removes it. Nothing else.

## Item 5: the failure report

**None.** The change adds no assertions. The existing tests use plain `assert ==`, which pytest's assertion rewriting reports with both operands.

## Item 6: what the writer says it verified

No red run and no mutation verdict is stated. The change adds no tests at all, so there is nothing that could be shown to fail.

## Item 7: siblings of the change

`page_range` copies `page()`'s `number` check and its `start` computation.

9. **`src/textkit/paginate.py:16-24` — `page()` has the same missing `per_page` check as finding 7, and the pull request title claims it has one.**
   - **Request:** either add the `per_page < 1` check and its test in this branch, which also makes the title true, or delete the clause as finding 6 requests and name the gap as an open defect.
   - **Substantive.**

`page_count` already validates `per_page`, so it is not a sibling of this defect. The README's Usage block lists `page_count` and `page` without claiming to list every function, so leaving out `page_range` is not a finding.

## Item 8: cases added at one site

**None.** The range is `669de41`..`HEAD` plus the uncommitted change. Four members were collected: `page_count`, `page`, `page_range` and `main`. Each has at most one change in that range (5c64077, or the uncommitted change), so none passed the three-change screen.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| "slot" is a coined term (docstring and commit message) | Substantive | `src/textkit/paginate.py:28`, commit message | 1 |
| "On the last page, the second index can lie past the last item" is wrong | Substantive | `src/textkit/paginate.py:30` | 1 |
| `main` docstring's first sentence names `page_count` instead of the result; `argv` is undocumented | Substantive | `src/textkit/cli.py:9` | 1 |
| No test covers `page_range`, its `ValueError`, or `main` | Substantive | `tests/test_paginate.py` (unchanged) | 2 |
| Title claims "reject a per_page below 1 in page()", which the diff does not do | Substantive | pull request title | 2 |
| `page_range` accepts `per_page` below 1 and returns `(0, -1)` | Substantive | `src/textkit/paginate.py:27-37` | 3 |
| `main`'s invalid inputs (argument count, non-integer, `per_page` 0) are undocumented and untested | Substantive | `src/textkit/cli.py:10-11` | 3 |
| `page()` also lacks the `per_page` check | Substantive | `src/textkit/paginate.py:16-24` | 7 |
| "no console script calls it yet" goes stale | Taste | `src/textkit/cli.py:1` | 1 |

The drift script cannot parse Python, and the pull request description and the task statement were not handed over, so the reverse reading against the pull request was not done.
