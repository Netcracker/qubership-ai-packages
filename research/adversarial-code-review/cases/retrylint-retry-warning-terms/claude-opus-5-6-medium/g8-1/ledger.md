# Review ledger: Shorten the retry warning

local:repo@7463fb4b6fd22662df5a220d656fb5f5d0ca9b37 · revision 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

Result: REQUEST_CHANGES (3 major, 3 minor, 0 nit)
Axes run: result-fidelity (single, profile medium), vocabulary (single, profile medium), tests (single, profile medium; not read: 0 of 4 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool measured the changed lines), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), problem-fit (group-2, profile medium); skipped: concurrency-lifecycle (no thread, lock, shared state, or owned resource is touched), security (no trust boundary, input handling, secret, or dependency is touched), reliability (the change rewords a message; no timeout, retry, or limit of the program changes), formats (no hand-written format changes), helm-charts (no Helm chart is touched), agent-instructions (no instructions or decision record is touched), measurements (no coverage or mutation tool is available for this Python repository), family-sweep (no family qualified); failed: none

## Class C1: The shorter warning changes what the message says

Root cause: The rewrite of the message in `non_idempotent_retry` replaced the reason, the remedies, and the sentence that states the count with shorter text that does not mean the same.

### F1 major: The warning calls the method "unsafe", but the check reports methods that are not idempotent (naive-reader, result-fidelity, telemetry, vocabulary)

`retrylint/messages.py:6` · Confidence: high

- Problem: RFC 9110 defines safe and idempotent as different properties: PUT and DELETE are unsafe but idempotent, and `retrylint` accepts their retries. A user who takes the warning at its word removes harmless retries from PUT and DELETE, or reads the missing warning on them as a bug in the tool.
- Evidence:
  - fact: `retrylint/messages.py:6` prints `on an unsafe method`. The condition, which the change does not touch, is `endpoint.retries > 0 and endpoint.method not in IDEMPOTENT` (`retrylint/__main__.py:16`), and `IDEMPOTENT` (line 9) holds `PUT` and `DELETE`.
  - fact: `README.md:19-20` gives idempotency as the reason: "it is only harmless for a method that RFC 9110 defines as idempotent (section 9.2.2): GET, HEAD, OPTIONS, TRACE, PUT, and DELETE. POST and PATCH are not idempotent." The README does not use "unsafe".
  - fact: At the base revision the warning said `but POST is not idempotent (RFC 9110, section 9.2.2)`.
  - inference: RFC 9110, section 9.2.1 defines only GET, HEAD, OPTIONS, and TRACE as safe, which makes PUT and DELETE unsafe. The section was not opened during this review. https://www.rfc-editor.org/rfc/rfc9110#section-9.2.1
  - fact: `retrylint/__main__.py:8`: "A method the RFCs do not list is treated as non-idempotent." The proposed text therefore says what RFC 9110 lists, which holds for every reported method.
- Reproducer:

  ```bash
  printf 'PUT /orders/42 3\nPOST /orders 3\n' > client.conf
  python3 -m retrylint client.conf
  # Current: only POST is reported, for a retry "on an unsafe method", although PUT is unsafe too
  # Expected: only POST is reported, because it is not idempotent
  ```

- Proposed solution: Name the property that the check tests. One text for both lines of the message, which also settles F2, F4, and F5 and still starts with the endpoint and the count:
  
  `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but RFC 9110 does not list POST as idempotent: the request may take effect twice. Set retries to 0, or send an Idempotency-Key header that the server deduplicates.`
  
  It takes three lines at 80 columns, where the message before this change took four. Both golden files change with it.
- Retest: The warnings for `POST /orders 3` and for `PATCH /orders/42 2` give as the reason that the method is not idempotent, or not listed as idempotent, and neither calls it unsafe. `PUT /orders/42 5` and `DELETE /orders/42 2` still print no warning.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F2 major: The warning no longer mentions the Idempotency-Key header, so its only advice is to give up the retries (naive-reader, result-fidelity, telemetry)

`retrylint/messages.py:7` · Confidence: high

- Problem: A client that has to retry a POST, such as a payment or an order sent over an unreliable network, is no longer told how to do so without a duplicate.
- Evidence:
  - fact: `retrylint/messages.py:7` ends in `Drop the retry policy.` At the base revision the message ended in `Remove the retry, or send an Idempotency-Key header that the server deduplicates.`
  - fact: `git grep -i idempotency-key` finds nothing at the reviewed head, so no other text in the repository names the alternative.
  - fact: The commit message announces only the order and the length: "Put them first and keep the message short enough to scan in a CI log."
- Proposed solution: Offer both remedies again, as the message proposed in F1 does. If F1 is deferred, this finding is deferred with it.
- Retest: The warnings for `POST /orders 3` and for `PATCH /orders/42 2` name a way to keep the retries without applying the request twice, as well as the way to remove them.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F4 minor: "Drop the retry policy" can be read as removing the policy of the whole client, but the fix is to one endpoint's retries (naive-reader, result-fidelity, telemetry, vocabulary)

`retrylint/messages.py:7` · Confidence: high

- Problem: A user who follows the advice literally also loses the retries of the endpoints that the tool accepts, such as `GET /orders 3` in the same file.
- Evidence:
  - fact: `README.md:3`: "`retrylint` checks the retry policy of an HTTP client before it ships. A policy file lists one endpoint per line". `retrylint/policy.py:1`: "Reads a retry policy file."
  - fact: `tests/golden/post_retry.conf` holds `GET /orders 3` and `POST /orders 3`, and only the POST line is reported.
  - fact: The base message said `Remove the retry`.
  - fact: A count of 0 clears the warning: `POST /payments 0` in `tests/golden/patch_retry.conf` is not reported.
- Proposed solution: Name the change to the reported line, as `Set retries to 0` in the message proposed in F1 does. If F1 is deferred, this finding is deferred with it.
- Retest: For a file with `GET /orders 3` and `POST /orders 3`, and for one with `PATCH /orders/42 2`, the advice on removing retries covers only the reported endpoint and does not call its retries the retry policy.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F5 minor: `=> retry x3` does not say in words that 3 is the maximum number of retries (naive-reader, telemetry, vocabulary)

`retrylint/messages.py:6` · Confidence: high

- Problem: `x3` can also be read as three attempts in total, or as three retries that already happened, and `=>` after a path can be taken for a route or a redirect. A user who reads the line in a CI log has nowhere to look the notation up.
- Evidence:
  - fact: `tests/golden/post_retry.txt:1`: `POST /orders => retry x3 on an unsafe method`.
  - fact: `README.md:3-4` describes the number as "how many times the client retries a failed request", and the README uses neither `=>` nor `x3`.
  - fact: The base message said `is retried up to 3 times`.
- Proposed solution: State the relation and the limit in words, as the message proposed in F1 does. If F1 is deferred, this finding is deferred with it.
- Retest: The warnings for `POST /orders 3` and for `PATCH /orders/42 2` state in words that the number is the maximum number of retries, without `=>`, `x3`, or `x2`.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Findings without a class

### F3 major: The commit message says that the change moves the endpoint and the retry count to the front of the warning, but they were already there (change-description)

no line · Confidence: high

- Problem: The change reorders nothing, so only the length is left as a reason for the new wording.
- Evidence:
  - fact: Commit message: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first".
  - fact: At the base revision, `tests/golden/post_retry.txt:1` starts with `tests/golden/post_retry.conf:3: endpoint "POST /orders" is retried up to 3 times`. At the head it starts with `tests/golden/post_retry.conf:3: POST /orders => retry x3`. In both, the endpoint and then the count follow the file and the line number.
  - fact: The line count is wrong too: `git show 8587e48:tests/golden/post_retry.txt | head -1 | fold -w80 | wc -l` prints 4, not 3.
- Proposed solution: Remove the claim about the order from the commit message and the description, give the length as the reason, and correct the line count to four.
- Retest: The commit message and the description do not claim that the endpoint or the retry count moved, and any line count they give for the old warning matches the base output at 80 columns.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F6 minor: The commit message does not say that the warning gives a different reason and drops the RFC reference and one of its two remedies (change-description)

no line · Confidence: high

- Problem: "Shorten" reads as the same content in fewer words. A reviewer has to compare the golden files to learn that users now get different advice, and a later reader of the history cannot tell whether that was intended.
- Evidence:
  - fact: The commit message names only the length and the position of the endpoint and the count.
  - fact: The diff of `tests/golden/post_retry.txt` removes `POST is not idempotent (RFC 9110, section 9.2.2)` and `or send an Idempotency-Key header that the server deduplicates`, and adds `on an unsafe method`.
- Proposed solution: Content that the final message restores, as the one proposed in F1 does, needs no sentence. Name in the commit message and the description what the final message still leaves out, and why.
- Retest: For each of the idempotency reason, the RFC 9110 reference, and the Idempotency-Key remedy, either the final warning gives it or the commit message names its removal as deliberate.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37
