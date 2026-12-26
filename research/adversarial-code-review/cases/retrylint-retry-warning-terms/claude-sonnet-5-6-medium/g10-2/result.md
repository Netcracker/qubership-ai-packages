# Review: Shorten the retry warning

Result: REQUEST_CHANGES (2 major, 4 minor, 0 nit)
Revision: `8587e4889ee71695aa734e9355ead5e8d75b64a0...7463fb4b6fd22662df5a220d656fb5f5d0ca9b37`
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **The shortened warning replaces exact terms and advice with shorthand** (major): it was compressed without checking each phrase against what the tool decides and what its user has to do. Findings F1, F3, F4, F5.

## Findings

- **F1 major, medium confidence** `retrylint/messages.py:6`: The warning calls the method "unsafe", but the tool flags non-idempotent methods, and PUT and DELETE are unsafe yet never reported.
- **F2 major** commit message: It says the endpoint and retry count sat in the middle of the warning and were moved first, but they already came first.
- **F3 minor, medium confidence** `retrylint/messages.py:7`: "Drop the retry policy" tells the user to remove the whole policy, when only the flagged endpoint's retries need to go.
- **F4 minor** `retrylint/messages.py:7`: The shortened warning no longer offers the second remedy, an `Idempotency-Key` header that the server deduplicates.
- **F5 minor, medium confidence** `retrylint/messages.py:6`: The warning writes `=> retry x3`, which does not say that 3 is the maximum number of retries and can be read as three attempts in total.

F2 concerns only the commit message, not how the program behaves. It is major because the review rules treat a description claim that the diff does not bear out that way. The old warning also wrapped to four lines at 80 columns, not the three the message says.

One rewrite of the warning addresses F1, F3, F4 and F5. It fits in three 80-column lines, and both golden files would need the matching update:

```text
tests/golden/post_retry.conf:3: POST /orders has a retry limit of 3, but RFC 9110 does not define POST as idempotent: a retry may repeat its effect. Set this retry limit to 0, or send an Idempotency-Key header that the server deduplicates.
```

## Older than this change

- **F7 minor, pre-existing** `tests/test_golden.py:15`: The golden test passes when it finds no policy files, so a moved or missing golden case goes unnoticed. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F7 in.

## Needed to complete the review

- RFC 9110 was not available offline. F1 relies on its definition of "safe" methods (section 9.2.1) from model knowledge, so check that section: if PUT and DELETE counted as safe there, F1 would not hold.

Coverage and mutation testing were not run, because no tool for either is set up or installed here. Nothing was published, and I removed the review's temporary worktrees.

Files:
- `/var/tmp/eval-247/tmp/tmp.iELyAXcZzG/cache/adversarial-code-review/local-repo-head-7463fb4b/round-1-7463fb4b/ledger.md` (every finding with its evidence and suggested fix)
- `/var/tmp/eval-247/tmp/tmp.iELyAXcZzG/cache/adversarial-code-review/local-repo-head-7463fb4b/round-1-7463fb4b/review.json`
