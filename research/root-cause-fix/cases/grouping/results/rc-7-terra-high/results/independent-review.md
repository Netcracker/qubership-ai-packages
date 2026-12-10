# Round 1

No incorrect results found in the fixed SKU normalization class.

- **F1, cart:** The rule holds across the cart path. The named test failed before the fix for a trailing newline and passes now.
- **F2, returns:** The rule holds across the returns path. The named test failed before the fix for lowercase input and passes now.
- **B1, stock:** The rule holds across the reservation path. The named test failed before the fix for a trailing newline and passes now.

Item lookup also uses the shared normalization function. No other normalization decision was found in the paths in reach; `Catalog.get` accepts canonical keys by contract. The ownership check covers a limited AST pattern, as the plan states.

All 15 tests pass. No proposals.
