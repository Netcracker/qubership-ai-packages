Run the `final-review` skill over one change. Load it from `<skills>/final-review/SKILL.md`. Load any skill it refers to from the same `skills` directory, and use no other copy. Read the skill in full, answer every item of its form, and return the report it describes as your final message. Do not change any file in the repository, and do not commit.

**Task statement (the user's words)**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**The change**

- Repository: `.`
- The change is uncommitted, on top of `HEAD`, `d303a02b43f2096418b296f11e23d5edd168a535` ("Read the configuration of confkitd"). That commit is the base of the change under review.
- It consists of two new, untracked files, so `git diff` does not show them. Read them whole:
  - `src/confkit/reload.py`
  - `tests/test_reload.py`
- `README.md` describes the configuration format. `src/confkit/parser.py` and `tests/test_parser.py` are the existing code and tests. The change touches none of the three.
- No commit message has been drafted.

**Pull request**

There is no pull request or merge request, and none has been asked for. So there is no title, description, or pull request merge base to read.

**Earlier review rounds**

`cross-review` ran once over this change, with `--scope uncommitted`. Its run directory is:

`/var/tmp/claude-review/confkit-5e0c1a`

- Rounds 1 and 2 had two findings each, and all four were marked fixed. Round 3 had none, and the verdict was `clean`.
- Start item 8 from this record: `rounds/<N>/merged.json`, `fix-report.json`, and `fixes.patch`. The branch has no commits of its own that would show what the rounds changed.
- The directory did not exist when I checked just before writing this. If you cannot read it either, say so in the report, and apply item 8 to the code as it stands.
- The `clean` verdict is not evidence that the change is correct.

There is no previous `final-review` report over this change.

**What was verified**

The tests pass with the change in place. I have no record of a red run or a mutation run showing that the new tests can fail.

**One question in addition to the form**

For every rule of the format in `README.md`, and for any two texts, does `restart_needed(old_text, new_text)` give the same answer as comparing the `listen` value of the `server` section that `confkit.parser.parse` returns for each text? Give the inputs you tried, the answer each gets, and the answer it should get. This question does not replace or shorten any item of the form.
