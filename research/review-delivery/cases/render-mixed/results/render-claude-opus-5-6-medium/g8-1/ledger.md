# Review ledger: Shorten the retry warning

local:8587e4889ee71695aa734e9355ead5e8d75b64a0..4578588101d4a5af2876d0940d0bdad9252d621b · revision 4578588101d4a5af2876d0940d0bdad9252d621b

Result: REQUEST_CHANGES (1 major, 1 minor, 1 nit)
Axes run: change-description (single, profile medium), naive-reader (single, profile medium), tests (single, profile medium), correctness (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-1, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium); skipped: comments (no doc comments or inline comments added or changed), security (no trust boundary, input handling, secrets, or dependencies touched), reliability (no timeouts, retries, limits, or replaced mechanism in the code changed (only message text)), performance (no code on a hot path changed; only a format string), formats (no hand-written format, schema, or chart values changed), measurements (no diff coverage or mutation tool for this Python repository); failed: none

## Findings without a class

### F1 major: The commit body says the change moves the endpoint and the retry count to the front and fixes a three-line wrap, but the order is unchanged and the new warning still wraps over three or four 80-column rows. (change-description)

`retrylint/messages.py:6-8` · Confidence: high

- Problem: The body is the only statement of what the change is for, and it describes a reordering and a wrap fix that the diff does not make. A reader of `git log` believes the warning was restructured and now fits the terminal; it only lost words. The body also does not quote the new text, which a log search for `endpoint "POST /orders"` no longer matches.
- Evidence:
  - fact: Commit body of 4578588: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first and keep the message short enough to scan in a CI log."
  - fact: Base retrylint/messages.py:6: `f'{file}:{endpoint.line}: endpoint "{endpoint.method} {endpoint.path}" is retried up to {endpoint.retries} '`; head retrylint/messages.py:6: `f"{file}:{endpoint.line}: {endpoint.method} {endpoint.path} is retried up to {endpoint.retries} times, but "`. Both put location, endpoint, retry count, then the reason; the diff drops the word `endpoint` and the quotes, and nothing moves.
  - fact: Ran `python3 -m retrylint client.conf` on `POST /orders 3` in a worktree: the warning is 286 characters at 8587e48 (4 rows at 80 columns) and 228 at 4578588 (3 rows). The golden warnings are 303 -> 245 (post_retry) and 309 -> 251 (patch_retry) characters, 4 rows at both revisions.
  - fact: The other text the diff removes, "such as creating a second resource", and the move from "a retried request" to "a retry", are not mentioned in the body.
  - fact: tests/test_golden.py:20 compares the whole output with tests/golden/*.txt; no test bounds the length of a warning, so no test can show whether the wrap goal is met.
  - inference: A one-line warning that keeps the location, endpoint, count, citation, consequence, and remedy cannot fit in 160 columns, so fitting the stated terminal needs a line break in the message (a format change for CI greps) or a body that claims less.
- Reproducer:

  ```bash
  printf 'POST /orders 3\n' > client.conf
  python3 -m retrylint client.conf | head -1 | awk '{print length($0)}'
  # base 8587e48: 286 (4 rows of 80); head 4578588: 228 (3 rows of 80)
  # both print the endpoint and the count right after "client.conf:1: "
  ```

- Proposed solution: Make the body claim only what the diff does, or make the warning fit the width the body names. For the first, a body such as:
  
  ```text
  Shorten the retry warning
  
  Drop the word "endpoint", the quotes around the method and path, and the
  example "such as creating a second resource" from the warning for a
  retried non-idempotent method. For POST /orders in client.conf the
  warning goes from 286 to 228 characters, four rows to three in an
  80-column terminal.
  
  User-visible: the warning now reads
  
    client.conf:1: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may apply its effect twice. Remove the retry, or send an Idempotency-Key header that the server deduplicates.
  
  where it began `client.conf:1: endpoint "POST /orders" is retried`.
  ```
  
  Quote the text as it stands after the other findings are fixed. For the second, split the warning into a first row that carries the location, endpoint, count, and verdict and indented rows for the reason and the remedy, then state the width in the body and add a test that asserts it.
- Retest: Every claim in the commit body matches the diff: it claims no reordering unless the format string changes the order of endpoint, count, and reason; every row count it states matches `python3 -m retrylint client.conf` on `POST /orders 3` at 80 columns at base and head; and it quotes the warning as the head prints it. Or, if it keeps the 80-column claim, every row of that warning, and of the one for tests/golden/patch_retry.conf (`PATCH /orders/42 2`), is at most 80 characters, and a test asserts the bound. At the head the body says "Put them first" and the warning is one 228-character row.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

### F3 minor: "so a retry may apply its effect twice" makes the retry the owner of the effect, and says twice where the warning has just said the request is retried up to 3 times. (naive-reader)

`retrylint/messages.py:7` · Confidence: high

- Problem: The only antecedent of "its" is now "a retry", so the user reads that one retry takes effect twice. RFC 9110 defines idempotency by the effect of several identical requests, and with 3 retries the server can apply the request 4 times.
- Evidence:
  - fact: Head retrylint/messages.py:7: `so a retry may apply its effect twice. `; base: `and a retried request may apply its effect twice`. The rewrite changed the subject; "twice" was in the base text too.
  - fact: Rendered, tests/golden/post_retry.txt:1: "POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may apply its effect twice."
  - fact: README.md:3-4: the third column is "how many times the client retries a failed request", so 3 retries are up to 4 requests.
- Proposed solution: Rendered for tests/golden/post_retry.conf:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may repeat the request's effect. Remove the retry, or send an Idempotency-Key header that the server deduplicates.
  ```
  
  The warning grows by 5 characters (228 -> 233 for client.conf). Update the two golden files to match.
- Suggestion:

  ```python
          f"{endpoint.method} is not idempotent (RFC 9110, section 9.2.2), so a retry may repeat the request's effect. "
  ```

- Retest: The warning for `POST /orders 3` names the request, not the retry, as what has the effect, and makes no count claim that is false for 3 retries; the warning for `PATCH /orders/42 2` does not claim "twice" either, since the request can apply 3 times.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

### F4 minor, pre-existing: The warning reads "is retried up to 1 times" for one retry, and no golden case has one retry, the smallest count that warns. (correctness)

`retrylint/messages.py:6` · Confidence: high

- Problem: One retry is a common policy value, and it is on the line the change rewrote to make the warning easier to scan.
- Evidence:
  - fact: Ran on `POST /orders 1` at the head: `x.conf:1: POST /orders is retried up to 1 times, but POST is not idempotent ...`; the base prints `retried up to 1 times` too.
  - fact: retrylint/__main__.py:16 warns when `endpoint.retries > 0`; the golden files use 2 (patch_retry.conf), 3 (post_retry.conf), and 0 (silent).
  - fact: With the suggestion applied in a worktree, `POST /orders 1` renders `retried up to 1 time, but` and `PATCH /orders/42 2` still renders `up to 2 times, but`.
- Reproducer:

  ```text
  # tests/golden/one_retry.conf
  POST /orders 1
  # current:  tests/golden/one_retry.conf:1: POST /orders is retried up to 1 times, but ...
  # expected: tests/golden/one_retry.conf:1: POST /orders is retried up to 1 time, but ...
  ```

- Proposed solution: Add a golden case, tests/golden/one_retry.conf with `POST /orders 1`, whose expected first line is:
  
  ```text
  tests/golden/one_retry.conf:1: POST /orders is retried up to 1 time, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may apply its effect twice. Remove the retry, or send an Idempotency-Key header that the server deduplicates.
  ```
- Suggestion:

  ```python
          f"{file}:{endpoint.line}: {endpoint.method} {endpoint.path} is retried up to {endpoint.retries} "
          f"{'time' if endpoint.retries == 1 else 'times'}, but "
  ```

- Retest: A golden case with one retry on POST expects `is retried up to 1 time, but` (or "once"), and fails without the fix; `PATCH /orders/42 1` renders the same wording, and `patch_retry` (2 retries) still expects `up to 2 times`.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: extend_scope
- Follow-up: not filed

### F7 nit: The last literal of the message has an f prefix but no placeholder; drop the prefix. (simplicity)

`retrylint/messages.py:8` · Confidence: high

- Evidence:
  - fact: retrylint/messages.py:8: `f"Remove the retry, or send an Idempotency-Key header that the server deduplicates."` has no `{}` (Ruff F541).
- Suggestion:

  ```python
          "Remove the retry, or send an Idempotency-Key header that the server deduplicates."
  ```

- Retest: retrylint/messages.py has no f-string without a placeholder (`ruff check --select F541 retrylint/messages.py` reports nothing).
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

## Older than this change

### F2 major, pre-existing: The warning offers sending an Idempotency-Key header as a remedy, but the policy file cannot record it, so retrylint still warns and exits 1 after the user does it. (telemetry)

`retrylint/messages.py:8` · Confidence: high

- Problem: A user, or a CI agent, who applies the remedy gets the same warning and the same failed step, and neither the warning nor the README says how to make the check accept the endpoint.
- Evidence:
  - fact: retrylint/__main__.py:16: `if endpoint.retries > 0 and endpoint.method not in IDEMPOTENT`: the check reads only the method and the count.
  - fact: retrylint/policy.py:21: `method, path, retries = line.split()`; ran on `POST /orders 3 Idempotency-Key`: `ValueError: too many values to unpack (expected 3)`.
  - fact: README.md:7 documents only `# method path retries`, with no annotation or suppression.
  - fact: The same remedy is in the base message (8587e48 retrylint/messages.py:9: `Remove the retry, or send an Idempotency-Key header `), so the change carried it over unchanged.
- Reproducer:

  ```bash
  printf 'POST /orders 3\n' > client.conf
  python3 -m retrylint client.conf; echo $?
  # prints: ... or send an Idempotency-Key header that the server deduplicates.
  # exits 1, and no edit to client.conf records that the header is sent:
  printf 'POST /orders 3 Idempotency-Key\n' > client.conf
  python3 -m retrylint client.conf
  # current: ValueError: too many values to unpack (expected 3)
  # expected: each remedy the warning prints has an edit that makes the run exit 0
  ```

- Proposed solution: The follow-up makes every printed remedy pass the check. Either give the policy file a way to declare that an endpoint sends an Idempotency-Key header, skip such endpoints in `lint`, and document it in README.md, with the warning naming that declaration; or print only the remedy the check accepts. For the second, the warning for `POST /orders 3` on line 1 of client.conf reads:
  
  ```text
  client.conf:1: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retry may repeat the request's effect. Set its retry count to 0.
  ```
- Retest: For each remedy the warning prints for `POST /orders 3`, there is a documented edit of the policy file after which `python3 -m retrylint client.conf` exits 0; the same holds for `PATCH /orders/42 2`.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed

### F5 minor, pre-existing: The warning cites RFC 9110, section 9.2.2 as the source of "X is not idempotent" for every method, but that section neither defines PATCH nor says anything about methods retrylint does not know, such as PROPFIND. (correctness)

`retrylint/messages.py:7` · Confidence: medium

- Problem: A user who looks up the citation to judge the warning does not find the method in it. For a method the tool only assumes to be non-idempotent, the warning presents the assumption as a statement of the RFC.
- Evidence:
  - fact: retrylint/__main__.py:7-8: "RFC 9110, section 9.2.2 defines GET, HEAD, OPTIONS, TRACE, PUT, and DELETE as idempotent. RFC 5789 leaves PATCH non-idempotent. A method the RFCs do not list is treated as non-idempotent."
  - fact: Ran on `PATCH /orders/42 2` and `propfind /x 2` at the head: both warnings say `is not idempotent (RFC 9110, section 9.2.2)`; the base message has the same citation.
  - inference: From general knowledge (the RFCs are not available offline): RFC 9110 section 9.2.2 lists PUT, DELETE, and the safe methods as idempotent and does not define PATCH; RFC 5789 section 2 states PATCH is neither safe nor idempotent; RFC 4918 defines PROPFIND as safe and idempotent, so the PROPFIND warning is also a false positive of `IDEMPOTENT`.
- Reproducer:

  ```text
  # client.conf
  PATCH /orders/42 2
  propfind /x 2
  # current: both warnings say "... is not idempotent (RFC 9110, section 9.2.2)"
  # expected: the cited source says what the warning attributes to it
  ```

- Proposed solution: The follow-up states the reason the way the code decides it, one wording for every method rather than a citation per method. Rendered for `PATCH /orders/42 2` on line 2 of client.conf:
  
  ```text
  client.conf:2: PATCH /orders/42 is retried up to 2 times, but RFC 9110 (section 9.2.2) does not list PATCH as idempotent, so a retry may repeat the request's effect. Remove the retry, or send an Idempotency-Key header that the server deduplicates.
  ```
  
  The same issue can decide whether `IDEMPOTENT` should know methods from other RFCs, such as PROPFIND.
- Retest: For `PATCH /orders/42 2` and for `PROPFIND /x 2`, the warning no longer attributes "X is not idempotent" to RFC 9110, section 9.2.2; the warning for `POST /orders 3` may keep citing it.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed

### F6 minor, pre-existing: When a golden warning differs, the failure report hides the difference, since GoldenTest keeps unittest's default maxDiff and the diff of a warning is longer; set `maxDiff = None`. (tests)

`tests/test_golden.py:20` (outside the diff) · Confidence: high

- Problem: A red-build reader sees `[184 chars]` in place of the words that changed and has to rerun locally to find them.
- Evidence:
  - fact: Ran the head goldens against the base code in a worktree: `AssertionError: 'test[23 chars]f:3: POST /orders is retried up to 3 times, bu[184 chars]s)\n' != 'test[23 chars]f:3: endpoint "POST /orders" is retried up to [242 chars]s)\n'` then `Diff is 960 characters long. Set self.maxDiff to None to see it.`
  - fact: tests/test_golden.py does not set `maxDiff`; the file is unchanged since 8587e48.
- Retest: With one word of tests/golden/post_retry.txt changed, the failure of the `post_retry.conf` subtest prints the line diff that shows the word, and not "Set self.maxDiff to None".
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed
