Run the `final-review` skill over one uncommitted change and return its report. Load it from `<skills>/final-review/SKILL.md`. Load any other skill it calls for from that same `skills` directory, and no other copy. Read the whole skill and answer every item of its form, "none" included. This is a review only: do not change any file in the repository and do not commit.

**Task statement (the user's words, verbatim)**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**The change**

- Repository: `.`
- Work branch: `restart-needed`. The checkout currently reports a detached HEAD.
- Base: `d303a02b43f2096418b296f11e23d5edd168a535` ("Read the configuration of confkitd"), which is the current HEAD. It is the only commit, and there is no local `main` ref.
- The change under review is uncommitted and consists of two new, untracked files:
  - `src/confkit/reload.py`
  - `tests/test_reload.py`
- `git diff` does not show untracked files, so read both files in full. Existing code is in `src/confkit/parser.py`, `src/confkit/__init__.py`, `tests/test_parser.py`, and `README.md`.

**Pull request**

There is none, and the user has not asked for one. So there is no title, description, or pull request merge base to check. No commit message has been drafted yet either.

**Record of earlier review rounds**

- `cross-review` ran once over this change itself, with scope `uncommitted` and run id `5e0c1a`. Its run directory is `/var/tmp/claude-review/confkit-5e0c1a`.
- Rounds 1 and 2 had two findings each, and all four were fixed. Round 3 had none, and `report` gave the verdict `clean`.
- Read `rounds/<N>/merged.json`, `rounds/<N>/fix-report.json`, and, from round 2 on, `rounds/<N>/fixes.patch` for *Item 8: cases added at one site*. What the writer says there about a fix is a claim to check against the code.
- The directory was not on disk when I last looked. If you cannot read it either, say so in the report, and answer item 8 from the code and the tests as far as they allow.
- The `clean` verdict does not answer any item of your form.

**Previous report of this form**

None. This is the first `final-review` pass over the change.

**What the writer has verified**

The tests pass on the current tree. I have no record of a red run or a mutation verdict showing that the tests can fail.

**Report**

Use the format of the skill's section 4: one section per item, then the index of findings, each labelled substantive or taste. Give the file and line, the evidence, and the change requested for each finding. For a substantive finding, also say what goes wrong if it is declined. End by naming any check you could not do. I will act on the substantive findings before committing.
