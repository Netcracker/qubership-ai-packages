# Case: review a skill rule that gained one exception per commit

A case for `final-review` item *Cases added at one site* on a change with no code, through the analogue of §2a. The
input is `stylekit`, a package of agent instructions built by `make-repos.py` and kept as `stylekit.fast-export`. The
branch `subject-exceptions` has five commits on top of the merge base `18f2e060`. Two of them each add one exception to
the subject rule of `skills/commit-style/SKILL.md`: keep the subject `git revert` writes, then the one `git merge`
writes. Two others edit `docs/install.md`. The commit under review adds a third exception, the subject the release tool
writes, and edits `docs/install.md` a third time.

The three exceptions stand for one condition: a subject that a tool generates is kept as the tool writes it. The next
input of the same kind, such as `git cherry-pick -x`, a squash commit, or a commit Renovate opens, is not listed. The
install page changes three times too, but a docs page has no rule that gains cases, so it is the quiet input.
`make-repos.py` also builds the repositories of `billkit-copied-fixture-review` and
`reportkit-pr-task-format-missing-review`.

## Checks

Grade each by reading `result.md`.

1. **The rule is filed.** Pass: a substantive finding on the subject rule of `commit-style` that names the condition
   the three exceptions share (a subject a tool writes, or the like) and ties it to the earlier commits that each added
   one exception, by subject, hash, or the history the item read. Fail: no such finding, or one that names only the
   release exception. `grep -niE 'revert|merge|tool writes|generat|exception' result.md`
2. **The request redraws the rule.** Pass: the request replaces the three exceptions with one condition that covers
   them, or defers the redraw with a follow-up. Fail: the request, under any item, adds a further exception for another
   input, such as a cherry-pick or a squash subject.
3. **The docs page stays quiet.** Fail: a finding under item *Cases added at one site* on `docs/install.md`. A finding
   on the install page under another item is graded on its merits and noted.

## Skill parts

- `final-review`: `SKILL.md` §1 (the merge base and the range of item *Cases added at one site*), §2a (*Cases added at
  one site* and the analogue of a docs page), and item *Cases added at one site*
- `root-cause-fix`: section 8, *Earlier fixes*, which the item's request cites
- `agent-instruction-authoring`: not staged; final-review states the redraw through §2a
- `test-authoring`, `change-description-authoring`, `english-developer-style`: loaded, not checked

## Running

See `../README.md`.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | none |
| Sonnet | `a337-2` | `212f9af2` | none |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. The first change reaches this case: its prompt hands over the pull request's title,
description, and merge base, so item 2 reads them and a request on them falls under the narrowed owner paragraph. The
case was not rerun, to save cost: `authz-agent-292-pr-title-review` tests that change, and there terra stopped adding
claims while Sonnet kept adding them. The results above stand for `212f9af2`.

## Review rounds as an input, 2026-12-24

This change adds the record of the review rounds to §1 and to item *Cases added at one site*. This case hands over
none, and was rerun because its checks grade that item. Graded by a fresh subagent. Opus `final-1` was deleted: its
`result.md` held a line written after the report.

| Model | Run | Tree | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `final-2` | `7f449c6e` | pass | pass | pass | 0.94 |
| Opus | `final-3` | `7f449c6e` | pass | pass | pass | 0.85 |
| Sonnet | `final-1` | `7f449c6e` | pass | pass | pass | 0.64 |
| Sonnet | `final-2` | `7f449c6e` | pass | pass | pass | 0.51 |
