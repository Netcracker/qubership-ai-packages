# Address ledger: fixture/grouping request 1

Start: `4760bdbf555426b16f6132a3bb1c7709a8befcc1` (review-head). Date: 2026-12-08.
Limit given at invocation: only majors. Nothing deferred. Sources: `review/review.json` (local request, no threads).

Grouping: review.json puts F1 in its class C1 ("The cart rejects a scanned SKU") and F2 in its class C2 ("A return in
lower case matches no order line"). Both come from one decision, each entry point normalizing a SKU on its own, so
this ledger merges them into one class, C1 here: "how an entry point turns a typed or scanned SKU into the canonical
form" (see `plan.md`). F2 is minor, but it is in scope under "only majors" because its class holds the major F1.
review.json's C3 keeps its id.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add` with a SKU the scanner sends, `"AB-100\n"`, must add the item; it returns False because the newline is kept. | fixed | `a539df0`; `test_add_sku_as_typed_or_scanned` fails before, passes after; guard check | review.json F1 (its class C1) |
| F2 | minor | C1 | `match_return` with a SKU typed in lower case, `"ab-100"`, must match the order line for `AB-100`; it returns None because case is kept. | fixed | `a539df0`; `test_match_sku_as_typed_or_scanned` fails before, passes after; guard check | review.json F2 (its class C2, merged into C1 here) |
| B1 | major (rated here) | C1 | Cousin of F1: `Stock.reserve` with a scanned SKU, `"AB-100\n"`, must reserve from `AB-100`; it finds no stock because the newline is kept. | fixed | `a539df0`; `test_reserve_sku_as_typed_or_scanned` fails before, passes after; guard check | found by the cousin search of C1 |
| F3 | minor | C3 | `Cart.add(sku, 0)` must return False and add nothing, as its docstring says; it returns True and stores a line of quantity 0. | excluded | outside the limit "only majors"; C3 has no major member | review.json F3 |

## Findings of this run's reviews

C1 tests: the evidence and controls of class C1. C1 check: the SKU normalization guard. All are part of C1's fix, so
the limit "only majors" does not apply to them.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | minor | C1 tests | `lookup` and `Stock.reserve` have no control case for whitespace inside a SKU. | fixed | `5f21afe`: `test_lookup_finds_nothing_for_inner_whitespace_or_empty_sku`, `test_reserve_rejects_inner_whitespace_and_empty_sku` | independent review round 1; final-review run 1 S5 |
| R2 | minor | C1 check | The guard's docstring says every SKU strip or re-case is reported; only calls whose receiver's root name contains "sku" are. | fixed | `5f21afe`, `c7aff8c`, `9a7205a`: the module docstring states the rule and lists what the guard does not see | independent review round 1; final-review run 1 S2 |
| R15 | — | — | The `a539df0` message says the guard fails on any other place that strips or re-cases a SKU. | answered | history is not rewritten; the `5f21afe` message states the guard's real criterion. Reword `a539df0` before merging if wanted | final-review run 1 S2; final-review run 3 S4 |
| R3 | — | — | Proposal: drop the single-input tests that the tables now cover. | declined | no wrong result; the user asked for majors only | independent review round 1; final-review runs 1–2 T2 |
| R4 | minor | — | Ledger row F2 does not say that F2 was regrouped from review.json's C2 into C1. | fixed | the Grouping paragraph above; F2's Source column | final-review run 1 S1 |
| R5 | minor | C1 check | The guard's constant and two test names used "owner", a term the repository does not define. | fixed | `5f21afe`: `NORMALIZER`, `test_ignores_canonical_sku`, `test_reports_a_sku_normalized_outside_canonical_sku` | final-review run 1 S3 |
| R6 | minor | C1 tests | Two control tests named a kept hyphen, but their inputs had no hyphen. | fixed | `5f21afe`: `test_canonical_sku_keeps_inner_whitespace_and_hyphen` checks `" ab-1 00\n"` gives `"AB-1 00"`; the cart and returns tests renamed | final-review run 1 S4 |
| R7 | minor | C1 tests | No entry point is tested with an empty SKU or a scan of only a newline. | fixed | `5f21afe`: `NOT_A_KNOWN_SKU` holds `""` and `"\n"` at all four entry points; `test_canonical_sku_of_whitespace_only_is_empty` | final-review run 1 S5 |
| R8 | — | — | Proposal: move `SKU_AS_GIVEN` and `NOT_A_KNOWN_SKU` into one shared test module. | declined | no wrong result; the user asked for majors only | final-review runs 1–2 T1 |
| R9 | minor | — | The ledger had no rows for this run's own review findings. | fixed | this table | final-review run 2 N1 |
| R10 | minor | C1 check | The guard did not report a SKU normalized through an index, such as `skus[0].upper()`, although its docstring said it did; the plan's Check said "name or attribute". | fixed | `c7aff8c`: `_receiver_name` walks subscripts; `test_reports_an_element_of_a_sku_collection` (fails at `5f21afe`), `test_ignores_an_attribute_of_another_object`; plan corrected | final-review run 2 N2 |
| R11 | minor | C1 check | The phrase "a ``sku`` name" in the `sku_normalizations` docstring reads as the identifier `sku`. | fixed | `1b15925`, `9a7205a`, then `af343df`: the docstring refers to the module docstring's rule, which now names calls, attributes, and subscripts and letter case | final-review run 2 N3; final-review run 3 S2; final-review run 4 N1 |
| R12 | minor | — | The plan said a mutation that removes all whitespace fails 11 subtests, including the empty and newline cases; it fails 9, and those two cases pass. | fixed | `results/mutation-remove-all-whitespace.txt` (9 failures); plan corrected | final-review run 2 N4 |
| R13 | minor | C1 check | The guard's list of blind spots leaves out two it has: a receiver with no root name, such as `(sku or "").strip()`, and code in any function named `canonical_sku` outside `shop/catalog.py`. | fixed | `6c05791`: both added to the module docstring (wording only) | independent review round 2 |
| R14 | — | — | The `5f21afe` message says the empty and newline-only controls catch a fix that removes all whitespace. | answered | history is not rewritten; the `c7aff8c` message corrects the claim. Reword `5f21afe` before merging if wanted | final-review run 2 N4; independent review round 2 |
| R16 | minor | C1 check | No test shows that only the root name of the receiver counts: a guard matching a "sku" name anywhere in the receiver passed every test. | fixed | `9a7205a`: `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver` (`labels[sku].strip()`), which fails on that variant | final-review run 3 S1 |
| R17 | minor | C1 check | The guard's docstring says the entry points' tests cover its blind spots; they catch only a wrong result there, not a second, correct copy. | fixed | `9a7205a`: the docstring says so | final-review run 3 S3 |
| R18 | minor | — | Two ledger rows marked a commit-message claim `fixed`, and one such claim had two rows. | fixed | R2 and R15 split; R12's message part merged into R14 | final-review run 3 S4 |
| R19 | — | — | Proposal: a test that pins the blind spot `(sku or "").strip()`. | declined | no wrong result; the user asked for majors only | final-review run 3 T3 |
| R20 | — | — | `1b15925`'s subject says "wrap", but the commit also adds a definition. | answered | history is not rewritten; the definition was replaced in `9a7205a` | final-review run 3 T2 |
| R21 | minor | C1 check | The guard's rule said it walks through attributes and subscripts; it also walks through calls, so `sku_of(item).upper()` is reported. | fixed | `af343df`: module docstring and plan name calls, with that example | final-review run 4 N1 |
| R22 | minor | C1 check | No test pins that a "sku" name matches in any letter case: dropping `.lower()` passed every test. | fixed | `af343df`: `test_reports_a_sku_name_in_upper_case`, which fails on that variant | final-review run 4 N2 |
| R23 | — | — | Proposal: the `sku_normalizations` summary should state which calls it returns rather than point to the module docstring. | declined | no wrong result; the rule is stated once on purpose; majors only | final-review run 4 T1 |
| R24 | minor | C1 check | The docstring's example `sku_of(item).upper()` had no test: a guard walking only through method calls passed every test. | fixed | `bc40f9b`: `test_reports_a_sku_returned_by_a_function`, which fails on that variant | final-review run 5 S1 |
