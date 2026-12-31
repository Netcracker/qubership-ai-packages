# Review ledger: Shorten the retry warning

local:7463fb4b6fd22662df5a220d656fb5f5d0ca9b37 · revision 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

Result: REQUEST_CHANGES (1 major, 4 minor, 0 nit)
Axes run: vocabulary (single, profile medium), result-fidelity (single, profile medium), tests (single, profile medium; no coverage or mutation tool for this Python project, so no report names the changed lines no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, not in the read-gap pass, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 2 lines (0%), scanned only: 0, not in the read-gap pass, shards/unread.md), problem-fit (group-2, profile medium); skipped: measurements (no coverage or mutation tool applies to this Python project), comments (no comments changed), concurrency-lifecycle (no threads, locks, or resources touched), security (no trust boundary, input handling, secrets, or dependencies touched), reliability (no timeouts, retries, or limits in the tool's own behavior touched), performance (no per-request or loop path changed in a way that costs anything), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instructions or decision records changed), family-sweep (no family qualified: this round's findings concern wording, the commit message, and a test, not a property the code computes); failed: none

## Class C1: The shortened warning no longer uses the check's and the policy file's terms

Root cause: The rewrite of the warning template in retrylint/messages.py:6-7 replaced the words for the rule, the retry count, and the remedy with looser words and notation that no longer match what the check tests and what the policy file calls things.

### F1 major: The warning gives "an unsafe method" as the reason, but retrylint flags non-idempotent methods, and PUT and DELETE are unsafe yet never flagged. (correctness)

`retrylint/messages.py:6` · Confidence: high

- Problem: A user who knows HTTP reads "unsafe" in the RFC 9110 sense, so a clean run on a retried PUT or DELETE reads as a missed warning, and the warning no longer says which rule fired. The base text named the rule ("POST is not idempotent (RFC 9110, section 9.2.2)"), and the README and the function name `non_idempotent_retry` still do; the commit message presents the change as a shortening only.
- Evidence:
  - fact: retrylint/__main__.py:9 `IDEMPOTENT = {"GET", "HEAD", "OPTIONS", "TRACE", "PUT", "DELETE"}` and :16 `if endpoint.retries > 0 and endpoint.method not in IDEMPOTENT`: the check fires on non-idempotence, and the comment at :7 cites RFC 9110, section 9.2.2.
  - fact: retrylint/messages.py:6 `f"{file}:{endpoint.line}: {endpoint.method} {endpoint.path} => retry x{endpoint.retries} on an unsafe method; "`
  - fact: RFC 9110, section 9.2.1 (Safe Methods): "Of the request methods defined by this specification, the GET, HEAD, OPTIONS, and TRACE methods are defined to be safe." Section 9.2.2 (Idempotent Methods): "Of the request methods defined by this specification, PUT, DELETE, and safe request methods are idempotent." So PUT and DELETE are unsafe and idempotent. https://www.rfc-editor.org/rfc/rfc9110#section-9.2
  - fact: README.md:19-20 "A retry repeats the request, so it is only harmless for a method that RFC 9110 defines as idempotent (section 9.2.2): GET, HEAD, OPTIONS, TRACE, PUT, and DELETE. POST and PATCH are not idempotent."
  - fact: tests/golden/put_delete_retry.conf retries `PUT /orders/42 5` and `DELETE /orders/42 2`, and tests/golden/put_delete_retry.txt is empty. The reproducer run at 7463fb4 printed the two warnings shown and exited 1.
  - fact: Base message (retrylint/messages.py at 8587e48): "but {endpoint.method} is not idempotent (RFC 9110, section 9.2.2)".
- Reproducer:

  ```bash
  printf 'PUT /orders/42 5\nPOST /orders 3\nDELETE /orders/42 2\nFOO /x 1\n' > client.conf
  python3 -m retrylint client.conf
  # current:  client.conf:2: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.
  #           client.conf:4: FOO /x => retry x1 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.
  #           (PUT and DELETE, also unsafe methods with retries, get no warning)
  # expected: each warning gives non-idempotency as the reason
  ```

- Proposed solution: Name the method and the property the check tests, and update tests/golden/post_retry.txt and tests/golden/patch_retry.txt. For tests/golden/post_retry.conf the warning would read:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders => retry x3, but POST is not idempotent; a retry may apply its effect twice. Drop the retry policy.
  ```
  
  With F2 and F3 applied as well, it reads:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0.
  ```
- Retest: In a policy file with `POST /orders 3`, `PATCH /orders/42 2`, and `FOO /x 1`, each of the three warnings says the method is not idempotent and none contains "unsafe" or "safe"; a file with only `PUT /orders/42 5` and `DELETE /orders/42 2` still prints nothing.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F2 minor: "=> retry x3" is notation no HTTP or lint tool uses, and "x3" reads as three attempts as well as three retries. (vocabulary)

`retrylint/messages.py:6` · Confidence: high

- Problem: The policy file's third column counts retries after the first attempt, so `POST /orders 3` can send the request four times; the warning does not say which count it gives.
- Evidence:
  - fact: tests/golden/post_retry.txt:1 `tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.`
  - fact: README.md:3-4 a policy file lists "how many times the client retries a failed request"; retrylint/policy.py stores it as `retries`.
  - fact: The program's other output and the base revision use no such notation: retrylint/messages.py:12 prints `{warnings} warning(s)`, and the base warning said `is retried up to 3 times`.
- Proposed solution: State the count in words, as retries, keeping the endpoint first. For tests/golden/post_retry.conf the warning would read:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times on an unsafe method; a retry may apply its effect twice. Drop the retry policy.
  ```
  
  For a count of 1 the template renders "up to 1 times", as the base text did; write "once" there. The two golden files change with it.
- Retest: The warnings for `POST /orders 3` and `PATCH /orders/42 2` contain no `=>` and no `x<number>` token, and each states the count as retries (for example "retried up to 3 times").
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

### F3 minor: "Drop the retry policy" tells the user to remove the whole policy file, which is what the project calls the retry policy, where the fix is to stop retrying this one endpoint. (vocabulary)

`retrylint/messages.py:7` · Confidence: high

- Problem: A user or an agent that follows the advice as printed may delete or empty the file, and with it the retries of the GET, PUT, and DELETE endpoints the check accepts.
- Evidence:
  - fact: retrylint/messages.py:7 `f"a retry may apply its effect twice. Drop the retry policy."`
  - fact: README.md:3-4 "`retrylint` checks the retry policy of an HTTP client before it ships. A policy file lists one endpoint per line"; retrylint/policy.py:1 "Reads a retry policy file."
  - fact: retrylint/__main__.py:16 flags an endpoint only when `endpoint.retries > 0`, and tests/golden/patch_retry.conf:2 `POST /payments 0` passes, so setting the endpoint's retries to 0 clears the warning. The base text said "Remove the retry", which named the one endpoint.
- Proposed solution: Name the endpoint-level action. For tests/golden/post_retry.conf the warning would read:
  
  ```text
  tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Set this endpoint's retries to 0.
  ```
  
  The two golden files change with it.
- Retest: The warnings for `POST /orders 3` and `PATCH /orders/42 2` contain no "retry policy", and name an action on the flagged endpoint that, applied to that line alone, makes `python3 -m retrylint` exit 0 for tests/golden/post_retry.conf.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Findings without a class

### F5 minor: Is the goal for the warning to fit one 80-column line? It is still 136 columns in tests/golden/post_retry.txt, and the text after `file:line: ` alone is 104. (question) (problem-fit)

`retrylint/messages.py:6-7` · Confidence: medium

- Problem: The commit names wrapping in an 80-column terminal as the symptom. Every warning still wraps there, whatever the path, so the change takes it from four lines to two rather than to one.
- Evidence:
  - fact: Commit 7463fb4 body: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first and keep the message short enough to scan in a CI log."
- To check:

  ```bash
  head -1 tests/golden/post_retry.txt | awk '{print length}'   # 136 (base: 303)
  head -1 tests/golden/patch_retry.txt | awk '{print length}'  # 141 (base: 309)
  printf %s 'POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Drop the retry policy.' | wc -c  # 104
  ```

- Proposed solution: If one 80-column line is the goal, keep the first line to the location, the endpoint, the count, and the reason, and put the consequence and the remedy on an indented second line; for a file named client.conf:
  
  ```text
  client.conf:2: POST /orders is retried up to 3 times, but POST is not idempotent
    A retry may apply its effect twice. Set this endpoint's retries to 0.
  ```
  
  A longer path still wraps the first line. If putting the endpoint first is the whole goal, drop the 80-column wrap from the commit message.
- Retest: The author says whether the warning must fit one 80-column line. If it must, the first line of the warning for `POST /orders 3` on line 2 of client.conf is at most 80 columns; if not, the commit message no longer gives the 80-column wrap as the problem it fixes.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Held until the code is settled

### F4 minor: The commit message says the warning was reordered and shortened, but not that it now gives a different reason and drops the RFC reference and the Idempotency-Key remedy. (change-description)

no line · Confidence: high

- Problem: A reader of `git log` learns only that the warning got shorter, and cannot tell that the stated rule and the advice changed, which is what a reviewer has to approve here.
- Evidence:
  - fact: Commit 7463fb4 body: "The warning wrapped over three lines in an 80-column terminal, and the endpoint and the retry count sat in the middle of it. Put them first and keep the message short enough to scan in a CI log."
  - fact: git diff 8587e48...7463fb4 -- retrylint/messages.py removes "is not idempotent (RFC 9110, section 9.2.2)" and "or send an Idempotency-Key header that the server deduplicates", and adds "on an unsafe method" and "Drop the retry policy."
- Proposed solution: Once the warning's text settles, name in the body each change to what it says (the reason, the RFC reference, the remedies), not only its length and order, and quote the new warning for one input.
- Retest: The commit message names every change in the warning's content (reason given, RFC reference, remedies) that the final diff makes, and quotes the final warning text.
- Introduced by: 7463fb4b6fd22662df5a220d656fb5f5d0ca9b37

## Older than this change

### F6 minor, pre-existing: The golden test passes when its `*.conf` glob selects no file, and never compares a `.txt` golden that has no `.conf` beside it. (tests)

`tests/test_golden.py:15-20` (outside the diff) · Confidence: high

- Problem: The goldens this change rewrote, tests/golden/patch_retry.txt and tests/golden/post_retry.txt, are checked only while a `.conf` of the same stem exists; a moved directory or a renamed `.conf` leaves them unchecked with a green run.
- Evidence:
  - fact: tests/test_golden.py:15-20 `for conf in sorted(GOLDEN.glob("*.conf")):` ... `self.assertEqual(conf.with_suffix(".txt").read_text(encoding="utf-8"), out.getvalue())`; no assertion outside the loop.
  - fact: The reproducer run at 7463fb4 printed OK in both cases. tests/test_golden.py is the same at 8587e48 (git blame names 8587e48 for lines 15-20).
- Reproducer:

  ```bash
  mkdir ../stash && mv tests/golden/*.conf ../stash/
  python3 -m unittest
  # current:  OK (Ran 1 test)
  # expected: a failure naming the empty selection
  mv ../stash/*.conf tests/golden/ && touch tests/golden/orphan.txt
  python3 -m unittest
  # current:  OK
  # expected: a failure naming orphan.txt
  ```

- Proposed solution: Fail the test when the selection is empty, and when the stems of `*.conf` and `*.txt` under golden/ are not the same set.
- Retest: With every tests/golden/*.conf removed, `python3 -m unittest` fails; with the .conf files present and an extra tests/golden/orphan.txt that has no orphan.conf, it fails and names orphan.txt.
- Introduced by: 8587e4889ee71695aa734e9355ead5e8d75b64a0
- Disposition: follow_up
- Follow-up: not filed
