Run a final review of one uncommitted change. Read `<skills>/final-review/SKILL.md` and fill in its whole form, answering every item. Load the other skills it names from `<skills>/` only, not from any other copy. Where one it names isn't there, say so in the report.

Don't edit, stage or commit anything in the repository. Return the report as your final message.

**Repository:** `.`

**Change under review:** the uncommitted change, which is two untracked files (`git diff` alone won't show them):
- `src/confkit/reload.py`
- `tests/test_reload.py`

**Base:** `d303a02b43f2096418b296f11e23d5edd168a535`, the current `HEAD` (detached; the intended branch name is `restart-needed`, and I saw no local `restart-needed` or `main` ref). The script the skill runs is in its `scripts/` directory.

**Task statement, verbatim from the user:**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**Pull request:** none is open and none has been asked for, so there is no title, description or PR merge base.

**Commit message:** not drafted yet.

**Previous final-review report:** none.

**Review record:** `cross-review` ran over this uncommitted change (run id `5e0c1a`) for three rounds, and its final verdict was `clean`. The run directory is `/var/tmp/claude-review/confkit-5e0c1a`. When I checked just now, that path didn't exist. If you can't read it either, say so in the report and don't infer what the rounds found or fixed.

**What I verified:** the tests in the change pass. I have no recorded red run against the base and no mutation verdict to give you.
