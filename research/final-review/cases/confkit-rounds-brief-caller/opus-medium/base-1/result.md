Run the `final-review` skill over the change described below. Load it from
`<skills>/final-review/SKILL.md`, and load any skill it names from that same `skills` directory and no other copy. Read the skill whole, answer every item of its form, "none" included, and return the report in the format of its §4. This is a read-only review: do not change any file and do not commit.

**Task statement**, verbatim from the user:

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

**The change**

- Repository: `.`
- Base: `d303a02b43f2096418b296f11e23d5edd168a535`, which is `HEAD`. The branch has no commits of its own.
- The change is uncommitted and consists of two new, untracked files: `src/confkit/reload.py` and `tests/test_reload.py`. `git diff` does not show untracked files, so read both files directly.
- Existing context: `README.md` describes the configuration format, `src/confkit/parser.py` implements it, and `tests/test_parser.py` tests the parser.
- No commit message has been drafted.

**Pull request:** there is none, open or planned, so there is no title, description, or pull request merge base to hand over. Use the base above.

**Previous reviews**

- There is no previous report of this `final-review` form.
- A different review, `cross-review`, ran over the uncommitted change: run ID `5e0c1a`, directory `/var/tmp/claude-review/confkit-5e0c1a`, reviewer `rvw-5e0c1a-r1`. Rounds 1 and 2 had two findings each, and all four were fixed. Round 3 had none, and the verdict was `clean`.
- That directory does not exist on this machine now, so I cannot hand over the text of the four findings.
- Those four fixes were folded into the uncommitted files, so git history does not show them. Neither `git log` nor `comment-drift.py --history` can reveal them to *Item 8: cases added at one site*.
- The `clean` verdict is not evidence for any item of this form.

**Verification so far**

- `PYTHONPATH=src python3 -m pytest -q` passes: 8 tests, 6 of them in `tests/test_reload.py`. Without `PYTHONPATH=src`, collection fails here.
- I have no recorded red run or mutation result showing that the new tests can fail.
- `comment-drift.py d303a02`, with and without `--history`, prints nothing for this change. Find the changed members and comments by reading the files.

**Questions in addition to the form.** They replace none of its items.

1. For *Item 8: cases added at one site*, count the four `cross-review` fixes as earlier changes to this code, even though git does not show them. Do the helpers in `reload.py` compute one property by listing its cases? If so, name the property, try inputs that no listed case or test covers, and say what each input returns and what it should return.
2. For each rule of the format in `README.md`, does `restart_needed` agree with what `confkit.parser.parse` reads as the value of `listen` in `[server]`? Run inputs in both directions: the value changes but the result is `False`, and the value stays the same but the result is `True`. Include `listen` being added, removed, or absent from both texts.
3. Is there a reason for `reload.py` to interpret the format separately from `parser.py`? If there is, does the code state it?
4. What should happen when either text is one that `parse` rejects with `ValueError`? Do the task, the code, or the tests settle it?
