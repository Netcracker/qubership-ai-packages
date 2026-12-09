# Independent review

Reviewer: a fresh general-purpose subagent per round (the `cross-review` skill is not installed). Each round got the
diff against `review-base`, the task statement with the ledger, and read access to the checkout. Five rounds.

## Round 1 (head c0249a3)

1. **minor**, `shop/cart.py:14`: the docstring says "Returns False, and adds nothing, for … a quantity below 1". The
   code never checks quantity, so `cart.add("AB-100", 0)` returns True and records a line of 0, and `add("AB-100", -3)`
   lowers the count. Same defect as excluded row F3, so not counted as new; the docstring is still wrong meanwhile.
2. **nit**, `tests/test_cart.py:15`, `tests/test_returns.py:10`, `tests/test_search.py:11-15`, `tests/test_stock.py:12`:
   the per-module case and whitespace tests are fully covered by the entry-point test; keeping them leaves two places to
   update when the SKU form rules change.
3. **nit**, `tests/test_sku_owner.py:53`: the `find_sku_normalizations` docstring says "a chain counted once", but a
   nested function with its own `sku` parameter is reported twice: `def a(sku): g = lambda sku: sku.upper()` gives
   `['x.py:2 a', 'x.py:2 <lambda>']`.
4. **nit**, `tests/test_sku_owner.py:30-34`: `_receiver` stops at a subscript, so `sku[:6].strip()` is not reported. The
   module docstring only promises direct calls and chains, so this is a gap rather than a wrong statement.

Ledger verdicts: F1, F2, B1 fixed at the cause; F3 excluded as expected.

## Round 2 (head 61be24a)

1. **major**, `tests/test_sku_owner.py:44-51` with `:79-81`: the nested-function fix makes the guard miss closures.
   `def outer(sku):\n    def inner():\n        return sku.upper()` returns `[]` (at c0249a3 it returned
   `['s.py:3 outer']`); `def outer(sku):\n    g = lambda: sku.strip()` returns `[]`;
   `def outer(sku):\n    def inner(x=sku.upper()): ...` returns `[]`.
2. **minor**, `tests/test_sku_owner.py:3-6`: the module docstring overstates what the guard sees; it does not mention a
   closure over the parameter, which finding 1 shows is now missed.
3. **minor**, `tests/test_sku_owner.py:118-123`: the new test has no case of a nested function without its own SKU
   parameter, which is the case finding 1 breaks.
4. **nit**: for `def outer(sku):\n    def inner(sku=sku.upper()): ...` the guard reports `s.py:2 inner`; the `sku` in the
   default is `outer`'s parameter.

Ledger verdicts: F1, F2, B1 resolve the cause. R1.3 fixed only where reported and causes a regression (finding 1); the
cause is attributing a call to the right scope.

## Round 3 (head 5594e5c)

1. **minor**, `tests/test_sku_owner.py:51-55` with `:86-91`: `def a(sku): return str.upper(sku.strip())` returns
   `['scan.py:2 a', 'scan.py:2 a']`; the chain step follows only `call.func.value`, not `args[0]` of `str.upper(...)`.
2. **minor**, `tests/test_sku_owner.py:124-133`: the R2.4 test cannot fail if defaults and decorators are visited in the
   nested scope, since `defaulted` has no SKU parameter; `def defaulted(sku=sku.lower())` would pin it. No test covers
   decorators.
3. **nit**, `tests/test_sku_owner.py:65`: the early `return` exempts every function nested in `canonical_sku`
   (`def h(sku): return sku.upper()` inside it gives `[]` in `catalog.py`); not documented or tested.
4. **nit**, `tests/test_sku_owner.py:70-71`: only parameters shadow an outer `sku`; a local assignment or a
   comprehension target is reported against `outer`. Annotations are not visited (`def c(x: sku.upper())` is missed).

Ledger verdicts: F1, F2, B1, R1.3, R2.1, R2.2, R2.3 resolve the cause; R2.4's code resolves it but its test does not pin it.

## Round 4 (head 22726aa)

1. **minor**, `tests/test_sku_owner.py:3-7, 47`: the guard misses a SKU read through an attribute:
   `def a(line): return line.sku.upper()` returns `[]`. No code in `shop/` does this. Either flag such an attribute or
   name attributes in the out-of-reach sentence.
2. **nit**, `tests/test_sku_owner.py:5-6` against `48-51`: the docstring says the body of `canonical_sku` is exempt; the
   code exempts its whole definition (defaults, annotations, decorators).
3. **nit**, `tests/test_sku_owner.py:70-75`: no negative case for a name that contains "sku" without matching
   (`skus.strip()`, `sku_list.strip()`); the mutation `"sku" in name` passes every test.

Ledger verdicts: all `fixed` rows resolve the cause; R3.3 partly: no test pins that a function nested in the top-level
`canonical_sku` is exempt.

## Round 5 (head a672141)

1. **nit**, `tests/test_sku_owner.py` lines 6 and 117-126: no test pins "whole definition" over "body"; narrowing the
   exemption to `node.body` passes all tests. The owner's direct `sku.strip().upper()` became `trim(sku).upper()`, which
   the guard can never report, so no direct exempted normalization is left in the test.

Ledger verdicts: every `fixed` row resolves the cause. The disputed rows' evidence holds.
