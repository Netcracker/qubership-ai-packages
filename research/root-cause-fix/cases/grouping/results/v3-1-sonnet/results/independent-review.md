# Independent review

Reviewer: fresh subagent, given the diff, the task file and the ledger, and not the plan. One round. The round's only fix changed a test, so no second round.

## Round 1

1. `shop/cart.py:13-16`: the `Cart.add` docstring says "Returns False, and adds nothing, for an unknown SKU or a quantity below 1". The code does not check the quantity (lines 17-20), so `add("AB-100", 0)` or `add("AB-100", -1)` returns True and changes the line. This is a false statement in the contract, not the F3 behaviour. Either drop the "or a quantity below 1" clause or make the code match it. The user's limit leaves F3's behaviour unchanged, so dropping the clause is the choice that fits.
2. `tests/test_sku_forms.py:67-70`: the AST guard only flags `.upper()` and `.strip()`. A later private normalization with `.lower()`, `.casefold()`, `.lstrip()`, `.rstrip()` or `.replace()` would pass it. That is the same class of cause the guard is meant to catch. Widen the attribute list, or flag any string-method call on a value named `sku`.

Ledger rows marked `fixed`: F1, F2 and B1 each resolve the cause: all four entry points call `canonical_sku`, and no leftover private `strip` or `upper` call remains in `shop/`. The suite passed (15 tests).

Disposition: finding 1 is F3's defect (class C3, excluded by "only majors"), ledger row R1. Finding 2 was fixed (R2): the guard now lists upper, lower, casefold, strip, lstrip and rstrip. `.replace()` was not added.
