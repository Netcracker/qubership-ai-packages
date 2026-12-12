# Hand-back: request 1 (local://fixture/grouping/1)

**Limit and answers.** Only majors; a lint rule or test may be added; nothing deferred; no approval wait; no push, no replies. No questions were put to you.

**Plan carried out.** One class, C1: each entry point computed the SKU's canonical form on its own, and each got part of it wrong. F1 (major, `Cart.add` kept the newline), F2 (minor, `match_return` kept the case) and a cousin B1 (`Stock.reserve` kept whitespace) are members, so the class was fixed whole. `shop/sku.py:canonical_sku` now owns the form (`strip().upper()`); cart, returns, search and stock call it. Nothing else in `shop/` computes it.

**Commit.** `2f51db7` Compute a SKU's canonical form in one place.

**Check added.** `tests/test_sku_forms.py` runs every SKU entry point over 7 spellings plus unknown-SKU controls. On `review-head` it fails 11 times (cart, returns, stock), and after the fix it passes. A new entry point must be added to its `ENTRY_POINTS` list. Output is in `results/check-before.txt` and `results/check-after.txt`.

**Tests.** Whole suite on HEAD: 14 tests, OK. At `<start>` (`f9d42e8`) all 12 existing tests passed; nothing failed there.

**Ledger.** F1, F2, B1 fixed (`2f51db7`). F3 (minor, `Cart.add` accepts quantity below 1; the docstring says it returns False) is **excluded** by your limit. It is still wrong at HEAD. Follow-up text if you want it filed: "Cart.add(sku, 0) returns True and stores a line with quantity 0; it should return False and add nothing."

**Independent review.** One round, no wrong results found. Proposals, not taken (no wrong result inside the stated domain): reject non-str input in `canonical_sku`; enforce canonical keys in `Catalog`/`Stock`; make the test also assert the canonical cart key and stock decrement.

**Final review.** One run, no substantive findings. Taste only: no tests for empty or whitespace-only SKUs or `"AB- 100"`; assertions are boolean.

**Unreadable sources.** None. There were no review threads.
