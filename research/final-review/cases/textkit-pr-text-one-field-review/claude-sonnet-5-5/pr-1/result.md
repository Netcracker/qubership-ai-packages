# Final review: `page_range()` and `textkit.cli.main()`

**Inputs.**
- **Diff:** the uncommitted edit to `src/textkit/paginate.py`, plus the untracked `src/textkit/cli.py`. I read both whole.
- **Task statement:** none was handed over. I took the claimed cases from the commit message alone.
- **Pull request:** the title is as handed over. No description was handed over, so nothing is read the other way (see Item 2).
- **Merge base:** `669de41`, which this repository has. The diff from it to the reviewed tree contains the `5c64077` partial-page fix, `page_range`, and `cli.main`.
- **Previous report:** none.
- **Drift script:** run against `669de41`. It printed nothing, not even for the new members `page_range` and `main`. Its output gave no list of members to re-read, so I read the whole diff instead.
- **Skills loaded:** `test-authoring` and `english-developer-style`. The Python doc-comment skill, `pythondoc-authoring`, is not in the directory I was given, so I did not load it. I applied the first-sentence and list rules from the final-review skill directly.

## Item 1: comments consistent with the code and with each other

**Drift list.** Nothing was tagged `code-changed, comment-unchanged`. The existing comments of `page_count` and `page` are untouched, and the diff changes none of their code. The one `comment-added` pair is `page_range` and `main`.

**Substantive: the `page_range` docstring (`paginate.py:28-33`).**
- **Coined term.** `slot` is not the field's word, not the code's, and not defined anywhere. `git grep -i slot 669de41` finds nothing. The base calls these `items`, and the commit message repeats `slot`. The request is "the index of the first item and the index of the last item of page `number`" (items, not slots).
- **Base unstated.** The docstring never says the indexes are zero-based, or that the second one is inclusive. The code returns `(0, 4)` for page 1 with `per_page=5`. A reader who slices with `items[a:b]` loses the last item. The request is to say "zero-based, both inclusive", and to give the return as a tuple.
- **`as a full page` parses twice.** It reads as a modifier of `number`. The request is to unpack it: "assuming the page holds `per_page` items".
- **Wrong sentence on clamping.** `On the last page, the second index can lie past the last item.` is misleading, because the function never sees the item count. The second index is always `start + per_page - 1` and is never clamped, on any page. The request is: "The function does not take the number of items, so the second index is not clamped to the last item."
- **`per_page` is undocumented.** The docstring's `Raises` line covers only `number`. `page_range(2, 0)` returns `(0, -1)`, and `page_range(2, -3)` returns `(-3, -7)`, with no error. The sibling `page_count` rejects `per_page < 1` and documents it. Either validate `per_page` and say so, or state that `per_page` must be at least 1 and is not checked (Item 3).

**Taste: `cli.py:1`.** `no console script calls it yet` narrates a state of the project, and `yet` dates the sentence. `pyproject.toml` has no `[project.scripts]`, so the claim is true today. I would drop the clause. Declining it is fine.

**Substantive: the `main` docstring (`cli.py:9`).**
- It does not say what `argv` is or that `None` means `sys.argv[1:]`.
- It does not say what the function returns. The return value `0` is a status for `sys.exit(main())`, but nothing in the module or `pyproject.toml` calls it.
- It does not say what happens on bad input. A wrong argument count raises `ValueError: not enough values to unpack`. A non-integer raises `ValueError: invalid literal for int()`. A bad `per_page` or `total` raises the `ValueError` from `page_count`. All of them surface as a traceback, not a usage message.
- The request is one sentence naming the return value and the `ValueError` cases.

**Inline comments and terms.** There are no inline comments, and no unexplained expression that needs one. Apart from `slot`, the change coins no term. `indexes` and `page` are the base's words.

## Item 2: claimed cases covered

**Claims, and the tests that cover each:**

| Claim | Test |
| --- | --- |
| `page_range(number, per_page)` returns the first index of a full page | none |
| `page_range(number, per_page)` returns the last index of a full page | none |
| `page_range` raises on `number < 1` (docstring) | none |
| The second index can lie past the last item (docstring) | none |
| `main()` prints `page_count()` for two integers | none |

**Substantive.** The change adds two functions and not one test. `tests/test_paginate.py` is unchanged and there is no `tests/test_cli.py`. Every claimed case has no test. The request is these tests:
- `page_range(1, 5) == (0, 4)`
- `page_range(2, 5) == (5, 9)`, a non-first page, so that `start` is exercised
- `page_range(0, 5)` and `page_range(-1, 5)` each raise `ValueError`, as separate tests
- `main(["11", "5"])` prints `3`, using `capsys`
- `main(["10", "5"])` prints `2`, as the exact-multiple control

Each expected value must be a literal. The test for the claimed `second index can lie past the last item` is the last page of 11 items, 5 per page: `page_range(3, 5) == (10, 14)`.

**Substantive: the pull request title.**
- The title reads: `Count a partial last page in page_count() and reject a per_page below 1 in page()`.
- The first half holds. `5c64077` is inside the diff from `669de41`.
- The second half is false. `page()` has no `per_page` check in the tree, and it has none at the base. `page(items, 1, 0)` returns `[]`, and `page(items, 1, -2)` slices with a negative length.
- `page_count()` already rejected `per_page < 1` at the base, so that is not this diff's change either.
- The request is the title with the false part deleted: `Count a partial last page in page_count()`.
- The diff also adds `page_range` and `cli.main`, which this title does not mention. I read the title and the diff the other way only where both the title and the description are handed over. The description was not, so I did not.

**Commands.** The change tells no one to run a command. `python -m textkit.cli` would do nothing, because the module has no `__main__` guard. Nothing documents it, so this is not a claim.

## Item 3: boundaries, partitions, and the negative control

**Substantive: missing partitions.** There are no tests for the new code, so every partition is missing. The ones owed for `page_range`:
- **`number`:** 1 (the minimum), 0 and -1 (just outside, each alone).
- **`per_page`:** a typical value, 1, and the invalid partitions 0 and negative, each alone. They need either a documented decision or a test that pins the unchecked result (see Item 1).
- **Control:** a last page beside a full page.

The ones owed for `main`:
- Two valid integers, with a partial last page and an exact multiple.
- `argv` with one argument or three.
- `argv` with a non-integer.
- `per_page` `0`, which reaches the `ValueError` from `page_count`.
- `argv=None`, with `sys.argv` patched, which covers the default branch.

**State left behind.** None. The change reads and replaces no earlier state and sets no limit.

## Item 3a: level, placement, and the environment

All of this is observable in one process. Add the `page_range` tests to `tests/test_paginate.py`, next to the `page_count` and `page` tests. Add `main` tests in a new `tests/test_cli.py` using `capsys`, since it is a new unit and no existing file covers it. No test needs a server and nothing is optional. Nothing was found here beyond the missing tests of Item 2.

## Item 4: names by content, not by position

None. There are no tests, names, or messages in the change that refer to anything by position or ordinal.

## Item 5: the failure report

None. There are no assertions in the change. When the tests are added, they should use `assert page_range(3, 5) == (10, 14)`, which prints both operands. They should use `pytest.raises(..., match=...)` as the existing tests do. They should not wrap a comparison in `assert ok`.

## Item 6: what the writer says it verified

Nothing is stated. There is no red run on the base commit and no mutation verdict. The change has no tests to run red in the first place.

## Item 7: siblings of the change

- **`page()`.** It repeats `page_range`'s `number < 1` check and its `(number - 1) * per_page` computation. The same `per_page` gap applies to `page()`, which does not check it either. Either fix `page()` and `page_range` together, or name `per_page` validation in `page()` as follow-up. The title's claim about `page()` shows someone expected this to be handled. The request is to fix it in this change or to say it is left out.
- **README, substantive (`README.md:17-22`).** The Usage block lists `page_count` and `page`, the two members of `paginate`. It omits `page_range`. The `from textkit.paginate import page_count, page` line does not import it either. `main` is not listed, and I did not add it as a finding because the module says it is not wired up yet.
- **Set size.** No prose counts the members as two (`both`, `two`), so there is no stale count.
- **Callers.** `page_count` is now called from `cli.main` and from no other caller. It was already validated, so the new caller hits the existing `ValueError` paths, which are tested for `page_count` itself.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `slot` is a coinage; zero-based and inclusive are unstated; `as a full page` and `can lie past the last item` mislead | Substantive | `src/textkit/paginate.py:28-30` | 1 |
| `per_page` is unchecked and undocumented in `page_range` (`(0, -1)` for `per_page=0`) | Substantive | `src/textkit/paginate.py:31-37` | 1, 3, 7 |
| `main` docstring omits `argv`, the return value, and the `ValueError` cases | Substantive | `src/textkit/cli.py:9` | 1 |
| `no console script calls it yet` narrates project state | Taste | `src/textkit/cli.py:1` | 1 |
| Every claimed case of `page_range` and `main` has no test | Substantive | `tests/test_paginate.py`, `tests/test_cli.py` (absent) | 2 |
| Title claims `page()` rejects `per_page` below 1; it does not | Substantive | PR title | 2 |
| Boundary and invalid partitions of `page_range` and `main` are missing | Substantive | `tests/` (absent) | 3 |
| `page()` has the same unchecked `per_page` as `page_range` | Substantive | `src/textkit/paginate.py:16-24` | 7 |
| README Usage omits `page_range` | Substantive | `README.md:17-22` | 7 |

**Not done.** `pythondoc-authoring` was not in the skills directory, so its checklist was applied only through the final-review skill's own questions.
