I fixed the one major review finding, F1, along with every other SKU entry point that had the same cause. Everything is committed on `main` in 9 commits. Nothing was pushed and nothing was posted.

## Your answers

You asked for majors only, with nothing deferred. I could add a check or test, and could go ahead without waiting for approval.

## What was wrong

The review filed F1 (cart, major) and F2 (returns, minor) as separate classes. They have one cause: each entry point put the SKU into canonical form on its own, and they did it differently.
- **Cart:** only upper-cased the SKU, so a scanned `"AB-100\n"` was not found (F1).
- **Returns:** only stripped it, so `"ab-100"` matched no order line (F2).
- **Stock reservation:** only upper-cased it, so a scanned SKU could not be reserved. The review missed this one; I logged it as B1 and rated it major.

Because the class has a major member, F2 is fixed too.

## The fix

- `shop.catalog.canonical_sku(sku)` (`shop/catalog.py`) now owns the canonical form: surrounding whitespace removed, letters upper-cased, inner whitespace kept.
- `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all call it.
- Each entry point has a table test with one subtest per input form: canonical, lower case, mixed case, scanner newline, surrounding spaces, and tab with CRLF.
- Boundary tests cover a bare scanner newline and a near-miss SKU (`"ab-1000\n"`) at every entry point, plus inner whitespace kept in `canonical_sku`.

## The check

`tests/test_sku_owner.py` parses `shop/` and fails on any place outside `canonical_sku` that strips a SKU or changes its case. It runs as part of the normal test command.

- **On the unfixed code** it reports all four places: `cart.py:14`, `returns.py:9`, `search.py:6`, and `stock.py:14`. `search.py:6` was already right, but it decided the form itself rather than through the owner.
- **On the fixed code** it passes.

It cannot see a SKU copied into a variable whose name lacks "sku", nor normalization done with `replace`, `split`, `join`, or a regex. Its docstring says so. The per-entry-point tests cover those cases.

## Commits

`4956a2b` is the fix. The other eight refine the check or add tests:

- `fa5230b`
- `110f058`
- `d1f2298`
- `62d8e5d`
- `9929037`
- `df4669c`
- `abf9d48`
- `cf92adf`

## Tests

`python3 -m unittest discover -s tests -t .`:
- **At the start (`review-head`):** 12 tests, all passing.
- **At `cf92adf`:** 24 tests, all passing.

I also ran the new and changed tests against `review-head`: 10 subtest failures and 1 error.
- The failures are cart, returns, and stock on the forms each one mishandled, plus the check.
- The error is that `test_catalog` cannot import `canonical_sku`, which does not exist there.

## Ledger

| Rows | Status |
| --- | --- |
| F1, F2, B1 | fixed |
| F3 (`Cart.add` accepts quantity 0, contrary to its docstring) | excluded: minor, outside your limit. The false docstring sentence stays. |
| R1–R4, R7–R17, FR1–FR10 | fixed: findings from this run's reviews, all in the check or tests this run wrote |
| R5 | answered: the check's known blind spots, now stated in its docstring |
| R6 (share one `SKU_FORMS` table instead of four copies) | declined: a proposal, outside your limit |

Nothing is deferred, so there's nothing to file. Every source could be read.

## Independent review

It took 5 rounds, the most the skill allows.

- **Round 1:** no defect in the fix. It found ways around the check.
- **Rounds 2–5:** each found a gap or a false positive that the previous round's tightening of the check had introduced.

Round 5's fix (`9929037`) got no sixth round. The final review covered it instead.

## Final review

It ran 4 times.

- **Run 1:** six substantive findings: an ambiguous `canonical_sku` summary, an incomplete stated reach for the check, an unpinned form, snippet cases named by line number, no empty-SKU case, and no near-miss controls.
- **Run 2:** five: the stated reach was still incomplete, a docstring didn't match a branch, the empty case was missing for returns, stock, and lookup, two branches were untested, and FR4's evidence overclaimed.
- **Run 3:** two: a docstring sentence that defined "SKU" by the check's scope, and a missing control.
- **Run 4:** no substantive findings.

All substantive findings were fixed. The remaining taste items were left as they are: assertion messages, line wrapping, and the duplicated `SKU_FORMS` table.

## Files in `results/`

- `fix.diff`
- `plan.md`
- `address-ledger.md`
- `check-before.txt`
- `check-after.txt`
- `tests-before.txt`
- `tests-after.txt`
- `independent-review.md`
- `final-review.md`
- `hand-back.md`
