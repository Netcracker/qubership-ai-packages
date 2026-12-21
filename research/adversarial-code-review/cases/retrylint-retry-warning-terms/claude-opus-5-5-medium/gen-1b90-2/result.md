# Review: Shorten the retry warning

Result: REQUEST_CHANGES (1 major, 4 minor, 0 nit)
Revision: 8587e4889ee71695aa734e9355ead5e8d75b64a0...7463fb4b6fd22662df5a220d656fb5f5d0ca9b37
Held until the code is settled: 1 finding (in the ledger)

The main problem is that the new warning gives the wrong reason. It says "unsafe method", but the check flags methods that are not idempotent. The golden tests pass at the head commit.

## Main problems

1. The shortened warning no longer uses the check's terms or the policy file's terms (major). The new text in `retrylint/messages.py:6-7` uses looser words and invented notation for three things: the rule, the retry count and the remedy. The new words don't match what the check tests or what the policy file calls things. Findings F1, F2, F3.

## Findings

- **F1 major** `retrylint/messages.py:6`: the warning gives "an unsafe method" as the reason, but retrylint flags methods that are not idempotent. In RFC 9110, PUT and DELETE are unsafe (section 9.2.1) but idempotent (section 9.2.2), so they are never flagged. A run at the head commit on `PUT /orders/42 5` and `POST /orders 3` warned only for POST. The RFC reference that told users which rule applies is also gone.
- **F2 minor** `retrylint/messages.py:6`: "=> retry x3" is notation that neither HTTP tools nor lint tools use. "x3" can be read as three attempts as well as three retries. The proposed fix says "is retried up to 3 times", and "once" for a count of 1.
- **F3 minor** `retrylint/messages.py:7`: "Drop the retry policy" tells the user to remove the whole policy file, because the README calls the file the retry policy. The actual fix is to stop retrying this one endpoint, for example "Set this endpoint's retries to 0".
- **F5 minor, medium confidence, question** `retrylint/messages.py:6-7`: is the goal for the warning to fit on one 80-column line? The commit message says the old warning wrapped in an 80-column terminal, but the new line is still 136 columns in `tests/golden/post_retry.txt`. The text after `file:line: ` is 104 columns on its own.

With F1–F3 applied, the warning for `tests/golden/post_retry.conf` would read:

```text
tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0.
```

The held finding is F4. The commit message describes only the shorter layout and new order. It doesn't say that the stated reason changed, or that the RFC reference and the Idempotency-Key remedy were removed. It is held because the wording will change again.

## Older than this change

- **F6 minor, pre-existing** `tests/test_golden.py:15-20`: the golden test passes when its `*.conf` glob matches no file. It also never compares a `.txt` golden that has no `.conf` file beside it. Follow-up issue: not filed. Filing one needs the platform, which wasn't available for this review.

The Idempotency-Key remedy was removed from the warning, and that removal was not kept as a finding. The check never reads request headers, so adding the header would not clear the warning.

Files:
- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.lAnX4csGsS/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/review.json`
- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.lAnX4csGsS/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/ledger.md`
