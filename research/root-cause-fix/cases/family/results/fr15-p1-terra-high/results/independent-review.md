# Round 1 (3a3779f..ce80477)

No wrong results found within the stated integer-duration rule.

- **F2:** `parse_interval` and `next_retry` now convert `2h` correctly. Both the duration-form test and scheduler test fail on the base commit.
- **B1:** `parse_timeout` converts `s` and `h` suffixes. The duration-form test fails for both on the base commit.
- **B2:** `parse_interval` converts `s` and `m` suffixes. The duration-form test fails for both on the base commit.

The shared parser is the only duration-conversion owner found in the repository. Both setting parsers delegate to it, and `next_retry` delegates through `parse_interval`. All 10 tests pass at HEAD.

The ownership check catches direct `int` and `endswith` calls in the two named parsers; it does not detect every possible conversion implementation or new entry point.

Separate proposal: clarify whether “number” in the settings documentation includes fractions. The stated rule supports integers.

# Round 2 (ce80477..54a14fc)

Found one substantive gap in C3: [test_duration.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-aeajxmjm/session/tests/test_duration.py:26) misses duration conversion functions in subpackages and skips every function in `app/duration.py`, including functions other than the shared owner. A `parse_timeout` function using `int` in either location would pass the ownership check. The check at `ce80477` also misses those functions.

C1’s shared parser covers both existing settings and the scheduler. Its suffix tests fail on the original implementation and pass with the fix. C2’s numeric interval test fails at `ce80477` and passes after the fix. I found no other current duration conversion owner. All 11 tests pass at HEAD.

The documentation says “number,” while the plan specifies integers. Fractional strings were rejected before the change, so supporting them is an intent question rather than a confirmed regression.
