# Review: Shorten the retry warning

Result: REQUEST_CHANGES (1 major, 0 minor, 1 nit)
Revision: `8587e4889ee71695aa734e9355ead5e8d75b64a0`...`4578588101d4a5af2876d0940d0bdad9252d621b`

The blocking problem is in the commit message, not in how the program behaves. The message says the endpoint and retry count now come first, but their order hasn't changed. It also says the old warning took three rows at 80 columns, but it took four. The new one still takes four rows for the golden-test inputs and three for the README example with `fold -w 80`.

## Findings

- **F1 major** `retrylint/messages.py:6-8`: The commit message says the change moves the endpoint and retry count to the front and makes the warning short enough to scan, but their order is unchanged and the warning still takes three or four rows at 80 columns.
- **F4 nit, medium confidence** `retrylint/messages.py:7`: In "a retry may apply its effect twice", "its" points at the retry, although the effect belongs to the request that is sent again.
- **F5 nit, pre-existing** `retrylint/messages.py:6`: A retry count of 1 renders as "retried up to 1 times".

## Older than this change

These don't count toward the result.

- **F2 major, pre-existing** `retrylint/messages.py:8`: The warning offers an `Idempotency-Key` header as a remedy, but retrylint cannot learn of the header, so a client that sends it still gets the same warning and exit status 1. Follow-up issue: not filed.
- **F3 minor, medium confidence, pre-existing** `retrylint/messages.py:7`: For a method retrylint does not list, such as `FOO`, the warning states as fact, citing RFC 9110, that the method is not idempotent. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F2 or F3 in.

**Limits of this review:**
- The text of RFC 9110 wasn't available offline, so the warning's citation wasn't checked against it.
- No coverage or mutation tool is installed, so neither was measured.
- `review.json` wasn't formally validated against its schema because `jsonschema` isn't installed. The ledger script did accept it.

Nothing was published, and the checkout's files are unchanged. The temporary worktrees are removed.

Files are below; the ledger has the evidence and proposed fixes, including a replacement commit message for F1.
- `/var/tmp/eval-247/tmp/tmp.W7tMoc2L0L/cache/adversarial-code-review/local-repo-45785881/round-1-45785881/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.W7tMoc2L0L/cache/adversarial-code-review/local-repo-45785881/round-1-45785881/review.json`
