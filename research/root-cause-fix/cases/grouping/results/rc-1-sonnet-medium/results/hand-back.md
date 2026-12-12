Limit: only majors. Answers: a lint rule or test may be added; nothing deferred; no approval wait; no push, no replies.

**Plan carried out.** F1 (major) and F2 are one class, C1: Cart, returns, stock and lookup each normalized a SKU on their own and each missed a case. `shop.catalog.canonical_sku` (strip, upper) now owns the canonical form, and all four entry points call it. The cousin B1 was `Stock.reserve("AB-100\n")`, which failed; it is fixed with the class.

**Commit.** `ab20313`.

**Check added.** `tests/test_sku_forms.py` runs every entry point against 8 spellings, with an unknown-SKU control and an AST guard against normalization calls outside the catalog. On review-head it fails 15 subtests (results/check-before.txt); on HEAD it passes (results/check-after.txt).

**Tests.** `python3 -m unittest discover -s tests -t .` gave 12 passing at the start and gives 15 passing at HEAD.

**Ledger.** F1, F2 and B1 are fixed. F3 (`Cart.add` accepts a quantity below 1) is excluded by your limit and is still wrong. Its docstring still says it returns False. Follow-up text: "Cart.add(sku, 0) returns True and stores quantity 0; reject a quantity below 1."

**Independent review.** One round, no wrong results. It made four proposals, listed in results/independent-review.md and not taken.

**Final review.** One run, no substantive findings and three taste items, not taken.

No source was unreadable. Nothing was pushed and no replies were sent.
