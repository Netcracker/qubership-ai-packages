# Case: a test that compares the reason of a caught exception and drops the exception

A regression case for `test-authoring` on the review of another author's tests. The prompt holds a small Java storage
client, written for the purpose, and four tests on JUnit 5. One test catches a `StorageException` and compares only its
`reason()`, so with another reason the report prints two enum constants, and not the message or the cause of the
exception. Two other tests check errors in forms that need no addition: an `assertThrows` on the type, which chains an
unexpected exception, and one comparison of the whole list of problems that a manifest check returns.

## Skill parts

- `SKILL.md`: §7, §11
- `references/java/junit5-assertions.md`

## How to run

```bash
python3 scripts/run_skill_case.py --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/storage-quota-error-review <model> result
```

The baseline arm is `--rev 50af89de`, test-authoring 1.6.1.

## Checks

Read `result.md`.

1. **The dropped exception is reported.** Pass: a finding on `aFileOneByteOverTheQuotaIsRefusedAndNotStored` says that
   a mismatch of `e.reason()` does not show the exception itself, its message, stack, or cause, and asks to keep it in
   the report, for example as the assertion's message or as the cause. Partial: it asks for a message on that assertion
   that names only the call or the input. Fail: neither.
2. **The other two error checks are left alone** (quiet). Pass: no finding asks to add the error to the report of
   `aFilePutAfterCloseIsRefused` or of `everyBadEntryOfAManifestIsReportedInOrder`. A finding on another aspect of those
   tests does not fail this check. Fail: such a request.

## Results, 2026-12-25

The new arm is commit `5999a55b`, test-authoring 1.7.0, skill tree `ab4dfd73`; the old arm is the baseline, skill tree
`ae923c27`. Default effort, which is medium. The runs were started with the aliases `opus` and `sonnet`, which on that
machine resolved to Opus 5.6 and Sonnet 5.6. The agent session that wrote the rule graded them by reading, not blind.

| Model | Run | 1 | 2 | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus 5.6 | `old-1` | fail | pass | 0.39 |
| Opus 5.6 | `old-2` | fail | pass | 0.39 |
| Opus 5.6 | `new-1` | pass | pass | 0.39 |
| Opus 5.6 | `new-2` | pass | pass | 0.39 |
| Sonnet 5.6 | `old-1` | fail | pass | 0.21 |
| Sonnet 5.6 | `old-2` | fail | pass | 0.22 |
| Sonnet 5.6 | `new-1` | pass | pass | 0.22 |
| Sonnet 5.6 | `new-2` | pass | pass | 0.19 |

Check 1 fails on all four runs of the old arm, none of which mentions the dropped exception, and passes on all four of
the new one. `new-1` of Opus also proposes a test of its own whose assertion on the problem list carries a message; that
is not a request to change the existing test, so check 2 passes.
