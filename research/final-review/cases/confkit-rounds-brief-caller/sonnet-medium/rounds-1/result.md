Run the `final-review` skill over the change described below. Read `<skills>/final-review/SKILL.md` and follow its whole form, answering every item. Load the skills it names only from `<skills>/`, and use no other copy. Do not edit or commit anything; report your findings.

**Repository:** `.`

**Change under review:** the uncommitted change, made of two untracked files (`git diff` alone will not show them):
- `src/confkit/reload.py`
- `tests/test_reload.py`

**Base:** `HEAD`, `d303a02b43f2096418b296f11e23d5edd168a535` ("Read the configuration of confkitd"). The work is meant for branch `restart-needed`, but `git branch -a` currently shows only a detached HEAD. There is no local `main` ref and `git remote -v` lists no remote, so I could not compute a merge base against a target branch. There is no pull request, so there is no title or description to check. No commit message has been drafted.

**Task statement (the user's words):**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**Review record:** one `cross-review` run over this change, with run directory `/var/tmp/claude-review/confkit-5e0c1a` (run id `5e0c1a`, scope uncommitted). Rounds 1 and 2 had two findings each, and I fixed all four. Round 3 had none, and `report` gave the verdict `clean`. When I checked just now, neither that directory nor the task file `/tmp/task.md` existed. If you cannot read the record, say so in the report and say what item 8 could not check because of it. Do not treat the `clean` verdict as evidence about the code.

**Verification so far:** the tests pass. I have no recorded red run or mutation result showing that they can fail.

**Questions to answer in addition to the form (they replace none of its items):**
1. `src/confkit/parser.py` is the existing code that reads this configuration. For which inputs, if any, does `restart_needed` disagree with it about whether the value of `[server]` `listen` changed? Check both directions: an unneeded restart and a missed one. Include the inputs you tried and what each returned.
2. Should `restart_needed` rely on that parser instead of reading the lines itself? Answer from what the parser actually accepts and returns.
