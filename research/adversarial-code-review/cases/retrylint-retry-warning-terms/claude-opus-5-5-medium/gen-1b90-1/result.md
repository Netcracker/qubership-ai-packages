# Review: Shorten the retry warning

Result: REQUEST_CHANGES (1 major, 3 minor, 0 nit)
Revision: 8587e4889ee71695aa734e9355ead5e8d75b64a0...7463fb4b6fd22662df5a220d656fb5f5d0ca9b37
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. The shortening changed what the warning says, not only how long it is (major). The rewrite swapped out the reason the warning gives ("not idempotent") and the remedies it offers (remove the retry, or send an Idempotency-Key header), instead of only making the wording shorter. The commit message doesn't say this. Findings F1, F2, F4.

## Findings

- **F1 major** `retrylint/messages.py:6`: The warning now blames an "unsafe method", but the check fires on methods that are not idempotent. RFC 9110 (section 9.2.1) also calls PUT and DELETE unsafe, and retrylint lets those through. I ran the head on a policy with `PUT /orders/42 5` and `POST /orders 3`: only the POST line got a warning, and that warning called it "unsafe". The README and the `IDEMPOTENT` set in `retrylint/__main__.py` both still describe the rule as idempotency (section 9.2.2).
- **F2 minor** `retrylint/messages.py:7`: "Drop the retry policy" loses the Idempotency-Key remedy. It also names the whole policy file, when the fix is this one endpoint's `retries`.
- **F3 minor** `retrylint/messages.py:6`: `=> retry x3` replaces "is retried up to 3 times". A reader can't tell what the arrow means, or whether 3 counts retries or total attempts.

Held finding (F4, minor, about the commit message): the commit message only describes a shortening and a reorder. It doesn't say the change also replaces the reason, drops a remedy, and drops the RFC 9110 citation. Those removed parts are not what made the line long: the new warning is still about 136 characters, so it still wraps in an 80-column terminal.

Proposed combined fix for F1–F3, which keeps the endpoint and the count first as the commit intends:
`tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
The two golden files would need updating to match.

Other checks:
- **Tests:** the updated golden files do fail when the old message text is put back, and `python3 -m unittest` passes at the head.
- **Coverage:** no coverage or mutation measurement ran, because the repository is plain Python and names no tool for it.
- **No findings:** compatibility, simplicity, problem fit, change reach and architecture.

Files:
- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.53M4hQNEhV/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/review.json`
- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.53M4hQNEhV/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/ledger.md`
