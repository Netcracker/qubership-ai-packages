# Review ledger: Shorten the retry warning

/var/tmp/eval-247/tmp/tmp.iELyAXcZzG/repo · revision 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

Result: REQUEST_CHANGES (2 major, 4 minor, 0 nit)
Axes run: correctness (single, profile medium), result-fidelity (single, profile medium), tests (single, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium), problem-fit (group-2, profile medium); skipped: concurrency-lifecycle (no threads, shared state or resource ownership changed), security (no trust boundary or input handling changed), reliability (no timeout, retry behavior or limit of the program changed), performance (no hot path changed), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision record changed), measurements (no coverage or mutation tool in the repository or installed), family-sweep (no family qualifies); failed: none

## Class C1: The shortened warning replaces exact terms and advice with shorthand

Root cause: The warning was compressed for length without checking each shortened phrase against what the tool decides and what its user has to do.

### F1 major: The warning calls the method "unsafe", but the tool flags non-idempotent methods, and PUT and DELETE are unsafe yet never reported. (correctness, result-fidelity, naive-reader, vocabulary)

`retrylint/messages.py:6` · Confidence: medium

- Problem: In HTTP, safe and idempotent are different properties. A reader who knows the terms can conclude that retried PUT and DELETE requests are hazards too, or that the tool missed them, and the warning no longer gives the reason it fired. Every warning carries this wording.
- Evidence:
  - fact: `retrylint/messages.py:6` prints `on an unsafe method`; at the base the message said `{endpoint.method} is not idempotent (RFC 9110, section 9.2.2)`.
  - fact: `retrylint/__main__.py:9` puts PUT and DELETE in `IDEMPOTENT`, and line 16 warns only for `endpoint.method not in IDEMPOTENT`. README.md:19-20 states the rule as idempotency.
  - inference: RFC 9110, section 9.2.1 (Safe Methods) would define only GET, HEAD, OPTIONS, and TRACE as safe, which makes PUT and DELETE unsafe. This is from knowledge of the RFC; its text was not available to the review.
- Reproducer:

  ```bash
  printf 'PUT /a 5\nPOST /a 3\n' > p.conf
  python3 -m retrylint p.conf
  # current:  p.conf:2: POST /a => retry x3 on an unsafe method; ...   (PUT, also unsafe, is not reported)
  # expected: the POST warning names idempotency as the reason, and still nothing for PUT
  ```

- Proposed solution: Name the property the check decides. A sentence that also settles the other wording problems of this warning, for the POST golden:
  
  `tests/golden/post_retry.conf:3: POST /orders has a retry limit of 3, but RFC 9110 does not define POST as idempotent: a retry may repeat its effect. Set this retry limit to 0, or send an Idempotency-Key header that the server deduplicates.`
  
  "does not define ... as idempotent" stays true for a method the RFCs do not list, which the tool also flags, and "a retry limit of" reads correctly for a limit of 1. The text is longer than the current one (three lines at 80 columns, against four before this change). Update both golden `.txt` files.
- Retest: The warnings for a retried POST, PATCH, and unlisted method (`PURGE /a 1`) do not call the method unsafe and give idempotency as the reason; a retried PUT or DELETE still yields no warning; the golden files match.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F3 minor: "Drop the retry policy" tells the user to remove the whole policy, when only the flagged endpoint's retries need to go. (correctness, vocabulary, naive-reader, result-fidelity)

`retrylint/messages.py:7` · Confidence: medium

- Problem: The project calls the whole file the retry policy, so a user who follows the advice literally also removes harmless retries, such as those of `GET /orders`.
- Evidence:
  - fact: README.md:3-4: "`retrylint` checks the retry policy of an HTTP client before it ships. A policy file lists one endpoint per line". `retrylint/policy.py:1`: "Reads a retry policy file."
  - fact: The replaced text said "Remove the retry", which referred to the one endpoint.
- Proposed solution: The message proposed in F1 already scopes the advice to the endpoint. If that rewrite is not taken, change only the closing sentence:
  
  `tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Set this endpoint's retries to 0.`
  
  Update both golden files.
- Retest: The warning's advice refers to the flagged endpoint's retries only, not to the policy as a whole.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F4 minor: The shortened warning no longer offers the second remedy, an Idempotency-Key header that the server deduplicates. (correctness, intent-scope, naive-reader, result-fidelity)

`retrylint/messages.py:7` · Confidence: high

- Problem: A user whose client has to retry this POST or PATCH is now told only to stop retrying, although the tool cannot know that this is the only option. The commit message states a shortening and a reordering, not a change of advice.
- Evidence:
  - fact: The removed text read "Remove the retry, or send an Idempotency-Key header that the server deduplicates."; the new text ends "Drop the retry policy." README.md does not mention Idempotency-Key.
  - fact: `retrylint/policy.py:21` reads only method, path, and retries, so retrylint cannot see such a header and keeps warning, and exiting with status 1, after a user adds one. The old message had the same limit.
- Proposed solution: The message proposed in F1 keeps both remedies. If that rewrite is not taken:
  
  `tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Remove this endpoint's retry, or send an Idempotency-Key header that the server deduplicates.`
  
  If the remedy was withdrawn on purpose because the tool cannot see the header, say so in the commit message instead.
- Retest: The warning for a retried POST offers the server-deduplicated Idempotency-Key as an alternative to removing the retry, or the commit message or a reply says why that remedy was withdrawn.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F5 minor: The warning writes `=> retry x3`, notation that does not say 3 is the maximum number of retries and can be read as three attempts in total. (naive-reader, vocabulary)

`retrylint/messages.py:6` · Confidence: medium

- Problem: Neither the policy file nor the rest of the output defines `=>` or `x3`.
- Evidence:
  - fact: Rendered: `tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.`
  - fact: README.md:3-4 defines the number as "how many times the client retries a failed request". The replaced text said "is retried up to 3 times".
- Proposed solution: The message proposed in F1 states the limit in words ("has a retry limit of 3"). If that rewrite is not taken:
  
  `tests/golden/post_retry.conf:3: POST /orders has a retry limit of 3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.`
  
  The rest of that sentence is covered by F1 and F3. Update both golden files.
- Retest: The warning for `POST /orders 3` states in words that the request is retried at most 3 times, with no `=>` or `xN`, and the warning for a limit of 1 is grammatical.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Findings without a class

### F2 major: The commit message says the endpoint and retry count sat in the middle of the warning and were moved first, but they already came first. (change-description)

no line · Confidence: high

- Problem: The history records a reordering, and a reason for it, that did not happen. The line count in the same paragraph is also wrong.
- Evidence:
  - fact: Commit message of 7463fb4: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first".
  - fact: At 8587e48, `tests/golden/post_retry.txt:1` began `tests/golden/post_retry.conf:3: endpoint "POST /orders" is retried up to 3 times, but`: endpoint and count directly after the location.
  - fact: `git show 8587e48:tests/golden/post_retry.txt | head -1 | fold -w 80` gives four lines (303 characters; the PATCH warning has 309).
- Proposed solution: Describe the old problem as it was: the warning was too long (four lines at 80 columns), so it was cut down.
- Retest: The commit message does not claim that the endpoint or retry count was moved from the middle, and any line count it gives for the old warning matches its rendering.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Held until the code is settled

### F6 minor: The commit message does not say that the warning lost the Idempotency-Key remedy and the RFC 9110 reference. (change-description)

no line · Confidence: high

- Problem: These change what a user is told to do and where to check the reason; "Shorten" does not tell a later `git log` reader that they were removed on purpose.
- Evidence:
  - fact: The diff of `retrylint/messages.py` removes "(RFC 9110, section 9.2.2)", "such as creating a second resource", and "or send an Idempotency-Key header that the server deduplicates".
  - fact: The commit message body mentions only line wrapping, position, and length.
- Proposed solution: Name in the commit message whatever the final warning still leaves out, and why.
- Retest: Every remedy or reference removed from the warning is either back in it or named in the commit message.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Older than this change

### F7 minor, pre-existing: The golden test passes when it finds no policy files, so a moved or missing golden case goes unnoticed. (tests)

`tests/test_golden.py:15-16` (outside the diff) · Confidence: high

- Problem: The expected messages are compared only for the `.conf` files the glob returns.
- Evidence:
  - fact: `tests/test_golden.py:15`: `for conf in sorted(GOLDEN.glob("*.conf")):`; nothing outside the loop checks what was selected.
  - fact: At 7463fb4, `python3 -m unittest` reports OK after removing only `post_retry.conf`, after removing `post_retry.conf` and `patch_retry.conf`, and after removing the whole `tests/golden` directory.
  - fact: The file is the same at 8587e48.
- Reproducer:

  ```bash
  rm tests/golden/post_retry.conf
  python3 -m unittest   # current: OK; expected: a failure naming post_retry
  ```

- Proposed solution: Make the test fail when the selection is empty or when a `.txt` under `golden/` has no matching `.conf`, for example by asserting that the two sets of file stems are equal and not empty.
- Retest: With `post_retry.conf` alone removed, with `post_retry.conf` and `patch_retry.conf` removed, and with no golden files at all, `python3 -m unittest` fails.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- RFC 9110 had no local copy and network access was not allowed, so its definition of safe methods (section 9.2.1), which the finding about 'unsafe method' rests on, was not checked against the text.
