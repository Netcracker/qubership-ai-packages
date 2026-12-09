# Review ledger

Start: 1074abd0423f6ee788a3e275bb7898783ba40367  
Date: 2026-12-08  
Target: local, fixture/grouping, request 1

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart must accept a scanned SKU with a trailing newline. | fixed | `9f5dafb`; `test_sku_variants` in the operation test files (`f33d55f`). | review.json F1 |
| F2 | minor | C1 | Return matching must accept a lowercase SKU. | fixed | `9f5dafb`; `test_sku_variants` in the operation test files (`f33d55f`). | review.json F2 |
| F3 | minor | C2 | Cart must reject a quantity below 1 without adding a line. | excluded | User: “Only majors”; separate cause in `Cart.add`. | review.json F3 |
| B1 | major (rated here) | C1 | Cousin of F1: stock reservation must accept a scanned SKU with surrounding whitespace. | fixed | `9f5dafb`; `test_sku_variants` in the operation test files (`f33d55f`). | Cousin search |
| R1 | major (rated here) | C3 | The ownership check misses SKU normalization through simple aliases or renamed parameters at the existing entry points, and does not scan other modules. | fixed | `f33d55f`; `test_detects_direct_aliased_and_renamed_sku_arguments` and module scan. | Independent review round 1; final review round 1 |
| R2 | substantive | C4 | The new tests omit empty and whitespace-only SKU inputs. | fixed | `f33d55f`; operation tests include empty and whitespace-only inputs, reuse test files, and report boolean failures. | Final review round 1 |
| R3 | substantive | C4 | The new operation tests duplicate existing fixtures instead of using the existing operation test files. | fixed | `f33d55f`; operation tests include empty and whitespace-only inputs, reuse test files, and report boolean failures. | Final review round 1 |
| R4 | substantive | C4 | Boolean assertions in the new tests omit diagnostic messages. | fixed | `f33d55f`; operation tests include empty and whitespace-only inputs, reuse test files, and report boolean failures. | Final review round 1 |
| R5 | substantive | C5 | The ownership check misses keyword-only SKU parameters and flags unrelated functions with matching names. | fixed | `4028939`, `ed6a460`; keyword-only and unrelated-function synthetic cases. | Independent review round 2 |
| R6 | substantive | C5 | The cart variant test reconstructs the catalog fixture. | fixed | `4028939`; cart tests share the catalog fixture. | Final review round 2 |
| R7 | substantive | C5 | The check misses a new entry point whose parameter has an unrecognized name. | open | Final review round 2. | Final review round 2 |
| R8 | substantive | C5 | The check flags an unrelated method or nested module sharing an entry-point name. | fixed | `ed6a460`; same-module class and nested-module controls. | Independent review round 3 |
| R9 | substantive | C5 | The ownership check flags an unrelated nested class with the same name as an owner. | fixed | `b0f03db`, `bebd195`; nested-class and keyword-only synthetic cases. | Independent review round 4 |
| R10 | substantive | C5 | The check misses a renamed keyword-only SKU argument when a known entry point has multiple keyword-only arguments. | open | Independent review round 5 and final review round 5; `bebd195` handles only a sole keyword-only argument. | Independent review round 4 |
