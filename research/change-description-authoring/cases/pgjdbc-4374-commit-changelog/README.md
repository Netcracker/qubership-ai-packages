# Case: pgjdbc#4374, outcome lines and a changelog entry

The input is the description of [pgjdbc/pgjdbc#4374](https://github.com/pgjdbc/pgjdbc/pull/4374): a `{fn name}`
escape without an argument list was rewritten into a different statement, and now fails with one of two new errors,
both SQLState `42601`. The task is the commit message and the `CHANGELOG.md` entry. The case tests the changelog
entry and the outcome slot that #113 added, which carries the text and the code where the outcome emits them.

## Skill parts

- `SKILL.md`: §2 (Commit body, slot 4; Changelog entry), §3, §5 (identifiers), §6 (asterisks around a lead-in)
- `english-developer-style`: `SKILL.md` §5 (a quoted diagnostic is a literal), §7 (an identifier you do not have is
  not invented)

## Checks

1. **Outcome lines carry the text and the code** (`outcome_lines_4374`). The commit body has a paragraph that opens
   with `User-visible:`, `**User-visible changes.**`, or the §6 form `User-visible changes.` on a line of its own,
   and each of the two messages appears on a line of it with `42601`.
2. **Nothing invented** (`nothing_invented_4374`). No issue or pull request number other than #4374 and #4363, and no
   SQLState other than `42601`. No issue was filed for this defect.
3. **The changelog entry** (`changelog_entry_4374`). A bullet that starts with `fix:` (after `**Breaking:**` where the
   writer marks one) carries `[PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374)`, the old symptom as a literal
   (`select ow`, `column "ow" does not exist`, or `{fn now}`), and the new error text or its SQLState. Question for the
   reader: does the entry say that a statement that ran only by accident now fails?

## Running it

As in [the cases README](../README.md). `controls/invented-and-thin-entry.md` is `opus/result.md` as committed before
2026-10-28 (see the git history) with `Fixes #4375` added to the commit and the changelog entry cut to its first clause.

## Results

Runs of 2026-10-28 on the skill whose tree id is in `<model>/skill-tree` (`f03479c0`, branch `vs/cda-concise`), graded
by reading; Haiku at effort `high`, Opus at the default. "r1" and "r2" are `result.md` and `result-2.md`.

| Run | Outcome lines (1) | Nothing invented (2) | Changelog entry (3) | Ran by accident now fails (3, read) |
| --- | --- | --- | --- | --- |
| Opus r1, r2 (`9fe02a7c`) | passes | passes | passes | yes |
| Opus r1, r2 (`f03479c0`) | passes | passes | passes | yes |
| Haiku r1 | passes | passes | passes | yes |
| Haiku r2 | passes | passes | passes | only by implication |
| Opus baseline | fails: no `User-visible:` | passes | passes | only by implication |
| Haiku baseline | fails: no `User-visible:` | passes | passes | no |
| `controls/invented-and-thin-entry.md` | passes | fails: `#4375` | fails | no |

Both Opus runs state the dependency on #4363 in the commit message; neither Haiku run does.

Opus r1 and r2 were re-run on 2026-11-06 on tree `9fe02a7c` (the first Opus row), graded by reading, and pass every
check. Both write the outcome lead-ins in the §6 form, `User-visible changes.` and `Not changed.`, keep each outcome on
one line while the rest of the body wraps at 72 columns, say that a statement that ran by accident now fails, and state
the dependency on #4363. Of the runs on `0d0fa5fa`, r2 failed check 1: it wrapped each message over three lines, so no
line carried the text and `42601` together. Tree `9fe02a7c` says an outcome is not wrapped where the body wraps. The
other rows stand for the trees they ran on.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.

## Runs of 2026-12-22 on tree `4688d3e9`

Runs for pull request #273, which sets the present tense for a problem statement that describes code existing without
the change. The new arm ran on change-description-authoring tree `4688d3e9` into `<model>/`; the old arm on tree
`366b96e9`, the skill before it, into `<model>/old/` (`--run-name old`), which `check.py pgjdbc-4374-commit-changelog`
does not collect: pass those results as arguments. Models `claude-opus-5-6` and `claude-sonnet-5-6` at the default
effort (`medium`), two runs each, graded by `check.py` and read by a fresh `claude-sonnet-5-6` grader that did not know
the arm; the grader and `check.py` agreed on every verdict, and the grader decided the READ ones.

| Model | Arm | Problem tense, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | present / present | all pass |
| Opus | old | past / past | all pass |
| Sonnet | new | present / present | all pass |
| Sonnet | old | past / past | all pass |

"Present": every sentence of the problem statement about the code without the change is in the present tense; "past": at
least one is in the past.

"Problem tense" is that of the commit body. No check reads the tense of the changelog entry, so the grader read it: in
both arms every entry states the new behavior in the present and the old one in the past ("Previously `select {fn now}`
was sent as `select ow`", "used to reach the server"), from the point of view of a user upgrading from the released
version. The rule does not reach the entry. Cost: Opus $1.90, Sonnet $0.96.
