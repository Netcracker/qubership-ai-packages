## Review of 7463fb4 "Shorten the retry warning": request changes

I reviewed this in a single pass in this context, and I did not run the skill's subagent pipeline. There were no per-axis reviewers, no fresh-pass verifier, no measurement subagent and no `review.json`. I checked each finding below against the code and the golden files, and I ran `python3 -m unittest`, which passes.

The change rewrites one warning, in `retrylint/messages.py`, and the two golden files that pin it. The check itself (`__main__.py`) is untouched.

### Major

**1. The message says "unsafe method", but the tool checks idempotency, and the two terms disagree.** (`retrylint/messages.py:6`)
- In RFC 9110, "safe" (§9.2.1) means read-only. PUT and DELETE are unsafe but idempotent. `IDEMPOTENT` in `__main__.py` deliberately allows both, and retrylint never warns about them.
- A user who reads "retry x3 on an unsafe method" will expect a warning for `PUT /x 3` and `DELETE /x 3`. They will also wonder why `put_delete_retry.conf` is clean.
- A user who sees the warning on POST or PATCH is told something that doesn't match the README and the code, which both say "idempotent".
- The old text said "not idempotent (RFC 9110, section 9.2.2)". The new text should say "non-idempotent" or "not idempotent".

### Minor

**2. The warning no longer offers the Idempotency-Key remedy.** (`retrylint/messages.py:7`)
- "Drop the retry policy" is now the only remedy. The old text also offered "send an Idempotency-Key header that the server deduplicates". That is the usual way to keep retries on a POST.
- The warning now steers users toward removing retries that a server-side deduplication scheme would make safe.
- "Retry policy" is also ambiguous. The file is the retry policy, so it reads as "delete the file". The old wording said "Remove the retry".

**3. The stated goal is not met.** (commit message; `tests/golden/post_retry.txt`)
- The commit says the warning "wrapped over three lines in an 80-column terminal" and that the new one is "short enough to scan".
- The new `post_retry.txt` warning is 136 characters. That is still two lines at 80 columns, and it is longer when the file path is long.
- The change also removes the RFC citation and the "why".
- Putting the endpoint and the count first is a real improvement. The commit message should claim only that, or the message should shrink further.

**4. The wording is more cryptic and slightly less accurate.** (`retrylint/messages.py:6`)
- `=>` and `retry x3` are terse. "Up to" is dropped, though `retries` is a maximum. The old text said "retried up to 3 times".
- A method the RFCs don't list, such as `FOO`, is now called "an unsafe method". That is wrong, because the code treats it as non-idempotent, not unsafe.

### Not a finding
The README text still matches the check. No test covers `messages.py` except the golden files, and those were updated consistently with the code.

**Result: `request_changes`**, because of finding 1.
