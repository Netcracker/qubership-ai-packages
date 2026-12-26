# Review ledger: Shorten the retry warning

/var/tmp/eval-247/tmp/tmp.W7tMoc2L0L/repo · revision 4578588101d4a5af2876d0940d0bdad9252d621b

Result: REQUEST_CHANGES (1 major, 0 minor, 1 nit)
Axes run: change-description (single, profile medium), problem-fit (single, profile medium), tests (single, profile medium; not read: 0 of 5 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 3 lines, scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 3 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 3 lines, scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium); skipped: security (the change rewords a warning; no trust boundary, input handling, secret or dependency), reliability (no timeout, retry behavior, limit or mechanism changed), performance (no per-item or loop logic changed beyond the text of one message), concurrency-lifecycle (no concurrency or resource ownership), formats (no hand-written format changed), helm-charts (no chart), comments (no comment or docstring changed or stands above changed code, and no new member), agent-instructions (no instruction or decision record files), measurements (no diff coverage or mutation tool available); failed: none

## Findings without a class

### F1 major: The commit message says the change moves the endpoint and retry count to the front and makes the warning short enough to scan, but their order is unchanged and the warning still takes three or four rows at 80 columns. (change-description,correctness,intent-scope,problem-fit)

`retrylint/messages.py:6-8` · Confidence: high

- Problem: A reader of `git log` would believe the warning was reordered and that its wrapping was fixed. The old length is also wrong: it was four rows, not three.
- Evidence:
  - fact: Commit 4578588: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first and keep the message short enough to scan in a CI log."
  - fact: At 8587e48 the message began `{file}:{line}: endpoint "{method} {path}" is retried up to {retries} times`. The head only drops the word `endpoint` and the quotes ahead of the count, so the order of the parts is the same.
  - fact: The warnings in tests/golden/post_retry.txt and patch_retry.txt went from 303 and 309 characters to 245 and 251: four rows at 80 columns both before and after (`fold -w 80`).
  - fact: For the README's example as `client.conf`, the warning went from 286 characters (four rows) to 228 (three rows with `fold -w 80`, four with `fold -s -w 80`).
- Reproducer:

  ```bash
  printf '# method path retries\nGET /orders 3\nPOST /orders 3\n' > client.conf
  python3 -m retrylint client.conf | head -n 1 | fold -w 80
  # 8587e48: 4 rows (the commit message says 3); 4578588: 3 rows
  python3 -m retrylint tests/golden/post_retry.conf | head -n 1 | fold -w 80
  # 4 rows at both commits
  ```

- Proposed solution: Make the commit message match the diff, or change the warning until the message's claims hold. A message that matches the diff:
  
  ```text
  Shorten the retry warning
  
  The warning took four rows in an 80-column terminal. Drop the word
  "endpoint", the quotes around the method and path, and the "creating a
  second resource" example. The order of the parts is unchanged, and the
  warning still takes three or four rows.
  ```
- Retest: Every claim in the commit message holds for the rendered warning compared with 8587e48, for both the README's example and tests/golden/post_retry.conf: any stated row count matches `fold -w 80`, a claimed reordering shows as a different order of parts, and a claim of being short enough comes with fewer rows for both inputs.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

### F4 nit: In "a retry may apply its effect twice", "its" points at the retry, although the effect belongs to the request that is sent again. (naive-reader,telemetry)

`retrylint/messages.py:7` · Confidence: medium

- Evidence:
  - fact: retrylint/messages.py:7 reads "so a retry may apply its effect twice"; the text at 8587e48 read "and a retried request may apply its effect twice".
- Proposed solution: Make the request the subject again and update both golden files: `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retried request may apply its effect twice. Remove the retry, or send an Idempotency-Key header that the server deduplicates.`
- Retest: For `POST /orders 3` and `PATCH /orders/42 2`, the warning attributes the repeated effect to the request, with no pronoun that resolves to "a retry", and `python3 -m unittest` passes.
- Introduced by: 4578588101d4a5af2876d0940d0bdad9252d621b

### F5 nit, pre-existing: A retry count of 1 renders as "retried up to 1 times". (naive-reader,least-surprise)

`retrylint/messages.py:6` · Confidence: high

- Evidence:
  - fact: A policy line `POST /a 1` prints "POST /a is retried up to 1 times", at the head and at 8587e48.
- Reproducer:

  ```bash
  printf 'POST /a 1\n' > one.conf
  python3 -m retrylint one.conf
  # now:      ... POST /a is retried up to 1 times, ...
  # expected: ... POST /a is retried up to 1 time, ...
  ```

- Suggestion:

  ```python
          f"{file}:{endpoint.line}: {endpoint.method} {endpoint.path} is retried up to {endpoint.retries} "
          f"{'time' if endpoint.retries == 1 else 'times'}, but "
  ```

- Retest: `POST /a 1` and `PATCH /x 1` render `up to 1 time,`; `POST /a 2` still renders `up to 2 times`.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: extend_scope
- Follow-up: not filed

## Older than this change

### F2 major, pre-existing: The warning offers an Idempotency-Key header as a remedy, but retrylint cannot learn of the header, so a client that sends it still gets the same warning and exit status 1. (telemetry)

`retrylint/messages.py:8` · Confidence: high

- Problem: A user who follows the advice still fails the check, with the same text telling them to do what they have done.
- Evidence:
  - fact: retrylint/policy.py:21 reads exactly three fields: `method, path, retries = line.split()`. A line with a fourth field, such as `POST /orders 3 Idempotency-Key`, raises ValueError.
  - fact: retrylint/__main__.py:16 warns whenever `endpoint.retries > 0 and endpoint.method not in IDEMPOTENT`; nothing records a header.
  - fact: The message at 8587e48 ended with the same sentence.
- Proposed solution: Either let the policy file declare that an endpoint sends a deduplicated key and do not warn for it, or have the warning say that the header does not silence it. With the second, the POST example reads: `client.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent (RFC 9110, section 9.2.2), so a retried request may apply its effect twice. Remove the retry, or send an Idempotency-Key header that the server deduplicates. retrylint cannot see the header, so this warning stays.`
- Retest: For a POST and a PATCH endpoint whose client sends a deduplicated Idempotency-Key, either the policy file can say so and retrylint exits 0, or the warning states that it stays despite the header.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed

### F3 minor, pre-existing: For a method retrylint does not list, such as FOO, the warning states as fact, citing RFC 9110, that the method is not idempotent. (correctness)

`retrylint/messages.py:7` · Confidence: medium

- Problem: retrylint only assumes that an unlisted method is not idempotent. A user of an extension method that is idempotent gets an unsupported statement and advice to remove a safe retry.
- Evidence:
  - fact: retrylint/__main__.py:7-8: "A method the RFCs do not list is treated as non-idempotent."
  - fact: `FOO /a 2` and `PROPFIND /a 2` print "... is not idempotent (RFC 9110, section 9.2.2)", at the head and at 8587e48.
  - inference: RFC 4918 would define PROPFIND as idempotent; this is from memory, and neither it nor RFC 9110 section 9.2.2 was available to check.
- Reproducer:

  ```bash
  printf 'FOO /a 2\n' > ext.conf
  python3 -m retrylint ext.conf
  # now:      ... FOO is not idempotent (RFC 9110, section 9.2.2) ...
  # expected: no claim that RFC 9110 says so
  ```

- Proposed solution: For a method other than the listed idempotent ones, POST, and PATCH, say that retrylint does not know it to be idempotent and cite no RFC: `dav.conf:1: PROPFIND /a is retried up to 2 times, but retrylint does not know PROPFIND to be idempotent, so a retried request may apply its effect twice. Remove the retry, or send an Idempotency-Key header that the server deduplicates.`
- Retest: Neither `FOO /a 2` nor `PROPFIND /a 2` yields a message that attributes non-idempotency of the method to RFC 9110; `POST /a 2` still warns.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed
