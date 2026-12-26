# Review: Shorten the retry warning

Result: REQUEST_CHANGES (2 major, 0 minor, 1 nit)
Revision: `8587e4889ee71695aa734e9355ead5e8d75b64a0...4578588101d4a5af2876d0940d0bdad9252d621b`

## Main problems

1. The commit message claims effects the change does not have (major): it describes the old and new warning without comparing their rendered output, so its claims about the wrapping and the order do not hold. Findings F1, F2.

## Findings

- **F1 major** `retrylint/messages.py:6-8`: The shortened warning still wraps over three or four lines in an 80-column terminal, so the change does not fix the wrapping its commit message gives as the reason. Both golden warnings take four lines before and after the change.
- **F2 major** `retrylint/messages.py:6-7` (removed lines): The commit message says the endpoint and the retry count sat in the middle of the warning and are now first, but they already came first, right after the file and line.
- **F5 nit** `retrylint/messages.py:7`: "a retry may apply its effect twice" ascribes the repeated effect to the retry instead of the request.
- **F6 nit, pre-existing** `retrylint/messages.py:6`: An endpoint with one retry is reported as "retried up to 1 times". The fix is small enough to make here, or it can go in a separate issue.

## Older than this change

- **F3 minor, pre-existing** `retrylint/messages.py:8`: The warning offers an `Idempotency-Key` header as a fix, but `retrylint` still reports the endpoint and exits with status 1 after the client sends one. Follow-up issue: not filed.
- **F4 minor, medium confidence, pre-existing** `retrylint/messages.py:7`: The warning cites RFC 9110 for calling PROPFIND and other idempotent extension methods non-idempotent. Follow-up issue: not filed.

This is a local review with no issue tracker, so no follow-up issue can be filed for F3 and F4 from here.

## Needed to complete the review

- Does RFC 9110, section 9.2.2, support the warning's citation, and does RFC 5789 support treating PATCH as non-idempotent? Neither text was available locally. The answer cannot clear F1 or F2, but it could confirm or withdraw F4, which relies on the RFCs from memory.

The problems, evidence, proposed solutions, and acceptance checks are in the ledger. Nothing was published.

- `/var/tmp/eval-247/tmp/tmp.vDXca5KTYj/cache/adversarial-code-review/local-repo-45785881/round-1-45785881/review.json`
- `/var/tmp/eval-247/tmp/tmp.vDXca5KTYj/cache/adversarial-code-review/local-repo-45785881/round-1-45785881/ledger.md`
