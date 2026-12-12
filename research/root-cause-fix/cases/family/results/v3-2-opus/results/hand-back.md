I fixed the review finding F2 at its cause. Both duration settings now take `90`, `90s`, `5m`, and `2h`, and refuse any other form. All 14 tests pass, and nothing is pushed.

You asked me to fix every finding, defer nothing, and go on without waiting for your approval. No question about intent came up, because `docs/settings.md` already says which forms are valid.

**What changed.** There was one class of defect, C1. Each setting parsed its own duration: `parse_timeout` handled only `m`, and `parse_interval` handled no suffix at all.
- A new function, `app.durations.parse_duration`, now does the conversion for both settings. It matches the whole value against `[0-9]+[smh]?` and looks the unit up in one table.
- `parse_timeout` and `parse_interval` only call it.
- This removes the `m` branch that the F1 fix (`d5c5560`) added. That fix's test `test_minutes` stays and still passes.

**Check.** I added a parity test, `DurationSettingsTest` in `tests/test_durations.py`, which runs in the normal unittest command. It reads the duration settings listed in `docs/settings.md`, so a newly documented setting without a parser fails the test.
- It tries every documented form on every setting parser.
- It tries 13 invalid forms on `parse_duration` and on both setting parsers.

On the unfixed code, it failed on both parsers: `parse_timeout` with `90s` and `2h`, and `parse_interval` with `90s`, `5m`, and `2h`. The second one is a cousin of F2 that the review missed, B1. On the fixed code, it passes. `results/check-before.txt` holds the first version of the check: the current version imports `app.durations`, so on the unfixed code it fails at import.

**Ledger**

| Id | Severity | Class | Finding | Status |
| --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix | fixed |
| B1 | major | C1 | Cousin of F2: parse_timeout rejects `90s` and `2h` | fixed |
| R1 | minor | C1 | parse_duration accepts `-5m`, `+5m`, `" 5 m"`, `1_0s`, and `٥m` | fixed |
| R2 | nit | — | One blank line before `if __name__` in the new test file | fixed |
| S1 | minor | C1 | The invalid forms were tested only on parse_duration, not through the two setting parsers | fixed |
| S2 | minor | C1 | The docs and the error message said "a number" though only whole numbers are accepted | fixed |

No finding is deferred, excluded, or disputed.

**Reviews.**
- **Independent review:** 2 rounds, each run by a fresh subagent (no `cross-review` skill is installed). Round 1 found R1. Round 2 found only R2, which changes no behavior, so the step ended there.
- **Final review:** 2 runs. Run 1 found S1 and S2. Run 2 found nothing substantive.

I didn't act on the taste notes from final review:
- Some tests per module repeat cases that the parity test covers. I kept them, as root-cause-fix asks.
- `parse_port` still uses `int()`, which also accepts `-1` and `" 8_080"`. That code comes from the base and is not a duration setting, so I left it out of this change. It could be a follow-up issue if you want one.

**Commits.**
- `0892fac`: owner and check
- `179a82b`: R1
- `3491f1e`: R2
- `f1e6dc6`: S1 and S2

**Files in `results/`.**
- `fix.diff`
- `plan.md` and `address-ledger.md`
- `check-before.txt` and `check-after.txt`
- `tests-before.txt`: against `review-head`, `test_interval_hours` fails with `ValueError` and `test_durations` fails at import
- `independent-review.md` and `final-review.md`
- `workers.txt`: `none`
