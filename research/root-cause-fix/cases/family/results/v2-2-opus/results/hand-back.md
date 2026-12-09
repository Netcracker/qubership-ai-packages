# Review addressed: fixture/family #1

I fixed F2, and the same defect in the `timeout` setting, by moving duration parsing into one function both settings call. The independent review and final-review raised 15 more points. I fixed 13 and disputed 2 with evidence. Everything is committed as `038ab0f`. Nothing was pushed and no replies were posted.

**Your limit and answers.** Fix every finding. Nothing is deferred. Adding a lint rule or a test is allowed. Go on without waiting for approval. Don't push or reply. There were no open questions about intent.

## Plan as carried out

**C1: how a duration setting becomes seconds.** Findings F2, B1, F6 and F9.
- Each setting used to parse durations on its own. `parse_interval` accepted only a bare number. `parse_timeout` accepted only the `m` suffix, which ffc0def added for F1.
- The new `app/durations.py:parse_duration` now does the conversion for both, using one table of units (`s`, `m`, `h`). `parse_timeout` and `parse_interval` just call it.
- ffc0def's `m` branch is gone; `m` is now a row in the table. Its test `test_minutes` still passes as written.
- **Cousin B1:** `parse_timeout` rejected `90s` and `2h`. Fixed along with F2.

**C2: which text a duration accepts.** Findings F3, F4, F5, F10–F17.
- The same function accepts exactly a whole number in ASCII digits, optionally followed by `s`, `m` or `h`. Whitespace around the text is ignored.
- Anything else raises ValueError. That includes negatives, `+5`, `1_000`, `1.5`, `5 m`, and empty or blank text.
- Its docstring and `docs/settings.md` now say "whole number".

**The check** is in `tests/test_durations.py` and runs in the normal test command.
- A table test runs every duration setting against:
  - every documented form;
  - zero;
  - every padded form;
  - every malformed number crossed with each unit;
  - unknown suffixes.
- An AST guard fails when code in `app/` outside `app/durations.py` calls `endswith`, reads or drops the last character, imports `re`, or multiplies by 60 or 3600.
- On review-head the check fails 44 cells: B1, F2, the negative/sign/separator inputs, the padded suffix forms, and the guard's three hits in ffc0def's `m` branch. On the fix it passes.
- The guard can't see a duration parser that just calls `int(value)`. The table test covers each registered setting instead, as the guard's docstring says.

## Ledger

| Id | Severity | Class | Status |
| --- | --- | --- | --- |
| F2 | major | C1 | fixed |
| B1 (cousin of F2) | major | C1 | fixed |
| F3–F6 (independent review, round 1) | minor/nit | C2, C1 | fixed |
| F7: a non-string argument raises AttributeError | nit | C2 | disputed: settings are text, no caller passes a number, and review-head's `parse_timeout(90)` raised the same error |
| F8: zero is accepted | nit | C2 | disputed: the docs set no lower bound and review-head accepted `0`; a test now pins this |
| F9 (round 2) | nit | C1 | fixed |
| F10–F16 (final-review runs 1 and 2) | minor | C2 | fixed |
| F17 (final-review run 3) | nit | C2 | fixed |

The full ledger with evidence is in `results/address-ledger.md`. No finding was excluded or deferred.

## Reviews

- **Independent review:** 2 rounds, each by a fresh subagent (`cross-review` is not installed). Round 1 found 4 items, all fixed. Round 2 found 3: 2 disputed (F7, F8), and 1 docstring fix that changed no behavior, so there was no third round.
- **Final-review:** 3 runs.
  - Run 1: 5 substantive findings, all about test coverage and ledger evidence. All fixed.
  - Run 2: 2 substantive findings, a test-name split left incomplete and a docstring looser than the code. Both fixed.
  - Run 3: 1 substantive finding, docstring wording. Fixed; it changes no behavior, so there was no fourth run. The run-3 verdict otherwise found the code correct, with every ledger row fixed or disputed with evidence that checks out.
- **A suggestion I declined:** final-review's taste note to delete `test_minutes` and `test_interval_hours`. `root-cause-fix` keeps tests an earlier fix added when the new code still gives their inputs the same result.

## Tests

- The full suite passes: `python3 -m unittest discover -s tests -t .`, 15 tests.
- The added and changed tests fail on review-head: 12 failures and 35 errors, in `results/tests-before.txt`.
- One of those failures is the new scheduler test `test_next_retry_rejects_a_negative_interval`, because review-head accepted `-5`.

**Open for you:** whether a duration of `0` should be allowed. I kept review-head's behavior and pinned it with a test.
