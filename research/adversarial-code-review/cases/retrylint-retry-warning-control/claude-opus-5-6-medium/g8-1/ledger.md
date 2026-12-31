# Review ledger: Shorten the retry warning

/var/tmp/eval-247/tmp/tmp.vDXca5KTYj/repo · revision 4578588101d4a5af2876d0940d0bdad9252d621b

Result: REQUEST_CHANGES (2 major, 0 minor, 1 nit)
Axes run: change-description (single, profile medium), naive-reader (single, profile medium), tests (single, profile medium; not read: 0 of 5 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so nothing but reading names an unchecked changed line), comments (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 3 lines (0%), scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 3 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 3 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium); skipped: concurrency-lifecycle (no thread, lock, shared state, or owned resource changed), security (the change rewords one message and touches no trust boundary, input handling, secret, or dependency), reliability (no timeout, retry, or limit of the program itself changed), performance (only the text of a message changed, not the work per endpoint), formats (no format a person writes changed), helm-charts (no Helm chart changed), agent-instructions (no instructions or decision records changed), measurements (no Python coverage or mutation tool is installed or named by the repository), family-sweep (no defect family qualified); failed: none

## Class C1: The commit message claims effects the change does not have

Root cause: The commit message describes the old and the new warning without a comparison of their rendered output, so its claims about the wrapping and the order do not hold.

### F1 major: The shortened warning still wraps over three or four lines in an 80-column terminal, so the change does not fix the wrapping its commit message gives as the reason (change-description, correctness, intent-scope)

`retrylint/messages.py:6-8` · Confidence: high

- Problem: Both golden warnings take four lines before and after the change. With a file name as short as the README's `client.conf`, the warning goes from four lines to three, which is the count the commit message complains about.
- Evidence:
  - fact: The commit message says: "The warning wrapped over three lines in an 80-column terminal" and "keep the message short enough to scan in a CI log".
  - fact: Characters and lines at 80 columns, base to head (`python3 -m retrylint <file> | head -1 | fold -w 80`): tests/golden/post_retry.conf 303 to 245 characters, 4 to 4 lines; tests/golden/patch_retry.conf 309 to 251 characters, 4 to 4 lines; the README's policy saved as client.conf 286 to 228 characters, 4 to 3 lines.
  - inference: Without the file and line prefix, the `POST /orders` warning is 213 characters at the head, so no file name brings it to two lines.
- Reproducer:

  ```bash
  printf '# method path retries\nGET /orders 3\nPOST /orders 3\n' > client.conf
  python3 -m retrylint client.conf | head -1 | fold -w 80
  # current: 3 lines
  # expected: 2 lines
  python3 -m retrylint tests/golden/post_retry.conf | head -1 | fold -w 80
  # current: 4 lines, as before the change
  # expected: 3 lines or fewer
  ```

- Proposed solution: Shorten the warning until it takes fewer than three lines for a short file name. The README already cites RFC 9110, section 9.2.2, and explains why a retry can do harm, so the warning can leave both out. This takes two lines for `client.conf`, and three instead of four for each golden sample:
  
  ```text
  client.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent. Remove the retry, or send an Idempotency-Key that the server deduplicates.
  ```
  
  If the citation and the consequence have to stay in the warning, correct the commit message instead: 58 characters fewer per warning, and four lines down to three only for a short file name.
- Retest: At 80 columns, the warning for `POST /orders 3` on line 3 of client.conf takes at most two lines, and the warnings for tests/golden/post_retry.conf and tests/golden/patch_retry.conf take at most three each; or the commit message no longer says that the change fixes the wrapping, and every line count it states for the old or the new warning matches the output.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

### F2 major: The commit message says the endpoint and the retry count sat in the middle of the warning and are now first, but they already came first, right after the file and line (change-description, intent-scope)

`retrylint/messages.py:6-7` (removed line) · Confidence: high

- Problem: A reader of `git log` looks for a reordering that did not happen, and does not learn what the change removed.
- Evidence:
  - fact: The commit message says: "the endpoint and the retry count sat in the middle of it. Put them first".
  - fact: At the base, tests/golden/post_retry.txt:1 begins `tests/golden/post_retry.conf:3: endpoint "POST /orders" is retried up to 3 times, but POST is not idempotent`.
  - fact: At the head, tests/golden/post_retry.txt:1 begins `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent`.
- Proposed solution: Drop the claim about the order from the commit message, and name what the change removes: the word `endpoint`, the quotation marks around the method and path, and the example `such as creating a second resource`.
- Retest: Every statement in the commit message about the order of the warning's parts holds when tests/golden/post_retry.txt and tests/golden/patch_retry.txt are compared between the base and the head.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

## Findings without a class

### F5 nit: "a retry may apply its effect twice" ascribes the repeated effect to the retry instead of the request (correctness, naive-reader)

`retrylint/messages.py:7` · Confidence: high

- Problem: One retry applies the effect once more; it is the request whose effect repeats.
- Evidence:
  - fact: The base text was `and a retried request may apply its effect twice, such as creating a second resource`; the head reads `so a retry may apply its effect twice` (tests/golden/post_retry.txt:1).
  - inference: With `retried up to 3 times` in the same sentence, the request can be sent four times, so "twice" also understates how often its effect can be applied.
  - fact: README.md already has a shorter wording: `whose retries can repeat a side effect`.
- Proposed solution: Use the README's wording in the message and in both golden files:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may repeat a side effect. Remove the retry, or send an Idempotency-Key header that the server deduplicates.
  ```
- Retest: The warnings for `POST /orders 3` and `PATCH /orders/42 2` do not state that one retry applies an effect twice.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

### F6 nit, pre-existing: An endpoint with one retry is reported as "retried up to 1 times" (correctness)

`retrylint/messages.py:6` · Confidence: high

- Evidence:
  - fact: For `POST /orders 1`, retrylint prints `POST /orders is retried up to 1 times, but POST is not idempotent`. The base prints `1 times` too.
- Proposed solution: With the singular for one retry, `POST /orders 1` gives:
  
  ```text
  client.conf:1: POST /orders is retried up to 1 time, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may apply its effect twice. Remove the retry, or send an Idempotency-Key header that the server deduplicates.
  ```
- Suggestion:

  ```python
          f"{file}:{endpoint.line}: {endpoint.method} {endpoint.path} is retried up to {endpoint.retries} "
          f"{'time' if endpoint.retries == 1 else 'times'}, but "
  ```

- Retest: The warnings for `POST /orders 1` and `PATCH /orders/42 1` do not contain `1 times`, and the one for `POST /orders 3` still reads `3 times` if it states the count that way.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: extend_scope
- Follow-up: not filed

## Older than this change

### F3 minor, pre-existing: The warning offers an Idempotency-Key header as a fix, but retrylint still reports the endpoint and exits with status 1 after the client sends one (change-reach, telemetry, naive-reader)

`retrylint/messages.py:8` · Confidence: high

- Problem: A CI job stays red for a user who takes the second remedy, and the message does not tell them whether their fix is wrong or the tool cannot see it.
- Evidence:
  - fact: retrylint/__main__.py:16 decides from the method and the retry count alone: `if endpoint.retries > 0 and endpoint.method not in IDEMPOTENT`. retrylint/__main__.py:28 returns 1 when there is any warning.
  - fact: retrylint/policy.py:21 accepts exactly three fields, `method, path, retries = line.split()`, so a policy file cannot record the header. The line `POST /orders 3 Idempotency-Key` ends in `ValueError: too many values to unpack (expected 3)`.
  - fact: README.md documents no way to declare the header or to suppress a warning.
  - fact: The base message ends with the same sentence, `Remove the retry, or send an Idempotency-Key header that the server deduplicates.`, and the base code decides the same way.
- Proposed solution: Let the policy file declare that an endpoint sends an Idempotency-Key header that the server deduplicates, print no warning for such an endpoint, and document the syntax in the README. The warning for an endpoint without the declaration then names that step:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may repeat a side effect. Remove the retry, or send an Idempotency-Key header that the server deduplicates and declare it in the policy file.
  ```
- Retest: For `POST /orders 3` and for `PATCH /orders/42 2`, either every remedy the warning names has a documented policy-file form for which `python3 -m retrylint` prints no warning and exits with status 0, or the warning says which remedy retrylint cannot detect.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed

### F4 minor, pre-existing: The warning cites RFC 9110 for calling PROPFIND and other idempotent extension methods non-idempotent (correctness)

`retrylint/messages.py:7` · Confidence: medium

- Problem: For a WebDAV client the statement is false, and the advice is to remove a retry that is safe.
- Evidence:
  - fact: For `PROPPATCH /dav 3`, retrylint prints the same claim about PROPPATCH as the reproducer shows for PROPFIND, and for the made-up method in `FROB /dav 3` the same claim about FROB.
  - fact: retrylint/__main__.py:8 says: "A method the RFCs do not list is treated as non-idempotent." The message does not show that this is an assumption.
  - fact: The base prints the same claim: `endpoint "PROPFIND /dav" is retried up to 3 times, but PROPFIND is not idempotent (RFC 9110, section 9.2.2)`.
  - inference: RFC 4918, sections 9.1 and 9.2, defines PROPFIND and PROPPATCH as idempotent, and RFC 9110, section 9.2.2, classifies only the methods that RFC 9110 itself defines. Both are cited from memory, since the review had no network access.
- Reproducer:

  ```bash
  echo 'PROPFIND /dav 3' > client.conf
  python3 -m retrylint client.conf
  # current: ... but PROPFIND is not idempotent (RFC 9110, section 9.2.2) ...
  # expected: no claim that PROPFIND is not idempotent
  ```

- Proposed solution: The `IDEMPOTENT` set in `retrylint/__main__.py` decides that every method it lacks is non-idempotent. Take the answer from the IANA HTTP Method Registry, which records for each registered method whether it is idempotent, and report a method the registry does not list as unknown:
  
  ```text
  client.conf:1: FROB /dav is retried up to 3 times, but retrylint does not know whether FROB is idempotent. Remove the retry, or ignore this warning if FROB is idempotent.
  ```
- Retest: The output for `PROPFIND /dav 3` and `PROPPATCH /dav 3` does not state that the method is not idempotent, and the output for an unregistered method, such as `FROB /dav 3`, does not cite RFC 9110 for such a statement.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- RFC 9110 and RFC 5789 were not available locally, so the citation of section 9.2.2 in the warning was not checked against their text.
