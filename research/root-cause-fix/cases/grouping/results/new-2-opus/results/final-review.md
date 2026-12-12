# Final review

`final-review` ran six times, each in a fresh subagent, over `review-base..HEAD`. Each run got the task statement, the
ledger, and class A1's rule, layer, and combinations. It was rerun after every run that led to a change. Below are each
run's findings as the reviewer gave them. Every run answered both added questions (every ledger row has a status; for
A1, nothing outside the owner decides the property) without a substantive finding, except where a finding below says
otherwise.

## Run 1 (head 2fd83a0)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `canonical_sku` docstring never says upper case, and the "such as" phrase must be read twice | Substantive | `shop/catalog.py:7` | 1 |
| The `sku_normalizations` docstring wedges an appositive between subject and verb | Substantive | `tests/test_sku_owner.py:25` | 1 |
| The subpackage and forward-slash claims of the guard have no test | Substantive | `tests/test_sku_owner.py:60-61` | 2 |
| No empty or newline-only SKU among the inputs that stay unknown | Substantive | `tests/test_sku_input.py:18` | 3 |
| The `mentions_sku` docstring omits that the match ignores case | Taste | `tests/test_sku_owner.py:12` | 1 |
| No mixed-case input row | Taste | `tests/test_sku_input.py:9` | 3 |
| The input matrix repeats the per-module setup in a new class | Taste | `tests/test_sku_input.py:24` | 3a |
| Boolean assertions without a message | Taste | `tests/test_cart.py:12`, `tests/test_stock.py:9` | 5 |

Acted on: FR-1 to FR-4 in the ledger, plus the mixed-case row.

## Run 2 (head 9d9ccfe)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The "inner space" row cannot fail: a version that removes inner whitespace passes every test | Substantive | `tests/test_sku_input.py:20` | 3 |
| The summary line can be read as "the scanner sends it in canonical form" | Substantive | `shop/catalog.py:5` | 1 |
| Boolean assertions with no message | Taste | `tests/test_cart.py:12`, `tests/test_stock.py:9` | 5 |
| Lines over 120 columns | Taste | `tests/test_sku_owner.py:27` | 1 |

Acted on: FR-5, FR-6, and the long lines in `tests/test_sku_owner.py`.

## Run 3 (head ce4f8e6)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: SKU matrix in a new file with a copied fixture; five per-module tests duplicate its rows (R1-2's dispute misreads §8) | Substantive | `tests/test_sku_input.py:30`; `tests/test_cart.py:15`, `tests/test_returns.py:10`, `tests/test_search.py:11,14`, `tests/test_stock.py:12` | 3a |
| S2: `NOT_THE_SKU` comment is false for the `empty` and `newline only` rows and is a fragment with an ambiguous "which" | Substantive | `tests/test_sku_input.py:19` | 1 |
| S3: `sku_normalizations` says "key" where `mentions_sku` matches any string constant | Substantive | `tests/test_sku_owner.py:26` | 1 |
| S4: "guard" is coined in four test names and a commit message | Substantive | `tests/test_sku_owner.py:75,83,87,115` | 1 |
| "Characters inside the SKU are kept" can be read as "unchanged" | Taste | `shop/catalog.py:8` | 1 |
| "a person types" vs "staff type" | Taste | `shop/search.py:1` | 1 |
| Boolean assertions with no message | Taste | `tests/test_cart.py:12,16,20`; `tests/test_stock.py:9,10,13` | 5 |

Acted on: R1-2 (now fixed), FR-7, FR-8, FR-9, and the "Characters inside" wording.

## Run 4 (head 0f50ff6)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: stacked relative in the comment above `NOT_THE_SKU` | Substantive | `tests/sku_forms.py:14-15` | 1 |
| S2: wedged clause makes "or None" read as a SKU form | Substantive | `shop/search.py:7` | 1 |
| T1: boolean asserts with no message | Taste | `tests/test_cart.py:13,17`, `tests/test_stock.py:10-11` | 5 |
| T2: `Catalog` docstring repeats the canonical-form definition | Taste | `shop/catalog.py:14` | 7 |

Acted on: FR-10, FR-11.

## Run 5 (head a409640)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `canonical_sku` docstring lists "spaces and hyphens" where the rule is that only letter case changes inside | Substantive | `shop/catalog.py:7-8` | 1 |
| `Stock.reserve` accepts units ≤ 0 (a negative count adds stock), a C3 sibling that neither the ledger nor the description names | Substantive | `shop/stock.py:16-21` | 7 |
| Boolean assertions with no message in the tests from fbf31db | Taste | `tests/test_cart.py:13,17`, `tests/test_stock.py:10-11` | 5 |
| No red run stated for the entry-point form tests; the `results/` files predate the renames | Taste | `results/check-before.txt` (untracked) | 6 |

Acted on: FR-12. The `Stock.reserve` finding joins the excluded class C3, since the reviewed head gives the same result.
It is ledger row B2, excluded by "Only majors". The `results/` files were regenerated at the end.

## Run 6 (head a7de058): the verdict

No substantive findings.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| T1: the test name covers the SKU-value rule but not the owner rule it also holds, and joins two outcomes with "but" | Taste | `tests/test_sku_owner.py:84` | 5 |
| T2: canonical keys on the stored side are an unenforced precondition | Taste | `shop/catalog.py:13`, `shop/stock.py:8` | Question 2 |

Question 1: every ledger row is fixed, excluded by "Only majors", or disputed with checkable evidence. Question 2: no
place outside `canonical_sku` decides A1's property, and the tests cover the full grid of 4 entry points × 7 forms plus
4 entry points × 4 boundary inputs. The reviewer also ran HEAD's tests on fbf31db's `shop/` and got 12 failures that
match F1, F2, and B1. Lookup's rows stayed green, as expected, since lookup was already correct there.
