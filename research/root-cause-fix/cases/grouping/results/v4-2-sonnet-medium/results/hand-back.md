# Hand-back: request 1, fixture/grouping

**Limit and answers.** Only majors; a lint rule, a test or a change to how tests run was allowed; nothing deferred; no wait for approval; no push, no replies. No review threads (platform `local`), so every source was `review/review.json`, and it was readable.

**Plan carried out.** One class changes behavior, C1: how a SKU is canonicalized. The review's F1 (`Cart.add` keeps the scanner's newline) and F2 (`match_return` keeps lower case) came from one decision made four times, in `cart.py`, `returns.py`, `stock.py` and `search.py`. `catalog.canonical_sku` now owns it (strip, upper case), and all four entry points call it. F2 is minor but in F1's class, so the class was fixed whole. The search for cousins found B1: `Stock.reserve` kept the newline too. It is fixed with the class.

**Commit.** `44a776c` Canonicalize SKUs in one place, `catalog.canonical_sku`.

**Check added.** `tests/test_sku_forms.py`. It runs every entry point against seven SKU forms, plus an unknown SKU that must still be rejected. An AST test fails on any strip or case call on `sku`/`code` outside `catalog.py`, with `name.strip()` as its control. On the unfixed code it fails 16 times: 12 entry point/form cases and 4 modules (`results/check-before.txt`). It passes on the fixed code (`check-after.txt`). It finds the cousin B1. It runs in the usual unittest command.

**Tests.** `python3 -m unittest discover -s tests -t .` passed at `<start>` (12 tests) and passes at HEAD (16 tests). The added test file fails 16 times on `review-head` (`tests-before.txt`).

**Ledger.**
- F1 major, fixed (`44a776c`).
- F2 minor, fixed (`44a776c`, same class as F1).
- B1 major (rated here), fixed (`44a776c`), cousin of F1.
- F3 minor, excluded: `Cart.add(sku, 0)` returns True and stores a zero quantity. It was left out under "only majors". Nothing to file unless you want it: "Reject a quantity below 1 in `Cart.add`."

**Independent review.** One round, no findings. It noted the AST check only sees `sku`/`code` names and would miss `casefold`, `replace` or other variable names; none exist today.

**Final review.** One run, one substantive finding: the `Cart.add` docstring still says a quantity below 1 returns False, which the code does not do. That is F3's contract, so I left the docstring as it is. Fixing F3 would make it true; deleting the sentence would hide the bug. Your call. It also noted that an empty or `None` SKU is untested; the task does not claim it.

Files are in `results/`. The plan and ledger are copied from `.git/address-review/1/`. The `results/` files are not committed.
