# Plan

## C1: duration conversion

**Rule.** Each duration setting converts a number of seconds or a number suffixed with `s`, `m`, or `h` to seconds.
**Findings.** F2, B1.
**Change.** Make both parsers delegate to one duration parser, which converts the suffix through a unit table; `removes_cause`.
**Layer.** One shared owner: a type cannot constrain the existing string input contract.
**Cousins.** Searched `timeout`, `retry_interval`, `parse_timeout`, and `parse_interval` in app, tests, and docs. Both parsers are in reach; `next_retry` calls `parse_interval` and is in reach. No other duration setting found.
**Axes.** Setting: timeout, retry interval; form: bare, seconds, minutes, hours; invalid: empty, unknown suffix, missing number.
**Tests.** Exercise both parsers across forms and invalid inputs, and `next_retry` with a suffix. Preserve the existing minutes regression.
**Boundary.** Bare numbers and ports still parse as before; malformed and unknown suffixes remain invalid.
**Check.** An architecture test checks that both public duration parsers delegate directly to the shared parser, with port parsing as a control. It runs through unittest discovery and covers C1.
**Replaces.** The `m` branch added by cd31423 becomes part of the shared unit conversion; its test stays.

**Results.** The check before the fix reports both parsers; after the fix both delegate and the check passes. Both cousins are fixed; `next_retry` is covered by `test_next_retry_with_hours`. The full suite passes (12 tests); it passed 5 tests at the start.

## C2: fractional duration numbers

**Rule.** A duration number may have a fractional part, with or without a documented unit.
**Findings.** F3, F5.
**Change.** Parse fractional numeric values in the shared converter while preserving integer results and rejecting non-finite values; `removes_cause`.
**Layer.** The shared converter is the sole owner of the numeric conversion.
**Cousins.** Both settings and `next_retry` delegate to this owner; no other duration converter found in the C1 search.
**Axes.** Both settings by bare, seconds, minutes, and hours; fractional and integer values; invalid and non-finite values.
**Tests.** Extend both parser tables with fractional values for each form and invalid cases; exercise a fractional interval through `next_retry`.
**Boundary.** Integer values retain their existing results; malformed and non-finite values remain invalid.
**Check.** One faulty decision at the owner; no class check is required.

## C3: duration ownership check

**Rule.** Duration parsing functions in application modules leave numeric conversion to the shared owner.
**Findings.** F4, F6.
**Change.** Scan duration-related functions throughout app for numeric conversion outside the shared owner, retaining direct-delegation checks; `removes_cause`.
**Layer.** The unittest ownership check owns the guard.
**Cousins.** Searched all app modules and duration-related names; the two parsers are the only existing violations.
**Axes.** App module and duration-related function, numeric conversion call; port conversion is the control.
**Tests.** Run the check on review-head and the fixed code.
**Boundary.** The integer conversion in `parse_port` is not a duration conversion and remains allowed.
**Check.** The revised check is itself the class check; it runs through unittest discovery.

C2 boundary tests include negative, zero, and positive values; integer parsing already accepts signed values. C3 prints complete AST differences.

**C2 results.** Fractional cases fail on review-head and pass in 2339e06; both wrappers and `next_retry` use the repaired owner.

**C3 results.** The revised check flags both duration parsers on review-head and passes after the fix; port conversion remains allowed.

C3 follow-up: include delay-named functions and qualified builtin conversions, and test the scanner against synthetic duration and port functions. Static name matching cannot infer every semantic alias; the check guards duration-related names and ordinary builtin calls.

C2 follow-up: check that the converted seconds are finite and test overflow through both settings.

C2 overflow is rejected in faa5ee7; both parser tables exercise it. C3 scanner detects the reported delay and qualified builtin example in 46b8707, and its synthetic port control is unflagged.

C3 follow-up: exempt only `parse_duration` in its module, and exercise a second duration function in that module with a synthetic scanner test.

C3 same-module scanner test passes after restricting the exemption to the owner; the port control still passes.

C3 follow-up: identify the module-level owner node and test a same-named class method as a violation.

C3 same-named method control is detected while the module-level owner remains exempt.

C3 follow-up: scan each function without descending into nested scopes; test a nested port control and a nested duration violation.

C3 nested-scope test detects the inner duration conversion once and excludes the inner port conversion.

C3 follow-up: inspect lambda bodies as part of their enclosing named function and cover a lambda conversion.

C3 lambda test finds the conversion in its enclosing duration function.

C3 follow-up: add the same-named nested function partition to the owner exemption test.

C3 nested same-name test passes and confirms that only the top-level owner is exempt.
