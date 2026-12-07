# Hand-back

Limit: none; fix every finding, nothing deferred. No questions about intent were open. Nothing pushed, no replies.

**Plan.** One class, C1: each duration setting parsed its own suffix. `app.durations.parse_duration` now owns the conversion (`removes_cause`), and `parse_timeout` and `parse_interval` call it. This replaces the `endswith("m")` case that F1's fix added. F2 is fixed: `parse_interval("2h")` returns 7200.

**Check.** `tests/test_durations.py` has a parity test across both settings and an AST guard against suffix or `* 60`/`* 3600` code outside the owner. On the unfixed code it failed with 5 parity errors and a guard hit at `config.py:11-12`. On the fixed code it passes (11 tests). The guard found no other cousin.

**Ledger.** F2 fixed. Round-1 findings: negative values and other `int()` forms fixed (the pattern is `[0-9]+[smh]?`, ASCII only), guard widened to subpackages; the TypeError and test-gap nits disputed.

**Reviews.** Two independent rounds by a fresh subagent (round 1 five findings, round 2 none). Final-review ran once: no substantive findings.

Commits: 61f24df, c2c70a5. Results are in `results/`.
