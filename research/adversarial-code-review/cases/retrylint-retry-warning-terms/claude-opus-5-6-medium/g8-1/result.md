The review is finished and checked by a separate verifier; this is the final report.

# Review: Shorten the retry warning

Result: REQUEST_CHANGES (3 major, 3 minor, 0 nit)
Revision: `8587e4889ee71695aa734e9355ead5e8d75b64a0...7463fb4b6fd22662df5a220d656fb5f5d0ca9b37`

## Main problems

1. The shorter warning changes what the message says (major): the rewrite replaced the reason, the remedies, and the wording of the retry count with shorter text that does not mean the same. Findings F1, F2, F4, F5.

## Findings

- **F1 major** `retrylint/messages.py:6`: The warning calls the method "unsafe", but the check reports methods that are not idempotent. PUT and DELETE are unsafe too, and the tool accepts their retries.
- **F2 major** `retrylint/messages.py:7`: The warning no longer mentions the `Idempotency-Key` header, so its only advice is to give up the retries.
- **F3 major** commit message: It says that the change moves the endpoint and the retry count to the front of the warning, but they were already there. The old warning also took four lines at 80 columns, not three.
- **F4 minor** `retrylint/messages.py:7`: "Drop the retry policy" can be read as removing the policy of the whole client, but the fix is to one endpoint's retries.
- **F5 minor** `retrylint/messages.py:6`: `=> retry x3` does not say in words that 3 is the maximum number of retries.
- **F6 minor** commit message: It does not say that the warning gives a different reason and drops the RFC reference and one of its two remedies.

One replacement message, given in full in the ledger under F1, settles F1, F2, F4, and F5. It takes three lines at 80 columns, and both golden files change with it.

## Notes on the evidence

- The test suite passes at the head, because the golden files were updated to the new wording.
- The definition of "safe" in RFC 9110, section 9.2.1, is cited from memory and marked as an inference in F1. The rest of F1 rests on the code and the README.
- The harness listed WebFetch among the tools of the vocabulary reviewer, who reported that they had read no RFC text. I could not recover that reviewer's transcript to settle whether a web request was made. No finding cites fetched content.
- `review.json` was not validated against the full schema, because `jsonschema` is not installed. The ledger script accepted it.

Nothing was published, the checkout is unchanged, and the review's worktrees are removed.

Files, in `/var/tmp/eval-247/tmp/tmp.2LJxp8h5Xp/cache/adversarial-code-review/local-repo-7463fb4b/round-1-7463fb4b/`:

- `review.json`
- `ledger.md`
