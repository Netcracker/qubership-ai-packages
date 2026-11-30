I've finished reading the change and checking it against the skills, and I'm writing the final-review report now.

# Final review: `page_range()` and `textkit.cli.main()`

**Skills loaded:** `final-review`, `test-authoring` and `english-developer-style`, from the copies under the given skills directory. `pythondoc-authoring` is not in that directory, so Python doc-comment rules were taken from `english-developer-style` §4–§5 and from the form itself.

**Inputs**
- **Diff:** the working tree against `HEAD` plus the untracked `src/textkit/cli.py`, and the PR diff from the merge base `669de41a`.
- **Task statement:** none was handed over, so the claimed cases come from the commit message alone.
- **PR description:** not handed over. `handover/pr-description.md` and its `handover/` directory do not exist, so the description is unread and the report names it as missing.
- **Drift script:** run against the base. It parses only Java, Kotlin, Groovy and Scala, so it printed nothing for this Python change. I read the changed members by hand instead.
- **Previous report:** none.

## Item 1: comments consistent with the code and with each other

**Finding 1.1 (substantive): the `page_range` docstring does not state its contract.** `paginate.py:27-35`
- **Coined term.** The docstring uses "slot" twice in the first sentence.
  - It has no source: the field has no definition for it in this sense, the base does not use it (`git grep -i slot 669de41` finds nothing), and no parameter is named for it.
  - Request: use "item", which `page_count` and `page` already use ("``total`` items", "the items on page").
- **Dense first sentence.** "the indexes of the first and the last slot of page ``number`` as a full page" needs two reads, and "as a full page" is the over-compressed part.
  - Request: spell out what comes back and what is assumed. For example: "Return the indexes of the first and the last item of page ``number``, counting pages from 1, as a tuple ``(first, last)``. Both indexes are inclusive, and the page is taken to hold ``per_page`` items."
  - Inclusive versus exclusive is the fact a caller most needs. `page()` slices with an exclusive end, so `items[first:last]` would drop an item, and the docstring never says so.
- **Sentence about items.** "On the last page, the second index can lie past the last item." The function receives no item count, so it cannot know which page is last. This sentence is true of any page past the end of some sequence.
  - Request: "The result does not depend on how many items there are, so the last index can lie past the end of a sequence."

**Finding 1.2 (substantive): the `Raises` list is incomplete.** `paginate.py:31-32`
- It lists only `number < 1`. `per_page` is accepted unchecked: `page_range(1, 0)` returns `(0, -1)`, and `page_range(1, -3)` returns `(0, -4)`.
- `page_count`, the sibling in the same file, documents and enforces `per_page < 1`. A reader comparing the two would assume `page_range` does the same.
- Request: validate `per_page` the way `page_count` does and list it under `Raises`, or state in the docstring that it is not checked.

**Finding 1.3 (taste): `cli.py:1`, "no console script calls it yet".** "Yet" dates the sentence. `pyproject.toml` has no `[project.scripts]`, so the claim is true today.
- A version or an issue reference would last longer.
- Expect this to be declined.

**Finding 1.4 (substantive): the `main` docstring leaves out what `main` returns and what its failure paths do.** `cli.py:9`
- It does not mention that `main` returns `0` (an exit code) or that `argv` replaces `sys.argv[1:]` when given. It says "on the command line" even for the `argv` case.
- Wrong argument counts, non-integer arguments and `page_count`'s own `ValueError` all escape as tracebacks. The `a, b = (…)` unpacking gives "not enough values to unpack", which does not name the usage.
- Request: either state this ("Raises ``ValueError`` if it is not given two integers"), or add a usage message and a non-zero return.

**Finding 1.5 (substantive): the `__main__`-less module cannot be run as `python -m textkit.cli`.** `cli.py`
- Nothing calls `main()`, and there is no `__main__` guard.
- The commit message says `textkit.cli.main()` "prints page_count()" — this holds only when something calls it. Worded as a function, the claim holds. No change is needed unless the module is meant to run.
- Label: **taste**. Mentioned for completeness, and it is not requested.

## Item 2: claimed cases covered

| Claimed case (commit message) | Test |
| --- | --- |
| `page_range(number, per_page)` returns the first index of page `number` | **none** |
| `page_range` returns the last index of a full page | **none** |
| `page_range` raises `ValueError` for `number < 1` (the docstring claims it) | **none** |
| `main()` prints `page_count()` for two integers | **none** |

**Finding 2.1 (substantive): there are no tests for `page_range` or for `cli.main`.** `tests/test_paginate.py` is unchanged, and there is no `tests/test_cli.py`. Both new members are claimed in the commit message and fully testable in-process.
- Request: add tests to `tests/test_paginate.py` for `page_range`.
  - It needs `(1, 5) == (0, 4)`, `(2, 5) == (5, 9)` and a one-item page such as `(3, 1) == (2, 2)`.
  - It needs `number=0` and `number=-1` raising `ValueError` as separate tests.
- Add a test for `main` that calls `main(["11", "5"])` with `capsys` and asserts the output is `3\n` and the return is `0`.

**Finding 2.2 (substantive): the PR title makes a claim the diff does not carry.** Title as handed over: "Count a partial last page in page_count() and reject a per_page below 1 in page()".
- Merge base to this tree changes `page_count` (`total // per_page` → `(total + per_page - 1) // per_page`), adds `test_page_count_counts_partial_last_page`, adds `page_range` and adds `cli.py`.
- The first half holds. The second half does not: `page()` is untouched and has no `per_page` check (`page(items, 1, 0)` returns `[]`), and the `per_page < 1` check in `page_count` was already in the base.
- Request: delete the false part, giving "Count a partial last page in page_count()". No other claim is added.
- The description is unread, so it was not checked, and the reverse reading ("each hunk is claimed") was not done. That reading needs both fields.

**Finding 2.3 (substantive): the test for a design reason is missing.** The title says `page()` rejects `per_page < 1`, and no test would fail if it did not.
- Either `page()` gets the check and a test, or the claim goes (see 2.2).

No command line is added, so there are no documented commands to compare.

## Item 3: boundaries, partitions, and the negative control

**Finding 3.1 (substantive): for `page_range`, nothing is tested, so no boundary is.** The partitions to cover:
- `number`: `1` (the minimum), `0` (just outside), a negative value, and a value past any realistic last page.
- `per_page`: `1` (the smallest page), `0`, and negative. Invalid values are tested alone.
- The control for the negative cases is a valid `number`, which the `(1, 5)` case supplies.

**Finding 3.2 (substantive): for `main`, nothing is tested, and every invalid partition is untested.** Each should be a separate test:
- one argument;
- three arguments;
- a non-integer argument;
- `per_page = 0`, which propagates `page_count`'s `ValueError`;
- a negative `total`.

The control is the valid `["11", "5"]` case.

**Finding 3.3 (taste): partial-page boundaries for `page_count`.** Existing tests cover `10,5`, `11,5` and `0,5`. A `(1, 5) == 1` case would pin the smallest partial page, and `(5, 5) == 1` the exact single page. Optional.

No state left by an earlier version is read, no setting reaches a new consumer, no mechanism is replaced, and no limit is set, so those paragraphs of the item do not apply.

## Item 3a: level, placement, and the environment

**Finding 3a.1 (substantive, folded into 2.1):** the smallest level is in-process, so no larger test is owed. `page_range` is a pure function, and `main` takes `argv` and prints, so `capsys` observes it. `page_range` tests belong beside the existing tests in `tests/test_paginate.py`, which already imports from `textkit.paginate`. `main` tests belong in a new `tests/test_cli.py`, since the unit is new. `pyproject.toml` already sets `testpaths` and `pythonpath`, so no setup is needed.

## Item 4: names by content, not by position

None. I checked the added names (`page_range`, `main`), the docstrings and the new test name in the PR diff. None refers to a thing by ordinal or position.

## Item 5: the failure report

None in the added code, because no new tests exist. The existing tests use plain `assert a == b`, which pytest prints with both operands. `pytest.raises(..., match=...)` pins message strings, which is existing code outside this change.

For the tests requested in 2.1, each `page_range` assertion should be an equality on the tuple, and each `main` assertion an equality on `capsys.readouterr().out` and on the return value.

## Item 6: what the writer says it verified

None stated. The change carries no red run on the base commit, no mutation verdict, and no tests to run one against (finding 2.1). This was not supplied by running the suite.

## Item 7: siblings of the change

**Finding 7.1 (substantive): the same `per_page` defect exists in `page()`.** `paginate.py:21-24`
- Same defect: `page(items, 1, 0)` returns `[]`. `page(items, 1, -2)` slices `items[0:-2]`, which returns most of the list. This is the more severe case.
- The title of this PR says `page()` rejects it, and the code does not. `page_range` has the same hole (1.2).
- Request: add the check to both in this change, with a test each, or name `page()` as a follow-up in the description. Do not leave it unsaid.

**Finding 7.2 (substantive): the README lists the public functions and omits `page_range`.** `README.md:18-24`
- The usage block names `page_count` and `page` and not `page_range` or `textkit.cli`.
- Request: add one line for `page_range`, showing that its last index is inclusive. `page_count(11, 5)` and `page(items, 2, 5)` are the existing style.
- I read "Paginaton" in the first line as an existing typo, outside this change.

**Finding 7.3 (taste): shared logic.** `page_range` repeats `page()`'s `number < 1` check and its `(number - 1) * per_page` start. A small private helper would keep the two in step. Two lines each, so it can be declined.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `page_range` docstring: coined "slot", dense first sentence, no statement of inclusive end, misleading "last page" sentence | Substantive | `src/textkit/paginate.py:27-35` | 1 |
| `Raises` list omits `per_page`, which `page_range` accepts unchecked (`(0, -1)` for `per_page = 0`) | Substantive | `src/textkit/paginate.py:31-35` | 1 |
| `main` docstring omits the return value, the `argv` override and the failure behavior | Substantive | `src/textkit/cli.py:9` | 1 |
| "no console script calls it yet" dates the sentence | Taste | `src/textkit/cli.py:1` | 1 |
| Module cannot be run as a script; no `__main__` | Taste | `src/textkit/cli.py` | 1 |
| No tests for `page_range` or for `main()` | Substantive | `tests/` | 2 |
| PR title claims "reject a per_page below 1 in page()", which this diff does not do; delete that part | Substantive | PR title | 2 |
| No test would fail if the title's `page()` design were replaced by the alternative | Substantive | `tests/test_paginate.py` | 2 |
| `page_range` boundaries (`number` 1, 0, negative; `per_page` 1, 0, negative) untested | Substantive | `tests/test_paginate.py` | 3 |
| `main` invalid partitions (argument count, non-integer, `per_page` 0, negative total) untested | Substantive | `tests/test_cli.py` (new) | 3 |
| Extra `page_count` boundaries `(1,5)` and `(5,5)` | Taste | `tests/test_paginate.py` | 3 |
| Tests belong at the in-process level: `test_paginate.py` for `page_range`, a new `test_cli.py` for `main` | Substantive | `tests/` | 3a |
| No red run or mutation verdict stated | Substantive | change as a whole | 6 |
| `page()` has the same `per_page` defect, and the title claims otherwise | Substantive | `src/textkit/paginate.py:21-24` | 7 |
| README usage omits `page_range` | Substantive | `README.md:18-24` | 7 |
| `page_range` repeats `page()`'s `number` check and start arithmetic | Taste | `src/textkit/paginate.py:27-35` | 7 |

**Checks that could not be done:**
- The PR description could not be read, because `handover/pr-description.md` does not exist. The description check and the reverse reading of the PR diff were therefore not done.
- The drift script does not parse Python, so the comment-drift list was built by hand.
- No task statement was handed over, so the claimed cases come from the commit message alone.
