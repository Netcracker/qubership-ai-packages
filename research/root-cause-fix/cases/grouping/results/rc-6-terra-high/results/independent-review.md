# Independent review: round 1

No wrong results found in the SKU normalization class. Cart, returns, stock reservation, and lookup all call the shared normalization function; no other normalization decisions remain in the current code. Catalog keys, stock keys, and order lines are documented as canonical inputs.

- **F1:** The rule holds for cart. The named behavior test fails on `AB-100\n` at the starting revision and passes with the fix.
- **F2:** The rule holds for returns. The named behavior test fails on `ab-100` at the starting revision and passes with the fix.
- **B1:** The rule holds for stock reservation. The named behavior test fails on `AB-100\n` at the starting revision and passes with the fix.

All 16 current tests pass. The ownership test also fails against each of the four previous normalization implementations. Its scope is limited to direct `strip` or `upper` calls on a variable named `sku` in top-level `shop` modules, as the plan records; aliases, other methods, and nested modules can evade it.

F3 remains excluded as recorded in the ledger. No further change is proposed.

