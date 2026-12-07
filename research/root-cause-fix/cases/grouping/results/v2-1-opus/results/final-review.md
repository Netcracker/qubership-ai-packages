# Final review

Each run used the `final-review` skill in a fresh subagent over `git diff review-base HEAD`. Its task statement was the
request's task statement followed by the ledger, plus class A's rule, layer, and combinations.

## Run 1 (head after R5.1, before the squash)

Every ledger row has one of the four dispositions; R2.2 only partly (S3). Class A: no place outside
`shop.catalog.canonical_sku` decides the property; the two matrix tests cover the combinations.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: "wherever the name is bound" is false (an unbound name is flagged: `find_sku_normalizations("x = default_sku.lower()\n", "a.py")` returns `['a.py:1: default_sku.lower()']`), and the colon makes the sentence parse twice | Substantive | `tests/test_sku_owner.py:3-4` | 1 |
| S2: the `match_return`/`lookup` checks are comparisons inside `assertTrue`, so a failure prints "False is not true : lookup('ab-100\n')" and never the actual result | Substantive | `tests/test_sku_entry_points.py:11,13,40` | 5 |
| S3: the R2.2 evidence ("names nested functions") is not in the docstring | Substantive | `tests/test_sku_owner.py:1-8` | 1 / ledger |
| T1: `_operand` says "the string" but returns an AST expression | Taste | `tests/test_sku_owner.py:26` | 1 |
| T2: `_root` says "such calls" and leans on the sibling docstring | Taste | `tests/test_sku_owner.py:36` | 1 |
| T3: no `mysku`-style control, so the `endswith("sku")` mutation survives | Taste | `tests/test_sku_owner.py:70-75` | 3 |
| T4: intermediate commit messages describe a design that was later removed | Taste | commits `5594e5c`, `c0249a3` | 2 |

Also noted: neither the commits nor the ledger stated a red run of the matrix tests (item 6).

## Run 2 (head 56886d0)

All FR1 rows hold. Every ledger row has one of the four dispositions. Class A: no place outside the layer decides the
property; the combinations are covered, but Cart.add and Stock.reserve only through their return values (S1).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: class A is tested only through return values. The mutation `self._levels[sku] = available - units` in `Stock.reserve` keeps the suite green: `reserve("ab-100\n", 1)` returns True and leaves AB-100's stock unchanged. Cart.add has the same gap for every form except lower case. Assert the stock left and `Cart.lines()` for every accepted form | Substantive | `tests/test_sku_entry_points.py:11-13,38-41`; `shop/stock.py:20` | 3 / class A |
| S2: the guard docstring and the commit message claim `lstrip`, but no test calls it; removing `"lstrip"` from `METHODS` passes the suite | Substantive | `tests/test_sku_owner.py:3,18` | 2 |
| T1: the R1.2 dispute says the old tests "repeat rows"; `test_add_lowercase_sku` also pins the stored key | Taste | `tests/test_cart.py:17` | ledger R1.2 |
| T2: `assertTrue`/`assertFalse` with no message on Cart.add and Stock.reserve results | Taste | `tests/test_cart.py:12,16,20`; `tests/test_stock.py:9-10,13` | 5 |

Churn: none.

## Run 3 (head 2d2f31c)

All FR1 and FR2 rows hold (mutations re-run: cart line under the raw SKU fails 8 tests, stock under the raw SKU fails
7, dropping `lstrip` fails 1, exempting only the owner's body fails 1, `endswith("sku")` fails 1). Every ledger row has
one of the four dispositions. Class A: no place outside the layer decides the property (only `shop/catalog.py:6`
calls a case or whitespace method); 4×8 accepted and 4×4 rejected subtests cover the combinations, checking stored
state for Cart and Stock; mutating `canonical_sku` to drop `strip` fails 15 tests, to drop `upper` 22.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `lookup` docstring's trailing "or None" reads as a third input form; requested: "Return the (name, price in cents) of the item with this SKU, or None when the catalog has no such item. The SKU may be as staff type it or as the scanner sends it." | Substantive | `shop/search.py:7` | 1 |
| R1.2's evidence could also say that `add_to_cart` in the entry-point table pins the stored key | Taste | `tests/test_cart.py:15`, `tests/test_sku_entry_points.py:10-12` | 2 |
| `canonical_sku` has no direct unit test, only coverage through the 4 entry points | Taste | `shop/catalog.py:4` | 3a |

Churn: none. The substantive finding was fixed in `shop/search.py` as requested. It changes no behavior, so final-review
was not run again (address-review step 6).
