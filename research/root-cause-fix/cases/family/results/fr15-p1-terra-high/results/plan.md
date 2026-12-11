# Plan

## C1: Duration settings

**Rule.** Both duration settings convert an integer number of seconds, or an integer with `s`, `m`, or `h`, to seconds using factors 1, 1, 60, and 3600 respectively.
**Findings.** F2, B1, B2.
**Change.** Add one shared parser and delegate both setting parsers to it; remove the special minute branch. Shape: `removes_cause`.
**Layer.** One shared parser owns the conversion. A type cannot constrain input strings supplied by settings.
**Cousins.** Searched duration names, conversions and callers across the repository. `parse_timeout` and `parse_interval` are both members; `next_retry` calls the latter. `parse_port` also uses `int` but parses a port, not a duration. No other duration parser found.
**Axes.** Setting: timeout and retry interval, including the scheduler caller. Form: bare seconds and s, m, h suffixes. Values: zero, positive, signed integers, malformed strings. The existing parser uses `int`; its accepted integer forms remain accepted.
**Tests.** Exercise every suffix and bare seconds at both entry points, zero and signed values, invalid input, and the scheduler caller; retain existing tests, including the previous minute regression. The matrix tests are run on the start head and the fix.
**Boundary.** A bare integer remains seconds; `parse_port` remains a plain integer parser. Invalid suffixes still fail.
**Check.** A source architecture test discovers functions named for timeout, interval, or duration in app modules and checks for direct `int` or `endswith` calls outside the shared owner, with `parse_port` as a negative control. It covers C1 and runs under unittest discovery; it matches the patterns present in both members before the fix.
**Replaces.** The `m` branch added by 3a3779f becomes part of the general conversion; its test remains.

**Results.** Before: ownership check reported both parsers; functional tests failed on the missing suffixes. After `ce80477`: ownership check and all 10 tests pass. Both cousins are fixed through the owner. The port control passed before and after. See `results/check-before.txt` and `results/check-after.txt`.

## C2: Preserve numeric intervals

**Rule.** Retry intervals accepted by `int` as non-string values retain their conversion to seconds and remain usable by the scheduler.
**Findings.** F3.
**Change.** Inspect a suffix only for strings, otherwise pass the value to `int`; `removes_cause`.
**Layer.** The shared duration parser owns conversion.
**Cousins.** Searched both duration entry points and `next_retry`; numeric retry intervals worked at start, while timeout rejected non-strings. Both now delegate to the shared owner.
**Axes.** Input type (string or numeric); entry path (interval parser or scheduler); nonzero numeric versus existing string controls.
**Tests.** `test_scheduler_accepts_numeric_interval` checks 30 through both paths; existing tests exercise string forms and invalid strings. Numeric conversion uses `int` directly, preserving its other accepted numeric inputs by construction.
**Boundary.** String `2h` still converts using the suffix; the bare string `30` remains seconds.
**Results.** The numeric test fails on `ce80477` and passes after the correction; see `results/numeric-before.txt` and `results/numeric-after.txt`.

## C3: Discover duration conversion sites

**Rule.** The ownership check detects direct `int` and `endswith` conversion in duration-related functions in app modules outside the shared owner.
**Findings.** F4.
**Change.** Discover functions with timeout, interval, or duration in their names across app Python modules; `removes_cause`.
**Layer.** The existing source check owns the guard; semantic identification of arbitrary future names is not available from this source pattern.
**Cousins.** Searched app functions and duration references; the two original parsers are detected on the start code and the port parser is a control.
**Axes.** Function name, module, direct `int` or `endswith` call, owner versus non-owner, unrelated port conversion.
**Tests.** Run the check against the start and fixed code, and a temporary new `parse_duration_setting` containing `int`; the probe must fail and port control pass.
**Boundary.** `parse_port` uses `int` without being flagged.
**Results.** Start: both existing parsers flagged; fixed: check passes; temporary probe: new site flagged in `results/check-probe.txt`.

**C3 reach correction.** F5: search recursively and exclude only `parse_duration` in its owner module, rather than the whole module. The prior check misses both temporary probes (`results/check-reach-before.txt`); the corrected check flags both (`results/check-reach-after.txt`) and passes on the real tree. The check recognizes duration-related function names and the two conversion patterns, not arbitrary spellings or conversion techniques.

**C3 owner identity correction.** F6: exclude only a top-level `parse_duration` definition in the owner module. A same-named method probe passes the former check and is flagged by the correction; see `results/check-name-before.txt` and `results/check-name-after.txt`.
