# Address review ledger

Start: 724edf37dfd88fddc1c0163b83c96766a01a92e5; date: 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart rejects a scanned SKU with a trailing newline. | fixed | `2ccb6df`; `tests.test_sku_inputs`, red before and green after. | review.json F1 |
| F2 | minor | C1 | A lower-case return SKU does not match its canonical order line. | fixed | `2ccb6df`; `tests.test_sku_inputs`, red before and green after. | review.json F2 |
| F3 | minor | C2 | Cart accepts a quantity below 1 despite its contract. | excluded | User: "Only majors"; `Cart.add` has no quantity check. | review.json F3 |
| B1 | major (rated here) | C1 | Cousin of F1: stock reservation fails for a scanned SKU with trailing whitespace. | fixed | `2ccb6df`; `tests.test_sku_inputs`, red before and green after. | cousin search |
| F4 | major (rated here) | C3 | The new SKU input test omits the empty string boundary. | fixed | `a271496`; empty and whitespace-only inputs pass as unknown on both revisions. | final-review round 1 item 3 |
| F5 | major (rated here) | C4 | The ownership check can silently omit Python files. | fixed | `a271496`; recursive selection is compared with `os.walk` and required to be nonempty; check is red before and green after. | final-review round 1 item 3 |
| F6 | major (rated here) | C5 | Boolean failures do not name their operations. | fixed | `a271496`, `006e8b3`; equality assertions show operands and name operations. | final-review round 1 item 5 |
