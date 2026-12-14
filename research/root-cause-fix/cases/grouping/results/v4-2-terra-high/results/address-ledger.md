# Address ledger

Start: fe4bfda8c564620ae717a4ffc14f25269aff870b  
Date: 2026-12-08  
Request: local fixture/grouping/1

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart input with surrounding whitespace must identify the canonical SKU. | fixed | 3052cf0; SKU input tests and check pass. | review.json F1 |
| F2 | minor | C1 | Return input in any letter case must match a canonical order line. | fixed | 3052cf0; SKU input tests and check pass. | review.json F2 |
| F3 | minor | C2 | A cart quantity below one must add nothing and return False. | excluded | User: "Only majors"; separate quantity-validation cause. | review.json F3 |
| B1 | major (rated here) | C1 | Cousin of F1: stock reservation input with surrounding whitespace must identify the canonical SKU. | fixed | 3052cf0; SKU input tests and check pass. | Cousin search |
| R1 | major (rated here) | C1 | The check enumerates known entry points and misses new SKU-taking functions that normalize locally. | fixed | 3312055; discovery check and control. | Independent review round 1; final review run 1 |
| R2 | major (rated here) | C1 | Empty and whitespace-only input lacks boundary coverage. | fixed | 3312055; input tests cover all four entry points. | Final review run 1 |
| R3 | major (rated here) | C1 | Behavioral tests duplicate fixtures instead of residing with their entry points. | fixed | 3312055; cases are beside each entry point's tests. | Final review run 1 |
| R4 | major (rated here) | C1 | Boolean assertion failures do not identify the call and input. | fixed | 3312055; assertions report calls and inputs. | Final review run 1 |
| R5 | major (rated here) | C1 | The discovery check misses positional-only and keyword-only SKU parameters. | fixed | ac9d06a; positive tests cover both parameter kinds. | Final review run 2 |
