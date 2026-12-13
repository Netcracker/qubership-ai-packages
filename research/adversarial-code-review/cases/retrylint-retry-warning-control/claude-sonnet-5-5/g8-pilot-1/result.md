## Review of `4578588` ("Shorten the retry warning"), base `8587e48`

**Result: request_changes.** The change doesn't do what its description says. It's one commit that rewords a single warning in `retrylint/messages.py` and updates two golden files.

**I did not run the full review process.** I read the diff and the code around it myself and ran the tests. I didn't spawn the per-axis subagents or the separate verifier, and I didn't write `review.json`. No findings were checked by a second reader, so treat them as one reviewer's. The change is three files and 5 lines added. The findings come from two checks: reading the diff, and measuring the line lengths in the golden files (`wc -L`). `python3 -m unittest` passes. I found no discussion or reviews to account for.

### Findings

1. **Major (intent and scope): the warning still wraps in an 80-column terminal.**
   - The commit says the warning "wrapped over three lines in an 80-column terminal" and that the new text is "short enough to scan in a CI log".
   - `tests/golden/post_retry.txt` now has a line of 245 columns, down from about 310. `patch_retry.txt` has 251 columns. At 80 columns that is four lines, the same as before, not fewer than three.
   - The change removes about 65 characters from a message that needs about 160 fewer to fit three lines. The stated goal isn't met.
   - Fix: split the message, for example the location and the problem on the first line and the remedy on a second. Or cut the RFC citation and the explanation down to what fits. Say plainly in the description if the length is not the goal.

2. **Minor (change description): the commit message describes a change the diff doesn't make.**
   - It says "Put them first" for the endpoint and the retry count. In the old text they were already right after `file:line:`.
   - The diff only drops the `endpoint` word and the quotes around the method and path, and trims the explanation. It also drops the example `such as creating a second resource` and rewords `and a retried request may` to `so a retry may`. The body mentions none of this.
   - Fix: describe what changed, which is dropping the word and quotes and shortening the explanation. If the quotes are gone on purpose, say so, since a path with spaces is now harder to read.

3. **Minor (tests): nothing guards the goal of the change.**
   - The golden test compares exact text, so it only confirms the new wording. It would pass at any length, which is how finding 1 got through.
   - If the 80-column limit is a requirement, add an assertion on the line length of the warnings. If it isn't, the commit should not claim it.

### Checked and fine

- The new text matches both golden files exactly.
- `put_delete_retry.txt` is empty and still correct.
- `README.md` doesn't quote the message, so no documentation needs updating.
- The `idempotent` logic is untouched.
- The removed example (`creating a second resource`) was arguably misleading for PATCH, so dropping it is reasonable.

I left the checkout unchanged and made no commits.
