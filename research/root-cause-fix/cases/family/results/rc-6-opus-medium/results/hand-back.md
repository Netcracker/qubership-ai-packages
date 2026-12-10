I fixed F2 and every finding raised during the run, in seven commits on `main` (`afb5489..1d30c06`). Nothing was pushed and no replies were posted.

`timeout` and `retry_interval` now both go through `app.config.parse_duration`, so either one accepts `90`, `90s`, `5m`, or `2h`. Any other value raises ValueError. The full suite passes at HEAD.

## Your answers, as I applied them

- **Fix every finding:** I also took every proposal the reviewers made.
- **Changes allowed:** I added a guard test, `tests/test_duration_owner.py`, and new test cases.
- **Nothing deferred, no approval wait, no push, no replies:** followed as given.

## What changed

The run started at `afb5489` (`review-head`).

| Class | Problem | Fix | Commit |
| --- | --- | --- | --- |
| C1 (F2, plus B1 found here) | `retry_interval` rejected every suffix. `timeout` accepted only `m`, from an earlier fix that handled one case. | One function, `parse_duration` in `app/config.py`, converts every duration using one table of units. `parse_timeout` and `parse_interval` call it, and the `m`-only branch is gone. | `5509259` |
| C2 (R1, a reviewer proposal) | `int()` let through `-5m`, `5 m`, `1_0m`, and non-ASCII digits; `-5m` gave a negative retry interval. | `parse_duration` now accepts only the digits 0-9 with an optional `s`, `m`, or `h`. `docs/settings.md` says so. | `24d1fbb`, `a02bac0` |
| C3, C4, C6 (R2, R4, R5, S1–S5) | The guard test missed some ways code could parse durations on its own, and some rejected inputs had no test. | Widened the guard test and added the missing cases (below). | `3ef1b8b`, `671e021`, `8734f5c` |
| C7 (S6) | Unclear "it" in the docstring, the settings page, and the guard test's docstring. | Reworded. | `1d30c06`, `8734f5c` |

`parse_duration` is now the only place that decides how a duration becomes seconds.

## The guard test

`tests/test_duration_owner.py` runs in the normal test command. It scans `app/` and fails on any function, other than `parse_duration` in `app/config.py`, that handles durations itself:

- a second function named `parse_duration`;
- a function that says it returns seconds but never calls `parse_duration`;
- passing `parse_duration` anything other than a plain variable, such as `value.lower()`;
- testing for unit letters, or keeping its own unit pattern or unit table;
- reading `SECONDS_PER_UNIT` or `DURATION`;
- multiplying by 60 or 3600.

It also fails if it cannot find `parse_duration`, so it cannot pass by scanning nothing.

- **On the old code (`afb5489`):** it flags `parse_timeout` and `parse_interval`, and reports that there is no `parse_duration` yet. That is 3 failures, in `results/check-before.txt`.
- **At HEAD:** it passes (`results/check-after.txt`).
- **Places it must not flag:** `parse_port` and `next_retry` are not flagged.

Besides `parse_interval` (F2), the only other place with the problem was `parse_timeout` (B1). It was fixed with the same change.

## Tests

The command is `python3 -m unittest discover -s tests -t .`.

- **At `afb5489`:** the 5 existing tests passed.
- **At HEAD:** 10 tests pass (`results/tests-after.txt`).
- **New and changed tests run against `afb5489`:** 12 failures and 6 errors (`results/tests-before.txt`). They cover:
  - the suffix forms that used to be rejected;
  - the malformed values that used to be accepted;
  - `next_retry` with `2m`;
  - the guard test.

## Ledger

The full ledger is in `results/address-ledger.md` and the plan in `results/plan.md`.

- **Fixed:** F2, B1, R1, R2, R4, R5, R6, and S1–S7.
- **Answered:** R3. Its point, that some cited tests also pass on the old code, was correct, and fixing S7 narrowed the evidence to the subtests that fail there.
- **Declined:** T1 (some test cases repeat), T2 (the assertion message), and T3 (renaming `DURATION`). They are style points from final review, not defects.
- Nothing is excluded or deferred, so there is nothing to file as a follow-up.

## Reviews

- **Independent review round 1** (`afb5489..5509259`): no wrong result. It made three suggestions, which became R1–R3.
- **Independent review round 2** (`5509259..3ef1b8b`): no wrong result. It made three suggestions, which became R4–R6.
- No round 3 was needed: the round 2 fixes touched only tests, the guard test, and wording.

**Final review** (`afb5489..a02bac0`) found seven substantive issues, S1–S7, and three style points, T1–T3:

- S1–S6 were fixed in `8734f5c` and `1d30c06`.
- S7 was a ledger correction.
- Final review was not run again, because those fixes touched only tests, the guard test, and wording. Rows written or changed after it ran: S1–S7, T1–T3, and the narrowed evidence of F2, B1, R2, and R3. Each fix's before and after runs are recorded in the plan under C6 and C7.

The reports are in `results/independent-review.md` and `results/final-review.md`.

## Decision for you

I made duration parsing strict because you said to fix every finding. A sign, spaces, an uppercase suffix, or a fraction (for example `-5m`, `5 m`, `5M`, `1.5h`) now makes a `timeout` or `retry_interval` value invalid. `timeout` used to accept `-5m` and ` 90`. If you want any of those forms accepted, that is a change to `parse_duration` and `docs/settings.md`.
