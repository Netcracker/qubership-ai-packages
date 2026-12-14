I fixed the one major finding (F1). F2 shares its cause, so I fixed it in the same change, along with a cousin bug nobody had reported. F3 is left as it was. Everything is in one local commit, `a06bf76`. Nothing was pushed and no one was replied to. All 27 tests pass.

**Your limit and answers:** "Only majors." Nothing deferred, no wait for approval, no push, no replies. There were no open questions about intent.

**What was wrong.** The review's C1 (F1, cart) and C2 (F2, returns) had the same cause. Each entry point turned a typed or scanned SKU into the catalog form on its own, and each did only half of it:
- the cart and stock upper-cased the SKU but kept the newline the scanner adds;
- returns stripped whitespace but kept the letter case.

**The fix.** I added one function, `shop.catalog.canonical_sku` (strip, then upper-case), and made it the only place that decides the form. `Cart.add`, `match_return`, `Stock.reserve` and `lookup` all call it now.

**The unreported bug.** `Stock.reserve` had the same newline problem: a scanned SKU reserved nothing. Nobody reported it; it is ledger row B1 and is fixed with the others. `lookup` was already correct and now goes through the same function.

**Tests and the new check:**
- `tests/test_sku_entry_points.py` runs all 4 entry points against 5 accepted forms (canonical, lower case, trailing newline, surrounding spaces, mixed case with CRLF). It also runs 5 inputs that must still match nothing: `AB100`, `AB -100`, another SKU, an empty SKU and a blank one.
- `tests/test_sku_owner.py` is a check that parses `shop/` and its subpackages. It fails when anything other than `canonical_sku` upper-cases, lower-cases or strips a parameter named `sku` or `*_sku`. Its docstring lists the forms it cannot see. It runs with the normal unittest command.
- On the code as reviewed (`review-head`), the check flags all four entry points: cart, returns, stock (B1), and lookup twice. Against `review-head`, 10 of the 15 new tests fail.

**Excluded by your limit:**
- F3: `Cart.add` accepts a quantity below 1.
- Two later reports of the same quantity problem, both already present at `review-head`:
  - R2.1: the `Cart.add` docstring promises `False` for a quantity below 1, which the code does not do.
  - R5.2: `Stock({}).reserve("ZZ-1", 0)` returns `True`.

Run again without the limit if you want these fixed.

**Independent review.** It ran 5 rounds, each in a fresh subagent; `cross-review` is not installed. No round found a defect in the shop code. Every round found minor gaps in the check's reach or in how its docstring described it:
- fixed: `str.upper(sku)`, positional-only parameters, lambdas, subpackages, and pinning the exempt function to the top-level one in `shop/catalog.py`;
- disputed with evidence:
  - the list of entry points in the test is kept by hand, but it names all four that exist;
  - the older per-site tests now repeat cases of the new table, but they still give the same results, so they stay;
  - a call inside a nested function is reported twice, but only the message repeats.

**Final review.** The first run had 4 substantive requests, all fixed:
- a misleading first sentence in the `canonical_sku` docstring;
- three parts of the check's stated reach that no test covered;
- a commit message that claimed more for the check than it does (I squashed my local commits into one with an accurate message);
- no empty or blank SKU among the inputs that must match nothing.

The second run: no substantive findings, one taste note on the wording of `shop/search.py:1`.

The plan and ledger are in `~/.cache/address-review/local-fixture-grouping-1/` and copied to `results/`. No parallel workers were used.
