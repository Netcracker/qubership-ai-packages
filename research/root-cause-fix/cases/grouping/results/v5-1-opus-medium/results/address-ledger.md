# Address ledger: fixture/grouping#1 (local)

Start: `6fa0a82a9f5eff87835e6dbdff234613fc10f522` (`review-head`). Date: 2026-12-08.
Limit given at invocation: only majors. Nothing deferred. No review threads (platform `local`).

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add` with a scanned SKU (`"AB-100\n"`) must find the catalog item and return True; it upper-cases but keeps the newline, so it returns False. | fixed | `dd9c474`; `test_add_scanned_sku_in_lower_case` red at start, green after; check `test_sku_owner` | review.json F1 (class C1) |
| F2 | minor | C1 | `match_return` with a SKU typed in lower case (`"ab-100"`) must find the order line `AB-100`; it strips but keeps the case, so it returns None. | fixed | `dd9c474`; `test_match_scanned_sku_in_lower_case` red at start, green after; check `test_sku_owner` | review.json F2 (class C2) |
| B1 | major (rated here) | C1 | Cousin of F1: `Stock.reserve` with a scanned SKU (`"AB-100\n"`) must reserve from `AB-100`; it upper-cases but keeps the newline, so it finds 0 units and returns False. | fixed | `dd9c474`; `test_reserve_scanned_sku_in_lower_case` red at start, green after; check `test_sku_owner` | found by the cousin search of C1 |
| F3 | minor | C2 | `Cart.add(sku, 0)` must return False and add no line, as its docstring says; it returns True and stores quantity 0. | excluded | Outside the limit "only majors": minor, and its class has no major member. The search for cousins of C2 found B2 (minor), and no major. | review.json F3 (class C3) |
| R1 | — | — | Proposal: extend the check in `tests/test_sku_owner.py` to flag `str.upper(sku)` and calls on a local assigned from a SKU. | declined | No member has these forms (the check's record says it matches calls on a name containing `sku`); outside the limit "only majors". | independent review, round 1 |
| R2 | — | — | Proposal: restrict `canonical_sku` to ASCII whitespace and ASCII upper-casing, or document that it follows Unicode rules. | declined | A proposal outside the limit "only majors". Unicode case mapping follows from "any letter case" (`"ıd-7"` reaches `ID-7`); whether SKUs may be non-ASCII is the project's call. | independent review, round 1 |
| B2 | minor (rated here) | C2 | Cousin of F3: `Stock.reserve(sku, units)` with `units` below 1 must reserve nothing and return False; `reserve("AB-100", -5)` returns True and raises the stock from 1 to 6. Same faulty decision as F3: no entry point checks that a quantity is at least 1. Rated minor like F3, since only a caller passing a non-positive quantity reaches it. | excluded | Outside the limit "only majors". | final review, run 1 (C2 cousin search) |
| R3 | — | C1 | The first sentence of the `canonical_sku` docstring could be read two ways. | fixed | `6967106` | final review, run 1 |
| R4 | — | C1 | The commit message of `dd9c474` claims the check rejects every case or whitespace call on a SKU, but the check missed subpackages and `str.upper(sku)`. | fixed | `6967106`: the check now covers both (`test_a_call_through_str_is_flagged`, `rglob`) and its docstring states what it matches; the message itself is history, which this run does not rewrite | final review, run 1 |
| R5 | — | C1 | No test sends a SKU of whitespace alone. | fixed | `6967106`, `test_add_whitespace_only_sku` | final review, run 1 |
| R6 | — | C1 | The message in `test_reserve_scanned_sku_in_lower_case` refers by position ("above"). | fixed | `6967106`, message names AB-100 | final review, run 1 |
| R7 | — | C2 | The `Cart.add` docstring promises a False for a quantity below 1, which the code does not do. | excluded | This is F3 itself. Making the docstring match the defect would be wrong; it stays with F3. | final review, run 1 |
| R8 | — | — | Taste: `assertTrue` on a method result has no message. | declined | Taste, not a request; the new tests follow their neighbors. | final review, run 1 |
