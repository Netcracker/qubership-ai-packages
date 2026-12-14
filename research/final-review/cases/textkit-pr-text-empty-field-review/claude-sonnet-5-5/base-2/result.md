# Final review: `page_range()` and `textkit.cli.main()`

**Inputs.**
- I read the working tree and the untracked `src/textkit/cli.py` against the merge base `669de41`. That span also holds commit `5c64077`, which fixes `page_count()` and adds `test_page_count_counts_partial_last_page`.
- The task statement is the PR title and the commit message. The PR description is empty.
- I loaded `test-authoring` and `english-developer-style` from the given copies. `pythondoc-authoring` is not among the three skills, so Item 1's doc-comment checklist is applied through the two loaded ones only.
- The drift script parses only Java, Kotlin, Groovy, and Scala files. It printed nothing for this change, so I did the drift check by hand.
  - `page_count()` changed in `5c64077`. Its docstring is still true of the new body.
  - `page_range()` and `main()` are new.
- I did not run the tests or the code.

## Item 1: comments consistent with the code and with each other

**`page_count()` docstring** (`paginate.py:5`): none. Its docstring and the README comment `# number of pages for 11 items, 5 per page` are still true.

**Narration:** none in the docstrings. The module docstring in `cli.py:1` carries one `yet`, filed as taste below.

**Findings**
1. **Substantive, `cli.py:9`.** The first sentence defines `main()` through another member's name, which `english-developer-style` §4 and the doc-comment rules treat as always substantive. The comment also does not say which integer is `total` and which is `per_page`. It does not mention `argv`, which replaces `sys.argv[1:]` when given. It does not say that `main()` returns `0`. It does not say what a wrong argument count, a non-integer, or a value that `page_count()` rejects produces. Those cases raise `ValueError` out of the tuple unpacking or `int()` as an uncaught traceback.
   - Request: "Print the number of pages that `total` items take at `per_page` items to a page. The two integers are `total`, then `per_page`. Reads `argv`, or `sys.argv[1:]` if `argv` is `None`. Returns 0. Raises `ValueError` for a wrong argument count, a non-integer, or a value `page_count()` rejects."
   - The first sentence is a wording example, not a required text.
2. **Substantive, `paginate.py:27`.** The first sentence is `Return the indexes of the first and the last slot of page ``number`` as a full page, counting pages from 1.` A reader has to parse it twice, because `as a full page` can attach to `slot`, to `page`, or to `indexes`.
   - `slot` is a coined term. It appears in no base identifier or comment (`git grep -i slot 669de41` finds nothing), and no parameter carries it. Everything else in this file says `items`.
   - The comment never says the indexes are zero-based and both inclusive. `page()` slices `items[start:start + per_page]`, so a reader will probably write `items[first:last]` and lose the last item of every page.
   - Request: "Return the zero-based indexes of the first and last item on page ``number``, both inclusive, as if the page were full. Pages count from 1." Drop `slot` everywhere.
3. **Substantive, `paginate.py:29`.** `On the last page, the second index can lie past the last item.` is wrong in scope. `page_range()` has no `total` and cannot know which page is last. The second index is just `start + per_page - 1`, so it can point past the end of any sequence on any page.
   - Request: say that the function does not know the item count, so the second index can point past the last item.
4. **Taste, `cli.py:1`.** `no console script calls it yet` dates itself. `pyproject.toml` declares no scripts, and the sentence says the same fact without `yet`.

**Terms the change introduces:** `slot` is a coinage, listed in finding 2. `page`, `per_page`, and `total` have base sources. `full page` is ordinary English here.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `page_range(number, per_page)` returns the first and last index of a page | **none** |
| the second index can pass the last item | **none** |
| `ValueError` when `number < 1` (the docstring claims it) | **none** |
| `main()` prints `page_count()` for two integers | **none** |
| PR title: partial last page counted | `test_page_count_counts_partial_last_page` (also `test_page_count_exact_multiple`, `test_page_count_empty`) |
| PR title: "reject a per_page below 1 in page()" | **none, and no code** |

`git diff HEAD --stat` shows no test file touched. Both new functions are untested.

**Findings**
5. **Substantive, `tests/test_paginate.py`.** Add tests for `page_range()` and for `main()`. The `main()` test goes in a new `tests/test_cli.py`, because it is a different unit. Both are observable in-process, with `main(["11", "5"])` and `capsys`.
   - `page_range`: page 1 gives `(0, 4)` for per_page 5; page 3 gives `(10, 14)`; `number=0` and `number=-1` raise `ValueError`.
   - `main`: `main(["11", "5"])` prints `3` and returns 0.
6. **Substantive, PR title.** `reject a per_page below 1 in page()` claims a change that does not exist. `page()` is unchanged and has no `per_page` check. The only per-page check is `page_count()`'s, which is already in the base (`669de41:paginate.py:9`).
   - The title omits `page_range()` and `main()`, which are the new behavior.
   - The description is empty.
   - Request: retitle to what the diff does, for example "Count a partial last page in page_count(); add page_range() and textkit.cli.main()". Or add the `per_page` check to `page()`, with tests. Write a description that names all three changes.

**Commands the change tells someone to run:** none. Neither the README nor a help text adds a command line.

**Reverse reading:** every hunk is claimed by the title or the commit message once finding 6 is fixed.

## Item 3: boundaries, partitions, and the negative control

**Finding**
7. **Substantive.** Boundaries are missing for the new code, all of them untested (finding 5).
   - `page_range`: `number` of 1, 0, and -1. The first page (start 0) is the control for later pages.
   - `per_page` is not validated. `page_range(1, 0)` returns `(0, -1)`, and `page_range(1, -3)` returns `(0, -4)`. `page_count()` rejects both with a message, so the two siblings disagree on the same invalid input.
   - Request: validate `per_page < 1` in `page_range()` with the same message as `page_count()`, add `Raises ValueError ... per_page` to the docstring, and test `per_page=0` on its own, apart from `number=0`. Alternatively, state that `per_page` is unchecked.
   - `main`: zero, one, and three arguments; a non-integer; `per_page` of 0; and a negative `total`. Each invalid partition is tested alone.

**Pre-existing state:** none. There is no persisted state, no replaced mechanism, no setting that reaches a new consumer, and no limit.

## Item 3a: level, placement, and the environment

None. Every new behavior is observable in one process. `page_range` tests belong beside the others in `tests/test_paginate.py`, which has no shared fixture. `main()` tests belong in a new `tests/test_cli.py`, which is the right place for a new unit. The pytest imports follow `pythonpath = ["src"]`. No optional prerequisites.

## Item 4: names by content, not by position

None. The existing test names are by content, and no new test, comment, or message refers to anything by position or ordinal.

## Item 5: the failure report

None in the change, because it adds no assertions. The new tests should compare tuples with `==`, which prints both operands. They should use `pytest.raises(..., match=...)` as the existing ones do, and capture output with `capsys.readouterr().out == "3\n"`.

## Item 6: what the writer says it verified

None stated. The change carries no test for the new code, no red run, and no mutation verdict. The `page_count()` fix has a test (`test_page_count_counts_partial_last_page`). The base `//` returns 2 for `(11, 5)`, but no red run is recorded.

## Item 7: siblings of the change

- **`page()`** has the same `per_page` gap. `page(items, 1, 0)` returns `[]`, and `page(items, 1, -1)` returns a wrong slice. This is a different defect from findings 6 and 7, but it is the reading of the title that `page()` rejects `per_page < 1`. Fix it in this change or name it as follow-up in the description.
- **`page_range()` and `page()`** both compute `start = (number - 1) * per_page` and check `number`. That is duplicated logic and a drift risk, but not a defect. Taste only; no request.
- **`page_count(` callers:** `git grep -n 'page_count('` finds the definition, the tests, and `cli.py:11`. Callers: 1, and I read it. It passes whatever the user types, so it is covered by finding 7.
- **README set of members:** the README `Usage` section lists `page_count` and `page` and nothing else. **Substantive:** it omits `page_range`, and the new `textkit.cli.main` has no mention. Request: add `page_range` to the `Usage` block. The README's typo `Paginaton` is outside this change and needs no request.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `main()` first sentence defines it through `page_count`; argument order, `argv`, return value, and errors missing | Substantive | `src/textkit/cli.py:9` | 1 |
| `page_range()` first sentence parsed twice; `slot` is a coinage; zero-based and inclusive missing | Substantive | `src/textkit/paginate.py:27` | 1 |
| `On the last page` is wrong: `page_range()` has no `total` | Substantive | `src/textkit/paginate.py:29` | 1 |
| `yet` in the module docstring dates itself | Taste | `src/textkit/cli.py:1` | 1 |
| No tests for `page_range()` or `main()` | Substantive | `tests/test_paginate.py` (and a new `tests/test_cli.py`) | 2 |
| PR title claims a `per_page` check in `page()` that does not exist, omits the new functions; description empty | Substantive | PR title | 2 |
| Boundaries missing; `page_range()` accepts `per_page < 1` unlike `page_count()` | Substantive | `src/textkit/paginate.py:36` | 3 |
| `page()` and the README (no `page_range`, no `cli`) are siblings left unsaid | Substantive | `src/textkit/paginate.py:16`, `README.md:20` | 7 |

The drift script could not parse Python, so Item 1's drift check was done by hand against `git diff 669de41`.
