I fixed the review's major finding (F1) at its root cause, and that fix also covers the minor F2 and an unreported stock bug. F3 is left as it was, because you asked for majors only. The work is committed as `63847e7`, and nothing was pushed or replied to.

You answered: majors only, I could add a lint rule or a test, nothing deferred, go ahead without approval, no push or replies. The review had no open questions about intent.

## What changed

The review's C1 (F1, cart) and C2 (F2, returns) turned out to be one defect: each SKU entry point cleaned the SKU up on its own, each in a different way.

| Entry point | At `review-head` | Result |
| --- | --- | --- |
| `Cart.add` | upper-cased only | a scanned SKU fails because of its newline (F1) |
| `match_return` | stripped only | a lowercase SKU fails (F2) |
| `Stock.reserve` | upper-cased only | a scanned SKU reserves nothing (new finding B1) |
| `lookup` | stripped and upper-cased | correct |

I merged C1 and C2 into one class, K1. Because K1 has a major member, the whole class was fixed, F2 and B1 included:

- **One owner:** `shop.catalog.canonical_sku` strips surrounding whitespace and upper-cases the rest. All four entry points now call it, and none cleans the SKU itself.
- **Boundary:** whitespace inside the SKU is kept, so `"AB 100"` stays a different SKU from `"AB-100"`.

## Check and tests

- **Guard:** `tests/test_sku_canonical_owner.py` fails when a SKU is cleaned up anywhere in `shop/` outside `canonical_sku`. It runs with the normal test command.
  - On the unfixed code it flagged all four entry points (`results/check-before.txt`).
  - On the fixed code it passes (`results/check-after.txt`).
  - It only catches calls on a value named `sku`.
- **Every combination:** `tests/test_sku_entry_points.py` tries each entry point with each letter case and each kind of surrounding whitespace, plus the inner-whitespace control.
- **The reported inputs:** each module's test file has a named test for its own case: cart scanned, returns lowercase, stock scanned.
- **`canonical_sku` itself** has cases in `tests/test_catalog.py`.

The new and changed tests fail on `review-head` as expected (`results/tests-before.txt`). All 22 tests pass on HEAD.

No parallel workers were started, because only one class changed behavior.

## Ledger

| Id | Severity | Class | Status | Evidence |
| --- | --- | --- | --- | --- |
| F1 | major | K1 | fixed | `shop/cart.py` uses `canonical_sku`; `test_add_scanned_sku` and the matrix test |
| F2 | minor | K1 | fixed | `shop/returns.py`; `test_match_lowercase_sku` and the matrix test |
| B1 | minor | K1 | fixed | `shop/stock.py`; `test_reserve_scanned_sku` and the matrix test (found while fixing F1; not in the review) |
| F3 | minor | C3 | excluded | "Only majors." |

**F3 is still open:** `Cart.add("AB-100", 0)` returns True, even though its docstring says a quantity below 1 is rejected. Both reviewers below raised this docstring again. It belongs to F3, so I left it alone. Run this again without the majors-only limit to fix it.

## Reviews

- **Independent review:** one round, by a fresh subagent (cross-review isn't installed). It found nothing to fix:
  - It said the guard only catches calls on a value named `sku`. No code in `shop/` uses any other form, so I didn't widen the check.
  - It raised F3 again.
- **Final review:** one run, which reported every ledger row as accounted for. It found that nothing outside `canonical_sku` still cleans up a SKU, and that the tests cover every combination, not just the reported inputs.
  - Its one substantive finding is the F3 docstring, which I left excluded.
  - It made three style suggestions, which I didn't act on.
  - Since nothing changed after it, it didn't need a second run.

## Files in `results/`

- `fix.diff`: the change since `review-head`
- `plan.md` and `address-ledger.md`: the plan and the ledger
- `check-before.txt` and `check-after.txt`: the guard's output before and after the fix
- `tests-before.txt`: the new tests run against `review-head`
- `independent-review.md` and `final-review.md`: what each reviewer said, with what I did about it
- `workers.txt`: `none`
