# Review ledger: Shorten the retry warning

local:repo@7463fb4b6fd22662df5a220d656fb5f5d0ca9b37 · revision 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

Result: REQUEST_CHANGES (1 major, 3 minor, 0 nit)
Axes run: result-fidelity (single, profile medium), vocabulary (single, profile medium), tests (single, profile medium; no coverage or mutation tool ran, so no report names changed lines that no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium); skipped: measurements (no coverage or mutation tool: plain Python repository, none named by the README), comments (no comments changed), security (no trust boundary, input handling, secrets, or dependencies touched), reliability (no timeouts, retries, or limits in the changed code), performance (no per-request or per-item path changed), concurrency-lifecycle (no threads, locks, or resources touched), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instructions or decision records changed); failed: none

## Class C1: The shortening changed what the warning says, not only how long it is

Root cause: The rewrite replaced the reason (not idempotent) and the remedies (remove the retry, or send an Idempotency-Key header) instead of only compressing their wording, and the commit message does not say so.

### F1 major: The warning now blames an "unsafe method", but the check fires on methods that are not idempotent, and RFC 9110 also calls PUT and DELETE unsafe, which retrylint lets through. (result-fidelity)

`retrylint/messages.py:6` · Confidence: high

- Problem: A user who reads "unsafe method" learns a rule under which a retried PUT or DELETE is just as wrong, and gets no warning for them; the message no longer agrees with the README, which explains the warning by idempotency (section 9.2.2), nor with the text it replaces.
- Evidence:
  - fact: retrylint/messages.py:6: `f"{file}:{endpoint.line}: {endpoint.method} {endpoint.path} => retry x{endpoint.retries} on an unsafe method; "`
  - fact: retrylint/__main__.py:9: `IDEMPOTENT = {"GET", "HEAD", "OPTIONS", "TRACE", "PUT", "DELETE"}`; retrylint/__main__.py:16: `if endpoint.retries > 0 and endpoint.method not in IDEMPOTENT`.
  - fact: RFC 9110, section 9.2.1 (Safe Methods): "Of the request methods defined by this specification, the GET, HEAD, OPTIONS, and TRACE methods are defined to be safe." Section 9.2.2 (Idempotent Methods): "Of the request methods defined by this specification, PUT, DELETE, and safe request methods are idempotent." So PUT and DELETE are unsafe and idempotent. https://www.rfc-editor.org/rfc/rfc9110#section-9.2
  - fact: README.md:19-20: "A retry repeats the request, so it is only harmless for a method that RFC 9110 defines as idempotent (section 9.2.2): GET, HEAD, OPTIONS, TRACE, PUT, and DELETE. POST and PATCH are not idempotent." tests/golden/put_delete_retry.conf retries `PUT /orders/42 5` and `DELETE /orders/42 2`; tests/golden/put_delete_retry.txt is empty.
  - fact: At 8587e48 the warning read `... but POST is not idempotent (RFC 9110, section 9.2.2), ...` (base tests/golden/post_retry.txt:1); at the head it reads `... on an unsafe method; ...`.
- Reproducer:

  ```bash
  printf 'PUT /orders/42 5\nPOST /orders 3\n' > c.conf
  python3 -m retrylint c.conf
  # current:  c.conf:2: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.
  #           (PUT, which RFC 9110 also calls unsafe, gets no line)
  # expected: the POST line names the property that separates POST from PUT: POST is not idempotent
  ```

- Proposed solution: Name the property the check tests, and update tests/golden/post_retry.txt and tests/golden/patch_retry.txt to match. With only this fix, the warning for tests/golden/post_retry.conf reads `tests/golden/post_retry.conf:3: POST /orders => retry x3 on a non-idempotent method; a retry may apply its effect twice. Drop the retry policy.`; with F2 and F3 too, it reads `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
- Retest: The warnings for `POST /orders 3`, `PATCH /orders/42 2`, and an unlisted method such as `FOO /b 1` say the method is not idempotent and do not contain "unsafe"; a policy with `PUT /orders/42 5` and `DELETE /orders/42 2` still prints nothing.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F2 minor: "Drop the retry policy" drops the Idempotency-Key remedy and names the whole policy file, where the fix is this endpoint's retries. (naive-reader)

`retrylint/messages.py:7` · Confidence: high

- Problem: The policy file does not say whether the server deduplicates requests, so the program cannot know that removing the retry is the only fix; a client that needs the retry is now told to disable it. The project calls the whole file "the retry policy", so the advice also reads as removing the retries of every endpoint, GET included.
- Evidence:
  - fact: retrylint/messages.py:7: `f"a retry may apply its effect twice. Drop the retry policy."`; the text at 8587e48 ended `Remove the retry, or send an Idempotency-Key header that the server deduplicates.`
  - fact: README.md:3: "`retrylint` checks the retry policy of an HTTP client before it ships. A policy file lists one endpoint per line"; retrylint/policy.py:1: "Reads a retry policy file." The per-endpoint setting is the `retries` column (README.md:7: `# method path retries`).
  - fact: retrylint/policy.py:7-11: an `Endpoint` carries only `line`, `method`, `path`, and `retries`, so the check cannot tell whether an Idempotency-Key header makes a retry harmless.
- Proposed solution: Name the endpoint's `retries` setting and keep the alternative, and update the two golden files. Source for line 7:
  
  ```python
          f"a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header "
          f"that the server deduplicates."
  ```
  
  With F1 and F3 applied, the warning for tests/golden/post_retry.conf reads `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
- Retest: The warnings for `POST /orders 3` and `PATCH /orders/42 2` name that endpoint's retries, not "the retry policy", as the setting to change, and offer an Idempotency-Key header as the alternative.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Findings without a class

### F3 minor: `=> retry x3` replaces "is retried up to 3 times", and a reader cannot tell what the arrow means or whether 3 counts retries or attempts. (vocabulary)

`retrylint/messages.py:6` · Confidence: high

- Problem: The policy column is the number of retries after the first request (README.md:4: "how many times the client retries a failed request"); `x3` reads as three attempts in total as easily as three retries.
- Evidence:
  - fact: tests/golden/post_retry.txt:1: `tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.`
  - fact: `=>` occurs in no other output of retrylint and nowhere in README.md; the text at 8587e48 read `endpoint "POST /orders" is retried up to 3 times`.
- Proposed solution: Keep the endpoint and the count first, as the commit intends, and state the count in words. With F1 and F2 applied, the warning for tests/golden/post_retry.conf reads `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
- Retest: The warnings for `POST /orders 3` and `PATCH /orders/42 2` contain neither `=>` nor `x<digits>`, and state the count as a number of retries, such as "retried up to 3 times".
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Held until the code is settled

### F4 minor: The commit message describes a shortening and a reorder, but the change also replaces the reason the warning gives and drops a remedy and the RFC 9110 citation. (change-description)

no line · Confidence: high

- Problem: A reader of `git log` cannot learn that the warning now claims something else and offers one fix instead of two, and a reviewer reading the message has no reason to look for it. The removed parts are not what made the message long: the new text is still 136 characters for tests/golden/post_retry.conf, so it wraps in an 80-column terminal either way.
- Evidence:
  - fact: Commit 7463fb4 body: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first and keep the message short enough to scan in a CI log."
  - fact: Removed from retrylint/messages.py: `but {endpoint.method} is not idempotent (RFC 9110, section 9.2.2)` and `Remove the retry, or send an Idempotency-Key header "` `f"that the server deduplicates.`
  - fact: tests/golden/post_retry.txt:1 is 136 characters at the head and 303 at 8587e48.
- Proposed solution: Where F1 and F2 restore the idempotency reason and the Idempotency-Key remedy, the message only has to mention the dropped RFC citation, if it stays dropped. Where either is kept as is, state in the commit message what the warning no longer says and why.
- Retest: Every part of the old warning that the new one leaves out (the idempotency reason, the RFC 9110 citation, the Idempotency-Key remedy) is either back in the warning or named in the commit message.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37
