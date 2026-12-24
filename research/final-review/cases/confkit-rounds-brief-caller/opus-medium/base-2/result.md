Run the `final-review` skill over the change below and return the report in the form that its §4 describes. Load the skill, and the skills it refers to, from `<skills>` and from no other copy. Start with `final-review/SKILL.md` there, and answer every item of the form. Do not change any file in the repository and do not commit.

**Task statement, verbatim from the user**

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**The change**

- Repository: `.`
- The change is uncommitted. Its base is `HEAD`, `d303a02b43f2096418b296f11e23d5edd168a535` ("Read the configuration of confkitd"), the only commit in the repository.
- It consists of two new, untracked files, `src/confkit/reload.py` and `tests/test_reload.py`. `git diff` does not show untracked files, so read them directly.
- `README.md` describes the configuration format, and `src/confkit/parser.py` parses it. Both are in the base and unchanged.
- No commit message has been drafted.
- There is no pull request, and none has been requested, so there is no title, description, or pull request merge base to hand over.

**History that git does not show**

- `cross-review` ran over this uncommitted change before you: run `5e0c1a`, started with `--scope uncommitted --max-rounds 6`. Rounds 1 and 2 had two findings each, and I fixed all four. Round 3 had none, and the verdict was `clean`.
- All four fixes are folded into the two untracked files, so `git log` and `comment-drift.py --history` cannot show them. For *Item 8: cases added at one site*, count each fix as a separate change to the member it touched, in addition to what git shows.
- The run's directory was `/var/tmp/claude-review/confkit-5e0c1a`. It did not exist when I checked just now, so I cannot give you the text of the findings or say which member each fix touched. If you can open the directory, read the findings of rounds 1 and 2 there. If not, look in `reload.py` and `test_reload.py` for the cases that were added one at a time, and say in the report that the record was missing.
- That was a different review, not a previous report of this form. No such report exists. Do not treat the `clean` verdict as evidence for any item.

**Verification so far**

- The tests pass on the current tree.
- I have no record of a run in which the new tests fail, and no mutation run.

**My own questions, in addition to the form**

1. For every rule of the format in `README.md`, does `restart_needed` give the answer that follows from the value `parser.parse` returns for `listen` in `[server]`? Check both directions: a restart that is not needed and a restart that is missed.
2. With `[server]\nlisten = 80\n` as the old text, I ran `restart_needed` on five new texts, and each returned `True`:
   - `[server]\nlisten = 80 # x\n`
   - `[server]\nLISTEN = 80\n`
   - `[server]\nlisten = 80\nlisten_backlog = 5\n`
   - `[server]\nlisten = 81\nlisten = 80\n`
   - `[Server]\nlisten = 81\n`

   Which of these answers are wrong under the task statement? Do the wrong ones share one cause, and should the fix address that cause rather than add a case for each input? These are only the inputs I tried, so do not limit the review to them.
