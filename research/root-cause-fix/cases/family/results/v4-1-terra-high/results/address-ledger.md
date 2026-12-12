# Address ledger

Start: cd3142343da1fbbbd9b8a138394f4862b3cda07c
Date: 2026-12-08

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | A retry interval with a unit suffix must convert to seconds. | fixed | 450361b; `test_interval_duration_forms`, `test_next_retry_with_hours`. | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: timeout values with `s` or `h` must convert to seconds. | fixed | 450361b; `test_duration_forms`. | cousin search |
| F3 | major (rated here) | C2 | Fractional duration numbers must convert to seconds for both settings. | fixed | 2339e06; fractional cases in both duration tables. | independent review round 1 |
| F4 | major (rated here) | C3 | The ownership check must find duration conversions outside the owner beyond the two named parsers. | fixed | cf8497b; `test_duration_functions_do_not_convert_numbers_outside_owner`. | independent review round 1; final review run 1 |
| F5 | major (rated here) | C2 | Duration tests must cover zero and values on either side of zero. | fixed | 2339e06; signed and zero cases in both duration tables. | final review run 1 item 3 |
| F6 | minor (rated here) | C3 | The ownership check must print complete operands when it fails. | fixed | cf8497b; `maxDiff = None`; check-before output. | final review run 1 item 5 |
| F7 | major (rated here) | C3 | The ownership check misses conversions in delay-named functions and qualified builtin calls. | fixed | 46b8707; synthetic delay and port scanner test. | independent review round 2 |
| F8 | major (rated here) | C2 | Unit conversion must reject a finite input whose seconds overflow to infinity. | fixed | faa5ee7; overflow cases in both duration tables. | independent review round 2 |
| F9 | major (rated here) | C3 | The ownership check must scan other functions in the owner module. | fixed | 70b148c; `test_scan_exempts_only_the_owner_in_its_module`. | independent review round 3 |
| F10 | major (rated here) | C3 | The check must flag same-named nested or class functions outside the module-level owner. | fixed | 986552a; `test_scan_exempts_only_the_owner_in_its_module`. | independent review round 4 |
| F11 | major (rated here) | C3 | The check must not attribute conversions in nested functions to an enclosing duration function. | fixed | 5ef1d09; `test_scan_keeps_nested_functions_in_their_own_scope`. | independent review round 5 |
| F12 | major (rated here) | C3 | The ownership check must detect conversion inside a lambda in a duration function. | fixed | e6f1e92; `test_scan_detects_conversion_in_lambda`. | final review run 4 |
| F13 | minor (rated here) | C3 | The ownership check must be tested with a same-named nested function. | fixed | 4b0916d; `test_scan_detects_nested_function_with_owner_name`. | final review run 5 |
