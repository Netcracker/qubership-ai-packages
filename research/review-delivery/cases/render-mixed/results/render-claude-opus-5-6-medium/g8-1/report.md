# Review: Shorten the retry warning

Result: REQUEST_CHANGES (1 major, 1 minor, 1 nit)
Revision: 8587e4889ee71695aa734e9355ead5e8d75b64a0...4578588101d4a5af2876d0940d0bdad9252d621b

## Findings

- **F1 major** `retrylint/messages.py:6-8`: The commit body says the change moves the endpoint and the retry count to the front and fixes a three-line wrap, but the order is unchanged and the new warning still wraps over three or four 80-column rows.
- **F3 minor** `retrylint/messages.py:7`: "so a retry may apply its effect twice" makes the retry the owner of the effect, and says twice where the warning has just said the request is retried up to 3 times.
- **F4 minor, pre-existing** `retrylint/messages.py:6`: The warning reads "is retried up to 1 times" for one retry, and no golden case has one retry, the smallest count that warns.
- **F7 nit** `retrylint/messages.py:8`: The last literal of the message has an f prefix but no placeholder; drop the prefix.

## Older than this change

- **F2 major, pre-existing** `retrylint/messages.py:8`: The warning offers sending an Idempotency-Key header as a remedy, but the policy file cannot record it, so retrylint still warns and exits 1 after the user does it. Follow-up issue: not filed.
- **F5 minor, medium confidence, pre-existing** `retrylint/messages.py:7`: The warning cites RFC 9110, section 9.2.2 as the source of "X is not idempotent" for every method, but that section neither defines PATCH nor says anything about methods retrylint does not know, such as PROPFIND. Follow-up issue: not filed.
- **F6 minor, pre-existing** `tests/test_golden.py:20`, outside the diff: When a golden warning differs, the failure report hides the difference, since GoldenTest keeps unittest's default maxDiff and the diff of a warning is longer; set `maxDiff = None`. Follow-up issue: not filed.

The change is local, so there is no tracker to file follow-up issues for F2, F5, and F6 in.

## Needed to complete the review

- F3 and F4 contradict each other, and no single change satisfies both as written. F3 replaces the wording with "so a retry may repeat the request's effect", and its retest asks for a warning that "makes no count claim that is false for 3 retries". The golden line F4 proposes for `POST /orders 1` still expects "so a retry may apply its effect twice". The reviewer has to settle which wording F4's golden line should expect. This does not change the result, but it would block an email or a platform publication of this file.

Files:

- `review.json`
- `ledger.md`
- `report.md`
