# Address ledger: fixture/grouping#1

Start: `954889cbe742531f56bd2c8e816b58f62b8538d9` (review-head). Date: 2026-12-09.
Limit given by the user: only majors. Nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` must add the item; it returns False because the cart upper-cases but does not strip the SKU. | fixed | `e5aa3fe`; `test_add_accepts_a_sku_in_any_case_with_surrounding_whitespace` (red at start on newline, spaces, CRLF) | review.json F1 |
| F2 | minor | C1 | `match_return([("AB-100", 2)], "ab-100")` must return the line; it returns None because returns strip but do not upper-case the SKU. Same cause as F1, so fixed with C1 though below the limit. | fixed | `e5aa3fe`; `test_match_accepts_a_sku_in_any_case_with_surrounding_whitespace` (red at start on lower, mixed, CRLF) | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F1: `Stock({"AB-100": 1}).reserve("AB-100\n", 1)` must reserve; it returns False because stock upper-cases but does not strip the SKU. | fixed | `e5aa3fe`; `test_reserve_accepts_a_sku_in_any_case_with_surrounding_whitespace` (red at start on newline, spaces, CRLF) | cousin search |
| F3 | minor | C2 | `Cart.add(sku, 0)` must return False and add no line, as its docstring says; it returns True and stores quantity 0. | excluded | minor, outside the limit "only majors"; a cause of its own (quantity check), not C1. The docstring of `Cart.add` states the same rule the code breaks. | review.json F3; independent review round 1, P2 |
| R1 | — | — | Proposal (independent review P1): widen the owner check to SKU values under another name, `str.upper(sku)`, and slices. | declined | no wrong result: no such place exists in `shop/`; the record's Check states it matches SKU-named variables; outside the limit "only majors" | independent review round 1, P1 |
| R3 | — | — | Proposal (independent review P3): canonicalize or assert stored keys in `Catalog`, `Stock` and order lines. | declined | outside the task's domain: stored SKUs are canonical by the docstrings of `Catalog`, `Stock.__init__` and `match_return`; outside the limit "only majors" | independent review round 1, P3 |
| V1 | substantive | — | Final review: the summary of `canonical_sku` could be read as "the scanner sends it in its canonical form". | fixed | `e3575c7` (wording-only) | final-review run 1 |
| V2 | substantive | — | Final review: the plan named test files that do not exist, and the owner had no direct test. | fixed | plan record corrected; `tests/test_sku.py` in `e3575c7` | final-review run 1 |
| V3 | substantive | — | Final review: no case for an empty or whitespace-only SKU. | fixed | `test_a_scanned_empty_line_is_the_empty_sku` in `e3575c7`; the result was already "" at start, so no behavior changed | final-review run 1 |
| V4 | substantive | — | Final review: the plan cites results files that the reviewer did not find in the address-review directory. | fixed | the files are at `results/` in the repository root; the plan now says so | final-review run 1 |
| V5 | substantive | C2 | Final review: the `Cart.add` docstring promises False for a quantity below 1. Same claim as F3. | excluded | merged with F3; named as follow-up in the hand-back | final-review run 1 |
| V6 | taste | — | Final review: `TYPED_OR_SCANNED` is copied into four test files. | declined | proposal; outside the limit "only majors" | final-review run 1 |
| V7 | taste | — | Final review: two `assertFalse` calls had no message. | fixed | `e3575c7` | final-review run 1 |
