# Final review

## Run 1 (range 954889c..abb6644)

The reviewer's report, as given:

The change itself is correct: all four entry points now go through `canonical_sku` and all 16 tests pass. Two ledger rows (R4 and R2) cite evidence that doesn't support their status, and the abb6644 fix has no test behind it.

# Final review of `954889c..HEAD` (4a2ebf0, abb6644)

There is no previous report of this form, so there is no carry-over table. Skills applied: final-review, with test-authoring and pythondoc-authoring rules where they bear.

## Ledger evidence check (fixed and declined rows)

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F1 | fixed | **Yes.** `results/tests-before.txt` (954889c with the new tests copied in) shows `Cart.add` red on `'AB-100\n'`, `' ab-100\t'` and `'ab-100\r\n'`. They are green at HEAD. |
| F2 | fixed | **Yes.** The same file shows `match_return` red on `'ab-100'`, `'Ab-100'`, `' ab-100\t'` and `'ab-100\r\n'`; green at HEAD. review.json files F2 under class C2, and the ledger regroups it into C1 (same root cause). That regrouping is sound. |
| B1 | fixed | **Yes.** `Stock.reserve` is red on the three whitespace rows and green at HEAD. The check and the decrement use the same canonical key (`shop/stock.py:16`). |
| R1 | declined | **Yes.** U+FEFF and U+200B are not whitespace, so they fall outside "any letter case and surrounding whitespace". I found no "Only majors" statement in the repository, so the limit clause can't be checked here. The first reason stands without it. |
| R2 | declined | **No (substantive).** The evidence says "same result at start". That holds for `lookup`, `Cart.add` and `Stock.reserve`, which called `.upper()` at 954889c. It is false for `match_return`. I ran it: at 954889c, `match_return([("SK-1",1)], "ſk-1")` gives `None` and `match_return([("FF-2",1)], "ﬀ-2")` gives `None`; at HEAD the first gives `("SK-1", 1)`, so the fix changed that result. Request: restate the evidence (it changes for `match_return`, because F2 added upper-casing) and decide on that basis, or upper-case ASCII only. |
| R3 | declined | **Partly.** "None of these forms exists in `shop/`" holds: a grep of `shop/` for `upper(`, `lower(`, `strip(`, `casefold` and `replace(` finds only `catalog.py:9`. But "the record says the check matches names containing `sku`" rests only on the `_is_sku` docstring. The commit message and the test name promise more (see the item 1 finding), so the decline leaves an overclaim in place. |
| R4 | fixed | **No (substantive).** The fix itself is right. The evidence doesn't show it. `check-before.txt` is the check run against 954889c's `shop/` (it flags `cart.py:14`, `returns.py:9`, `search.py:6`, `stock.py:14`, the pre-canonical code). `check-after.txt` is a run against HEAD's `shop/`. `shop/` has no subdirectory, so the non-recursive check from 4a2ebf0 gives exactly the same two outputs; I ran it and it does. Neither file can tell `glob` from `rglob`. I added a nested `shop/pos/scanner.py` containing `sku.strip().upper()`: the 4a2ebf0 check passes it and the abb6644 check flags `pos/scanner.py:2 scan`. That is the evidence the row needs, and no committed test carries it (item 2). |
| R5 | declined | **Yes.** The canonical-key precondition is documented at `catalog.py:13`, `stock.py:8` (`levels` docstring) and `returns.py:9`. It is outside the task. |

F3 is `excluded`, not fixed or declined. No row is `open`.

## Item 1: Comments consistent with the code and with each other

`comment-drift.py` printed nothing because it parses only Java, Kotlin, Groovy and Scala. I checked the Python members by hand:
- **`Cart.add`** (code changed, docstring unchanged): "Returns False … for a quantity below 1" is false. This is ledger F3, excluded by the stated limit, so I don't refile it.
- **Still true:** the docstrings of `match_return`, `Stock.reserve` and `lookup`.
- **`canonical_sku`** (new docstring): it agrees with the `Catalog` docstring's definition of canonical form. "Canonical" has a source in the base code (`catalog.py`), so it is not a coinage.

Findings:
- **Overclaiming test name and commit message (substantive).** The name `test_only_canonical_sku_changes_the_case_or_whitespace_of_a_sku` (`tests/test_sku_canonical_owner.py:45`) and the 4a2ebf0 message ("fails when code under shop/ changes the case or whitespace of a SKU anywhere but canonical_sku") claim more than the check detects. It matches only names or attributes containing "sku" and calls of the form `x.upper()`. It misses `code.upper()`, `str.upper(sku)` and aliases. A reader would trust it to catch those. Request: narrow the name or add a docstring stating the scope that `_is_sku` states.
- **`canonical_sku` first sentence (taste).** `shop/catalog.py:5`, "Return the canonical form of a SKU as staff type it or the scanner sends it", can be misread as returning the SKU in the form staff type it. "Return the canonical form of a SKU given as staff type it…" reads one way only.

## Item 2: Claimed cases covered

Coverage of the task statement:
- **Cart, returns, stock, lookup × upper, lower and mixed case × leading space, trailing tab, `\n`, `\r\n`:** `SkuEntryPointsTest.test_any_case_and_surrounding_whitespace_name_the_item`, one subtest per entry point and SKU. Covered.

Coverage of the 4a2ebf0 message:
- **One owner of the canonical form:** `test_only_canonical_sku_changes_the_case_or_whitespace_of_a_sku`, with its self-check `test_the_check_flags_a_sku_and_ignores_another_value`. Covered.

Coverage of the abb6644 message ("every module under shop/"):
- **No test (substantive).** The self-check calls `sku_normalizations` directly and skips the file walk, and `shop/` has no subpackage. Request: move the walk into a function that takes a root, and test it on a temporary tree with a nested module. That test is red with `glob` and green with `rglob`.

No hunks fall outside the claims, and no commands are documented.

## Item 3: Boundaries, partitions, and the negative control

- **Negative control:** present. `test_whitespace_inside_or_another_sku_names_no_item` covers inner whitespace (`"AB -100"`) and a longer SKU (`"ab-1000\n"`), and it passes at both revisions.
- **Empty value missing (substantive).** No case covers `""` or a whitespace-only scan such as `"\n"`. Either canonicalizes to `""`, and that boundary is untested at every entry point. Request: add `""` and `"\n"` to the negative list.
- **Pre-existing state:** catalog, stock and order keys are a documented precondition (R5). No mechanism or limit is replaced.

## Item 3a: Level, placement, and the environment

All tests run in-process. The cross-entry-point table sits in a new `tests/test_sku_entry_points.py` and repeats the `Catalog({"AB-100": ("Mug", 900)})` fixture. The earlier per-unit tests (`test_add_lowercase_sku`, `test_match_scanned_sku`, the `test_lookup_*` cases, `test_reserve_lowercase_sku`) now duplicate rows of that table. Folding them in is taste.

## Item 4: Names by content, not by position

None. Subtest ids are `entry_point` and `sku`, and no name or message uses an ordinal.

## Item 5: The failure report

None substantive. `assertEqual(True, finds(sku), f"{entry_point}({sku!r})")` names the case. One taste point: `match_order_line` and `look_up` reduce the result to a bool, so a failure doesn't print what was actually returned.

## Item 6: What the writer says it verified

The red run is stated for F1, F2 and B1 (`results/tests-before.txt`). For R4, the stated before and after runs don't exercise the defect (see the ledger table).

## Item 7: Siblings of the change

`canonical_sku` has four callers: `cart.py:16`, `returns.py:11`, `search.py:8` and `stock.py:16`. These are all the raw-input entry points in `shop/`. The only other SKU-taking member is `Catalog.get`, which takes canonical SKUs by its contract. None missed.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| R4's before and after runs can't tell `glob` from `rglob`; the evidence doesn't support "fixed" | Substantive | `results/check-before.txt`, `results/check-after.txt` | Ledger |
| R2's "same result at start" is false for `match_return` (`"ſk-1"` was `None`, is now a match) | Substantive | `shop/returns.py:11` | Ledger |
| "Every module under shop/" has no test with a nested module | Substantive | `tests/test_sku_canonical_owner.py:47` | 2 |
| Owner-check test name and 4a2ebf0 message claim more than the check detects | Substantive | `tests/test_sku_canonical_owner.py:45` | 1 |
| No empty or whitespace-only SKU case | Substantive | `tests/test_sku_entry_points.py:46` | 3 |
| `canonical_sku` first sentence can be misread | Taste | `shop/catalog.py:5` | 1 |
| Per-unit SKU-form tests duplicate the entry-point table | Taste | `tests/test_cart.py:15` et al. | 3a |
| Entry-point helpers reduce results to bool | Taste | `tests/test_sku_entry_points.py:14` | 5 |

The drift script doesn't parse Python, so I checked item 1 by hand. The "Only majors" limit the ledger cites isn't recorded anywhere in the repository, so I couldn't verify it. My R4 and R2 runs used throwaway copies in the scratchpad; no repository files were changed.

---

What became of it: the five substantive findings are rows R2, R3, R4 (evidence restated or replaced), FR1, and FR2, settled in `103299d`, which changes only tests this run added. The three taste points are FR3, declined. By step 6, a fix to this run's own tests gets no new independent-review round, so final-review was not run again. Rows written after this run: FR1, FR2, FR3, and the new evidence of R2, R3, and R4.
