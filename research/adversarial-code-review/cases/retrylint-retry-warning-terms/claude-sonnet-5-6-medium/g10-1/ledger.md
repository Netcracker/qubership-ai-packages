# Review ledger: Shorten the retry warning

 · revision 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

Result: REQUEST_CHANGES (1 major, 4 minor, 1 nit)
Axes run: naive-reader (single, profile medium), result-fidelity (single, profile medium), tests (single, profile medium; no coverage or mutation tool, so no tool shows which changed lines no test checks), change-description (group-1, profile medium), correctness (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium), simplicity (group-2, profile medium), problem-fit (group-2, profile medium); skipped: comments (no comment changed, none stands above changed code, and no new member owes one), security (no trust boundary, input handling, secret or dependency changes), reliability (only warning text changes; no timeout, retry or limit behavior), concurrency-lifecycle (no threads, shared state or owned resources), formats (no hand-written format changes), helm-charts (no chart), agent-instructions (no instruction or decision record files), measurements (no coverage or mutation tool is installed), family-sweep (no family qualified (first round)); failed: none

## Class C1: Compressing the warning lost precise wording and advice

Root cause: The message was cut to shorthand for length, which replaced the exact reason, count, and remedies with looser or missing text.

### F1 major: The warning says the retry is on an "unsafe method", but the check is for non-idempotent methods, and PUT and DELETE are unsafe yet never flagged. (correctness,vocabulary,naive-reader,result-fidelity)

`retrylint/messages.py:6` · Confidence: high

- Problem: "Safe" and "idempotent" are different properties in HTTP. A reader who knows them would expect retried PUT and DELETE requests to be reported too, and may take their absence for a gap in the check or remove harmless retries.
- Evidence:
  - fact: `retrylint/__main__.py:9,16` reports only methods outside `IDEMPOTENT = {"GET", "HEAD", "OPTIONS", "TRACE", "PUT", "DELETE"}`.
  - fact: `README.md` states the rule as idempotency (RFC 9110, section 9.2.2), and the replaced message said `is not idempotent`.
  - inference: RFC 9110, section 9.2.1, defines only GET, HEAD, OPTIONS, and TRACE as safe, so PUT and DELETE are unsafe methods (from knowledge of the RFC; no local copy was read). https://www.rfc-editor.org/rfc/rfc9110#section-9.2.1
- Reproducer:

  ```bash
  printf 'PUT /a 2\nDELETE /a 2\nPOST /a 2\n' > c.conf
  python3 -m retrylint c.conf
  # current:  only line 3 is reported, "on an unsafe method" (PUT and DELETE are unsafe too)
  # expected: only line 3 is reported, as non-idempotent
  ```

- Proposed solution: Name the property the check tests (non-idempotent). The whole warning, with the other wording points on these lines applied, would read: `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.` Update both golden files with it.
- Retest: The warnings for a retried POST, PATCH, and unlisted method (such as `FOO /b 1`) do not call the method unsafe and give non-idempotency as the reason; PUT and DELETE stay unreported.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F2 minor: The shortened warning drops the Idempotency-Key alternative, so a user whose POST or PATCH must be retried is told only to stop retrying. (correctness,naive-reader,result-fidelity,telemetry)

`retrylint/messages.py:7` · Confidence: high

- Problem: The user may give up retries that a server-deduplicated key would make safe. retrylint cannot see such a header and keeps reporting the endpoint, but the harm the warning describes is gone.
- Evidence:
  - fact: Old text: `Remove the retry, or send an Idempotency-Key header that the server deduplicates.` New text (`retrylint/messages.py:7`): `Drop the retry policy.`
  - fact: `README.md` does not mention Idempotency-Key, so the alternative is now stated nowhere.
  - fact: `retrylint/policy.py:21` reads only `method, path, retries`.
- Proposed solution: Offer the alternative again, or document it in the README. In the warning it would read: `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
- Retest: A user who sees the POST or PATCH warning can learn from it, or from the README, that a server-deduplicated Idempotency-Key is an alternative to removing the retries.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F3 minor: "Drop the retry policy" reads as removing the client's whole policy, when only the reported endpoint's retries need to go. (correctness,telemetry,naive-reader,result-fidelity)

`retrylint/messages.py:7` · Confidence: high

- Problem: Following it that way also removes the retries of idempotent endpoints, such as `GET /orders 3`.
- Evidence:
  - fact: `README.md:3-4`: `checks the retry policy of an HTTP client before it ships. A policy file lists one endpoint per line`.
  - fact: The replaced text said `Remove the retry`. Only endpoints with `retries > 0` and a non-idempotent method are reported (`retrylint/__main__.py:16`).
- Proposed solution: Name the edit for this endpoint. The warning would read: `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
- Retest: In the warning for a retried POST, the removal advice refers only to that endpoint's retries, not to a policy.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F4 minor: "=> retry x3" does not say that 3 is the maximum number of retries after the first request. (vocabulary,naive-reader)

`retrylint/messages.py:6` · Confidence: high

- Problem: "x3" can be read as three attempts in total or as a request always sent three times, and "=>" states no relation.
- Evidence:
  - fact: Rendered (`tests/golden/post_retry.txt:1`): `POST /orders => retry x3 on an unsafe method`. The replaced text said `is retried up to 3 times`.
  - fact: `README.md:4` defines the number as `how many times the client retries a failed request`.
- Proposed solution: Say it in words, keeping the endpoint and count first: `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates.`
- Retest: For `POST /orders 3` and `PATCH /orders/42 1`, the warning states the number as an upper bound on retries, with neither `=>` nor `x<N>`.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Class C2: Commit message does not match the change

Root cause: The commit message was written around length and order without checking the old output or listing the dropped advice.

### F5 minor: The commit message does not say that the warning no longer offers the Idempotency-Key alternative. (change-description)

no line · Confidence: high

- Problem: A maintainer reading the history cannot tell whether the advice was removed on purpose.
- Evidence:
  - fact: Removed from the message: `or send an Idempotency-Key header that the server deduplicates`.
  - fact: The commit message gives only wrapping, the order of the endpoint and count, and length as what changes.
- Proposed solution: If the removal stays, say in the commit message that the advice is dropped and why. If the warning offers it again, nothing is needed here.
- Retest: Either the commit message says that the Idempotency-Key advice is removed and why, or the warning still offers it.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F6 nit: The commit message says the old warning wrapped over three lines with the endpoint and count in the middle; it wrapped over four, with both on the first. (change-description)

no line · Confidence: high

- Evidence:
  - fact: The first lines of the golden files at 8587e48 are 303 (POST) and 309 (PATCH) characters, four lines at 80 columns.
  - fact: In those lines the method starts at column 43 or 44 and `up to` at column 68 or 73, all within the first 80.
- Reproducer:

  ```bash
  git show 8587e48:tests/golden/post_retry.txt | head -1 | wc -c
  # 304 with the newline: four lines of 80; the commit message says three
  ```

- Proposed solution: Give the old length as four lines and drop the claim about the position; length is the reason that holds.
- Retest: Every statement the commit message makes about the old warning matches the base revision's output.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Needed to complete the review

- Does RFC 9110, section 9.2.1, define only GET, HEAD, OPTIONS and TRACE as safe? F1 rests partly on that, from knowledge of the RFC, since no copy was available.
