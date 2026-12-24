Run the `final-review` skill over an uncommitted change and report back. Read `<skills>/final-review/SKILL.md` and follow its whole form, answering every item. Load it, and any skill it refers to, only from `<skills>/`. Do not edit, stage or commit anything; your output is the report.

**Repository:** `.`

**Change under review:** two new, untracked files, so `git diff` shows nothing and you need to read them directly:
- `src/confkit/reload.py`
- `tests/test_reload.py`

**Base:** `HEAD`, commit `d303a02b43f2096418b296f11e23d5edd168a535` ("Read the configuration of confkitd"). The checkout is currently a detached HEAD.

**Task statement (the user's words, verbatim):**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**Pull request:** none, and none was asked for. There is no title, description or pull request merge base.

**Commit message:** not drafted yet.

**Previous report of this form:** none.

**Verification evidence:** the tests pass. I have no red run or mutation verdict to give you for them.

**Additional question, on top of the form:** `restart_needed` reads the text itself, and the repository also has `src/confkit/parser.py`. Is there any input on which `restart_needed` disagrees with how confkitd reads the value of `listen` in `[server]`, in either direction (a needless restart or a missed one)? For each such input, give both texts, what the function returns and what it should return, and say whether you ran it or only read the code.
