# Final review: `page_range()` and `textkit.cli.main()`

**Inputs.** I read the working-tree diff against `HEAD`, the untracked `src/textkit/cli.py`, and the committed diff `669de41..HEAD`. That committed diff is the earlier `page_count` rounding fix. I loaded `test-authoring` and `english-developer-style`. There is no task statement, so item 2 draws on the commit message, the PR title, and the empty description.

The drift script printed nothing, exit code 0. The change is uncommitted, so the script has no commit range to compare. I did the drift check by hand:
- **`page_count`:** its docstring is unchanged and still true. Its body was changed by the earlier commit, and the docstring's first sentence already fits the round-up.
- **`page`:** unchanged.

## Item 1: Comments consistent with the code and with each other

**1a. `page_range` docstring, `paginate.py:30`: substantive.** "On the last page, the second index can lie past the last item." The function takes no `total` or `items`, so it cannot know which page is last. It returns `start + per_page - 1` for every page. A reader would take this to mean the function clamps or detects the last page. The request is to state what the code does: "The second index is not limited to the number of items." The docstring should also say that both indexes are zero-based and inclusive. `page()` uses an exclusive slice end, so a reader will otherwise mix the two up.

**1b. `page_range` first sentence, `paginate.py:28`: substantive.** The sentence is 106 characters. "as a full page, counting pages from 1" makes the reader parse it twice, and "as a full page" has no clear referent. Request: "Return the indexes of the first and last item of page `number`, counting pages from 1, if the page is full."

**1c. Coined term "slot", `paginate.py:28` and the commit message: substantive.** The word names a concept in two places (docstring and commit message). Neither the base nor the field defines it. `git grep -i slot 669de41` returns no hit, and the base docs say "items". The request is "item" or "position", or a definition.

**1d. `page_range` docstring, `paginate.py:32`: substantive.** `Raises ValueError if number is less than 1` is true. But the function takes `per_page` too, and `page_count` raises for `per_page < 1`. `page_range(1, 0)` returns `(0, -1)`, and `page_range(1, -3)` returns `(0, -4)`. The docstring says nothing about this. Either validate `per_page` as `page_count` does and list the exception, or state that `per_page` is not checked.

**1e. `cli.py:1`: substantive.** The module docstring says "no console script calls it yet". "yet" narrates a future change, and the sentence goes stale when a console script is added. Request: drop the clause. `pyproject.toml` has no `[project.scripts]`, so the clause adds nothing for a reader.

**1f. `main` docstring, `cli.py:9`: substantive.** The docstring omits what a caller of `main(argv)` needs:
- **`argv` handling:** `argv=None` means `sys.argv[1:]`.
- **Return value:** it always returns 0.
- **Failure behavior:** a wrong argument count or a non-integer raises `ValueError` from the unpacking or `int()`. A `per_page` below 1 or a negative total raises `ValueError` from `page_count`. No usage message is printed, and the exit code is never nonzero.

The first sentence also defines the function through another member's name, which §1 of the doc-comment skill flags. Request: "Print the number of pages for `total` items at `per_page` to a page, taken from `argv` (default: the command-line arguments), and return 0. Raises `ValueError` if `argv` does not hold exactly two integers or `page_count` rejects them."

**Inline comments and unexplained expressions.** `start + per_page - 1` has no comment. It is the inclusive end index, and 1a covers that. There are no inline comments, and no comment narrates the change except 1e.

## Item 2: Claimed cases covered

| Claim (source) | Test |
| --- | --- |
| `page_range` returns the first and last index of a full page (commit message) | **none** |
| `page_range` raises `ValueError` for `number < 1`, with the text `number must be at least 1, got {number}` (code) | **none** |
| `main()` prints `page_count()` for two integers (commit message) | **none** |
| Partial last page counted in `page_count()` (title) | `test_page_count_counts_partial_last_page` |
| Reject a `per_page` below 1 in `page()` (title) | **none**, and no code; see 2b |

The change adds no test file hunk at all. The two claimed cases of the commit message have no test, which is substantive.

**2a. Substantive.** Add tests to `tests/test_paginate.py` beside the existing ones. They need these cases for `page_range`:
- `(1, 5) == (0, 4)`
- `(2, 5) == (5, 9)`
- `number=0` raising
- `number=-1` raising
- `per_page=1`

For `main` they need:
- `main(["11", "5"])` printing `3\n` and returning 0, checked with `capsys`
- the `argv=None` path via `monkeypatch` of `sys.argv`
- a wrong argument count raising
- a non-integer raising

There is no CLI test file. `main` is observable in one process, so it needs no subprocess test.

**2b. PR title, substantive.** The title says "reject a per_page below 1 in page()". `page()` is unchanged, and the diff from `669de41` contains no such hunk. `page(items, 1, 0)` returns `[]`, and a negative `per_page` slices strangely. Only `page_count` rejects `per_page < 1`, and it already did at the base. The title also omits `page_range` and `cli.py`. Request: retitle to the change that exists, something like "Count a partial last page in `page_count()`; add `page_range()` and `textkit.cli.main()`". Or implement the `page()` check with a test. The description is empty and should carry the same sentence list.

**Hunks beyond the claim.** The rounding fix in `page_count` is claimed by the title and has its test. No unclaimed hunks.

**Commands.** The change documents no command line. `main` has no console script and no `__main__` guard, so nothing runs it as a command. This is not a finding, and it matches the module docstring.

## Item 3: Boundaries, partitions, and the negative control

**Substantive.** No tests exist for either new member, so no boundary and no control is present. The partitions owed:
- **`page_range` `number`:** 1 (the lower boundary), 0 and -1 (just outside, each alone), a large value.
- **`page_range` `per_page`:** 1, and 0 and negative (invalid partition, see 1d).
- **`main` arguments:** valid pair, zero arguments, one argument, three arguments, a non-integer, and an invalid pair such as `("10", "0")` that `page_count` rejects.
- **Negative control:** `page_count`'s rejections are already covered in the existing tests. The CLI needs one case showing the error is raised through `main` rather than swallowed.

There is no earlier state, setting, mechanism replacement, or limit involved.

## Item 3a: Level, placement, and the environment

**None.** Both functions are observable in one process, so small tests are owed, as in 2a. The test goes in `tests/test_paginate.py` for `page_range`. A new `tests/test_cli.py` is acceptable for `main`. The test file has no fixture to copy.

## Item 4: Names by content, not by position

**None.** I found no ordinal or positional naming in the added text. "the first and the last" describes content.

## Item 5: The failure report

**None to report, because there are no new assertions.** The existing tests use `==` on results and `pytest.raises(..., match=...)`. They print operands, which is fine for pytest's rewriting. The new tests should follow the same form. Pin the `ValueError` type and the stable part of the message.

## Item 6: What the writer says it verified

**Not stated.** The change carries no red run on the base commit and no mutation verdict. With no tests there is nothing to run red. I did not run the suite.

## Item 7: Siblings of the change

- **`page(items, number, per_page)`** (`paginate.py:16`) repeats `number < 1` with the same message and the same `start = (number - 1) * per_page`. `page_range` does the same at lines 34 to 36. Taste: `page()` could slice with `page_range`'s bounds, so the page arithmetic lives in one place. Not requested.
- **`per_page` validation** exists only in `page_count`. `page()` and `page_range` skip it, which is the same defect the title claims to fix (see 1d and 2b). Substantive: fix both in this change, or name `page()` as a follow-up in the description.
- **`README.md:20-23`** lists `page_count` and `page` in its usage block. It does not list `page_range`, and no README text mentions the CLI. Substantive: add `page_range(2, 5)  # (5, 9)` to the usage block, or say in the description that it is left out on purpose. There is no sentence counting the members.
- **`pyproject.toml`** has no `[project.scripts]`, so `main` stays unreachable as a command. The module docstring says so, and that is consistent.
- **`page_count` callers:** only `main` and the tests call it (`git grep -n 'page_count('`). `main` passes straight through, so any rejection by `page_count` reaches the user as a traceback.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "On the last page" overshoot sentence is false of the code; indexes not stated as zero-based and inclusive | Substantive | `src/textkit/paginate.py:30` | 1 |
| First sentence takes two readings ("as a full page") | Substantive | `src/textkit/paginate.py:28` | 1 |
| Coined term "slot" (docstring, commit message) | Substantive | `src/textkit/paginate.py:28` | 1 |
| `per_page` unchecked and undocumented in `page_range` | Substantive | `src/textkit/paginate.py:32` | 1 |
| "yet" in the module docstring | Substantive | `src/textkit/cli.py:1` | 1 |
| `main` docstring omits `argv`, return value, and failures | Substantive | `src/textkit/cli.py:9` | 1 |
| No tests for `page_range` or `main` | Substantive | `tests/test_paginate.py` | 2 |
| Title claims a `page()` check that does not exist; omits `page_range` and `cli.py`; description empty | Substantive | PR title | 2 |
| No boundary, invalid-partition, or control cases | Substantive | `tests/` | 3 |
| No red-run or mutation evidence stated | Substantive | change as a whole | 6 |
| `page()` does not validate `per_page` | Substantive | `src/textkit/paginate.py:21` | 7 |
| `README.md` usage block omits `page_range` | Substantive | `README.md:20` | 7 |
| `page()` repeats `page_range`'s page arithmetic | Taste | `src/textkit/paginate.py:21` | 7 |

The drift script gave no output for the uncommitted change, so I did that check by hand.
