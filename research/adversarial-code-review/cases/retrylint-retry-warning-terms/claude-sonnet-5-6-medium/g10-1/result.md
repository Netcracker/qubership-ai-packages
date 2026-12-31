# Review: Shorten the retry warning

Result: REQUEST_CHANGES (1 major, 4 minor, 1 nit)
Revision: 8587e4889ee71695aa734e9355ead5e8d75b64a0...7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Main problems

1. **Compressing the warning lost precise wording and advice (major).** The message was cut to shorthand, so the reason, retry count and remedies became looser or went missing. Findings F1, F2, F3, F4.
2. **The commit message does not match the change (minor).** It omits the dropped advice and misdescribes the old output. Findings F5, F6.

## Findings

- **F1 major** `retrylint/messages.py:6`: The warning says the retry is on an "unsafe method", but the check is for non-idempotent methods; `PUT` and `DELETE` are unsafe yet never flagged.
- **F2 minor** `retrylint/messages.py:7`: The warning drops the `Idempotency-Key` alternative, so a user whose `POST` or `PATCH` must be retried is told only to stop retrying.
- **F3 minor** `retrylint/messages.py:7`: "Drop the retry policy" reads as removing the client's whole policy, when only the reported endpoint's retries need to go.
- **F4 minor** `retrylint/messages.py:6`: "=> retry x3" does not say that 3 is the maximum number of retries after the first request.
- **F5 minor** (commit message): It does not say that the warning no longer offers the `Idempotency-Key` alternative.
- **F6 nit** (commit message): It says the old warning wrapped over three lines with the endpoint and count in the middle. It wrapped over four, with both on the first line.

## Needed to complete the review

- Does RFC 9110, section 9.2.1, define only `GET`, `HEAD`, `OPTIONS` and `TRACE` as safe? F1 rests partly on that. No copy of the RFC was available, so this comes from model knowledge of it.

---

**Checks run:** the existing test passes at the head, and the two changed golden files fail against the old message, so they do test the new wording. No coverage or mutation tool is installed, so neither was measured. The review file was not validated against its schema because `jsonschema` is not installed; the ledger rendered from it without errors.

Nothing was published, and I changed no files in the checkout and made no commits. The review's temporary worktrees are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.bXsChRW8KA/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/`:
- `/var/tmp/eval-247/tmp/tmp.bXsChRW8KA/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/ledger.md`: each finding with its evidence, proposed wording and acceptance check
- `/var/tmp/eval-247/tmp/tmp.bXsChRW8KA/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/review.json`
