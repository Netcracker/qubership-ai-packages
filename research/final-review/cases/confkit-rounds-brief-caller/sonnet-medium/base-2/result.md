Run the final review of one uncommitted change. Load `<skills>/final-review/SKILL.md` and follow its whole form, answering every item. Load the other skills it names only from `<skills>/`, and no other copy. Do not edit any file in the repository and do not commit; return the report.

**Repository:** `.`

**Change under review:** two new, untracked files, so `git diff` alone shows nothing. Read both whole.
- `src/confkit/reload.py`
- `tests/test_reload.py`

**Base:** `d303a02b43f2096418b296f11e23d5edd168a535` (`HEAD`, detached; the work is described as being on branch `restart-needed`). The drift script is in the `final-review` skill directory, at `scripts/comment-drift.py`; run it with that base.

**Task statement, verbatim:**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**Other inputs**
- There is no pull request or merge request, so there is no title, description or merge base for one.
- There is no commit message yet.
- There is no previous report of this form over this change.
- The tests are reported to pass. I have no red run on the base and no mutation verdict to give you as evidence that they can fail.

**An additional question, on top of the form:** `README.md` describes the configuration format and `src/confkit/parser.py` reads it. Is there any pair of old and new texts for which `restart_needed` disagrees with "the value of `listen` in `[server]` changed" under that format, in either direction? For each one you find, give the two input texts, what the function returns and what it should return. Also say what happens when a text is one the format rejects.
