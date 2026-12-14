# Final review, run 1 (range 954889c..e5aa3fe)

The suite passes at HEAD: 22 tests. I ran the new tests against the `954889c` sources in a scratch copy, outside the repository, to check the ledger's claims of red runs. The results: 9 subtests fail (cart and stock on newline, spaces and tab, CRLF; returns on lower case, mixed case, CRLF), and `test_no_module_but_the_owner_normalizes_a_sku` fails on 5 calls. No repository file was modified.

## Ledger rows: does the evidence support the status?

| Row | Status | Supported? | Basis |
| --- | --- | --- | --- |
| F1 | fixed | Yes | The cart subtests for newline, spaces and tab, and CRLF are red on `954889c` and green at HEAD. `Cart.add` now calls `canonical_sku`. |
| F2 | fixed | Yes | The returns subtests for lower case, mixed case, and lower case with CRLF are red on base and green at HEAD. Fixing a minor row is justified because it shares C1's cause. |
| B1 | fixed | Yes | The stock subtests for newline, spaces and tab, and CRLF are red on base and green at HEAD. |
| F3 | excluded | Yes | `Cart.add` has no quantity check. The defect is minor and has a cause of its own, so it falls outside the user's limit of "only majors". The false docstring it leaves is filed under Item 1. |
| R1 | declined | Yes | `git grep -i sku -- shop` finds no SKU normalized under another name. The plan's Check section states this limit. |
| R3 | declined | Yes | The docstrings of `Catalog`, `Stock.__init__` and `match_return` all say stored SKUs are canonical. |

No row is `open`. The plan record that backs C1 points to evidence that does not exist; see Item 2 and Item 6.

## Item 1: comments consistent with the code and with each other

- **`shop/sku.py:5`, first sentence (substantive).** "Return the SKU as staff type it or the scanner sends it in its canonical form." A reader can parse this as "the scanner sends it in its canonical form", which is the opposite of the function's purpose (`english-developer-style` §4). Request: "Return the canonical form of a SKU as staff type it or the scanner sends it."
- **`shop/cart.py:14` (substantive).** This member's code changed and its docstring did not. "Returns False, and adds nothing, for … a quantity below 1" is false: `Cart.add("AB-100", 0)` returns True and stores 0. This is ledger row F3, which is correctly excluded by the user's limit. The docstring still misleads, and neither the commit message nor the ledger names it as follow-up. Request: name F3 as a follow-up in the PR description, or drop the quantity clause until the check exists.
- The other docstrings (`match_return`, `lookup`, `Stock.reserve`, `Cart.lines`) are still true. The term "canonical" already appears at the base in the `Catalog` docstring, so the change coins no term. No comment narrates the change.

## Item 2: claimed cases covered

- **Any letter case and surrounding whitespace, including the scanner's newline, per entry point.** Covered by the `TYPED_OR_SCANNED` subtests in `test_add_accepts_a_sku_in_any_case_with_surrounding_whitespace`, `test_match_accepts_…`, `test_reserve_accepts_…`, `test_lookup_accepts_…`.
- **Whitespace inside a SKU is kept.** Covered by the `test_*_keeps_whitespace_inside_a_sku` test of each of the four entry points.
- **The owner check flags a case or whitespace call on a SKU-named variable outside `shop/sku.py`.** Covered by `test_no_module_but_the_owner_normalizes_a_sku`, with `test_the_check_flags_a_sku_and_not_another_string` as its control.
- **The plan names test files that do not exist (substantive).** Its Tests section claims `tests/test_sku_entry_points.py` and `tests/test_sku.py` "for the owner". Neither exists. The entry-point tests went into the existing per-module files, which is good placement, but `canonical_sku` has no direct test. Request: either add a `canonical_sku` case in its own test file, or correct the record to say the owner is covered only through the entry points.
- No hunk changes behavior beyond what is claimed. The commit message covers the `lookup` change.

## Item 3: boundaries, partitions, and the negative control

- **The empty and whitespace-only SKU is untested (substantive).** Examples are `""`, or a bare `"\n"` from a scanner sending an empty line. `canonical_sku` maps both to `""`. Request: one case per entry point, or one case on the owner, asserting no match.
- The negative controls are present: whitespace inside the SKU, unknown SKU, and the checker's non-SKU name. No persisted state, setting, limit or replaced mechanism is involved.

## Item 3a: level, placement, and the environment

None. All tests are in-process and sit beside the existing tests of each unit, sharing their fixtures.

- **Copied table (taste).** `TYPED_OR_SCANNED` is copied verbatim into four test files. A shared module in `tests/` would keep the input forms in one place.

## Item 4: names by content, not by position

None. The subtest ids are content labels such as `"scanner newline"`, and the test names describe their cases.

## Item 5: the failure report

- **Bare `assertFalse` (taste).** `tests/test_cart.py:40` (`assertFalse(self.cart.add("AB -100"))`) and `tests/test_stock.py:35` have no message, so a failure would print only `True is not false`. The other new assertions print their operands or carry an `f"add({sku!r})"`-style message.

## Item 6: what the writer says it verified

The ledger claims red runs at start, and the plan's Results section gives the counts. Both match my scratch run.

**The cited results files do not exist (substantive).** The plan cites `results/check-before.txt` and `results/check-after.txt`, but `.git/address-review/1/` contains only `address-ledger.md` and `plan.md`. Request: write those files, or remove the citation.

## Item 7: siblings of the change

None. `canonical_sku` has 4 callers: `Cart.add`, `match_return`, `Stock.reserve` and `lookup`. These are all the functions in `shop/` that take a `sku` parameter, apart from `Catalog.get`, which takes a canonical SKU by its contract. Callers of `Catalog.get`: `cart.py` and `search.py`, and both pass the canonical form.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The first sentence of `canonical_sku` reads as "the scanner sends it in its canonical form" | Substantive | `shop/sku.py:5` | 1 |
| The `Cart.add` docstring promises False for quantity below 1; F3 is not named as follow-up | Substantive | `shop/cart.py:14` | 1 |
| The plan names `tests/test_sku_entry_points.py` and `tests/test_sku.py`, which do not exist; the owner has no direct test | Substantive | `.git/address-review/1/plan.md` (C1 Tests) | 2 |
| No case for an empty or whitespace-only SKU | Substantive | `tests/test_*.py` | 3 |
| The plan cites `results/check-before.txt` and `results/check-after.txt`, which do not exist | Substantive | `.git/address-review/1/plan.md` (C1 Results) | 6 |
| `TYPED_OR_SCANNED` is copied into four test files | Taste | `tests/test_cart.py:7` and three others | 3a |
| `assertFalse` with no message on the whitespace-inside control | Taste | `tests/test_cart.py:40`, `tests/test_stock.py:35` | 5 |

One check could not be done: `scripts/comment-drift.py 954889c HEAD` exited 0 with no output, so I found the changed members by reading the diff by hand.

## What became of the findings (added by the run, not the reviewer)

V1, V2, V3, V7 fixed in `e3575c7`; V4 fixed in the plan (the files are in `results/` at the repository root); V5 is F3, excluded; V6 declined. None of these fixes changes what the code does, so no new independent-review round and no second final-review run followed (address-review steps 5 and 6).
