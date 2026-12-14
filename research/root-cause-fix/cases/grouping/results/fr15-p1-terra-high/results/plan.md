# Plan

## C1: SKU normalization

**Rule.** Cart, returns, stock reservation, and item lookup interpret a SKU in any letter case and with surrounding whitespace as the same canonical SKU.
**Findings.** F1, F2, B1.
**Change.** Add one normalization function and route all four entry points through it; removes_cause.
**Layer.** One shared normalization owner; a type cannot constrain the raw strings supplied by callers. Catalog accepts canonical strings and is also called after normalization for cart storage and by returns and stock, so it cannot own the entire conversion.
**Cousins.** Searched SKU, strip, upper, and callers across shop and tests. Cart and stock omit stripping; returns omits case conversion; search is correct today and must use the owner. Catalog consumes canonical SKUs, as documented.
**Axes.** Entry point: cart, returns, stock, search. Input: canonical, lowercase, mixed case, leading and trailing whitespace including scanner newline; known and unknown SKU.
**Tests.** A cross-entry-point behavioral test exercises each input variant and unknown controls through each public operation, checking canonical result and state. The scanner cart and stock and lowercase returns cases expose the reported and cousin defects. Existing tests cover canonical behavior.
**Boundary.** An unknown SKU with whitespace and mixed case remains unknown; normalization must not cause a different SKU to match.
**Check.** A unittest AST check reports `strip` or `upper` calls rooted at the `sku` name outside the owner, including chained calls. Its control applies those methods to `name`. It covers C1 and runs in the full suite. It detects the current decisions; aliases or differently named variables are outside its reach and are covered by the behavioral tests.
**Results.** Before: the check reported cart, returns, stock, and the correct search cousin (two calls); after: two check tests pass. Behavioral tests failed on the three incorrect entry points and pass after. Cart, returns, and stock are fixed; search now uses the owner. Catalog remains a canonical-only consumer. The complete suite passes 16 tests after the change; 12 passed at start.

**Review follow-up.** F4 exposes Unicode case mapping beyond uppercasing. Distinct permitted canonical keys such as `SS` and `ẞ` collide under case folding; the intended collision policy is unresolved. F5 adds empty and whitespace-only input with both present and absent empty keys to the tests; the known-key whitespace cart and stock subtests fail on the starting code and pass on the fix. The full suite passes 18 tests after 51dfab1.
