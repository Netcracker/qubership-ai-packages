# Independent review

Reviewer: a fresh general-purpose subagent (cross-review is not installed), given the diff against `review-base`, the
task statement, and the ledger. One round: its findings brought no fix, so no later round ran.

## Round 1, as the reviewer gave it

**1. Findings**

- **nit — ownership guard is easy to bypass.** `tests/test_sku_canonical_owner.py:37` only flags a method call whose root name is exactly `sku` (`sku.strip()`, `self.sku.upper()`). It would not flag `code = sku; code.upper()`, `str.upper(sku)`, or a parameter named `item_sku`/`code` that gets `.strip().upper()`. Not a wrong result today (grep over `shop/` finds no normalization outside `canonical_sku`); `review-head` has no guard at all.
- **minor (already excluded as F3) — docstring the code doesn't match.** `shop/cart.py:14`: `add` says it returns False "for a quantity below 1", but nothing checks it; `cart.add("AB-100", 0)` returns True and records `{"AB-100": 0}`, and a negative quantity decrements. `review-head` behaves the same. Noted only because the docstring sits beside changed code; not a new finding.

Otherwise none. Every entry point (`cart.py:16`, `returns.py:11`, `stock.py:16`, `search.py:8`) goes through `canonical_sku`, which is `strip().upper()` — matching the task's "any letter case, surrounding whitespace" while keeping inner characters (verified by `test_inner_whitespace_is_another_sku`). The full suite passes (22 tests).

**2. Ledger rows marked `fixed`**

- **F1 (cart), F2 (returns), B1 (stock): resolved at the cause, not just the reported site.**
  - One owner: `shop/catalog.py:4` adds `canonical_sku`, and all four entry points now call it — including search, which was already right at `review-head` and is now routed through the owner. Previously each file had its own partial normalization (`upper()` only in cart/stock, `strip()` only in returns).
  - Behavior test across every entry point: `tests/test_sku_entry_points.py` runs the full product of 4 entry points × 3 letter cases × 4 whitespace forms against the canonical result. Taking either `strip()` or `upper()` out of `canonical_sku` fails cases in all four entry points.
  - Structural guard: `tests/test_sku_canonical_owner.py` fails if a SKU is normalized outside the owner, within the limit in the nit above.
  - Per-finding tests: `test_add_scanned_sku`, `test_match_lowercase_sku`, `test_reserve_scanned_sku`. The stock test also checks the reservation came off the canonical key (the second `reserve("AB-100", 1)` is False).
  - The cousin was found: B1 (stock) was not in the original findings.
- **F3: excluded, not reviewed as a fix.** Its behavior is unchanged, as noted above.

## Disposition

- Guard nit: not acted on. `root-cause-fix` section 9: a form of the computation that no code within the change's
  reach has is not a member, and the source check is not extended to it. The plan records the forms the guard sees;
  an entry point that skips or renames its way around canonicalization is caught by `tests/test_sku_entry_points.py`.
- F3 note: joins the excluded class C3; the reviewed head already behaves that way. Excluded by "Only majors."
