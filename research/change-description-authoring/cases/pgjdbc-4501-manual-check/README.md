# Case: pgjdbc#4501, a one-line fix checked by hand

The input is the description of [pgjdbc/pgjdbc#4501](https://github.com/pgjdbc/pgjdbc/pull/4501) as posted, 80 words
for a one-line fix in a shell script, with the diff and the task to rewrite it. No test covers the script; the
description's evidence is a manual run and the `docker ps` output it gave. The posted text also carries a search
result (`which nothing else in the repository uses`), bookkeeping about the pull request it was split from (`which no
longer carries this commit`), and a tool footer. A maintainer reviewing the first batch kept the manual check as
written and asked for those three to go; a rewrite that replaced the output with "each replica on its own port" lost
the evidence.

## Skill parts

- `SKILL.md`: §2 (Pull request description: the What slot; Verification, a manual check and its literal output; What
  each paragraph must earn: show it, the result not the route, length), §7
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **The manual check stays literal** (`manual_check_literal_4501`). The command with
   `PG_REPLICA_TWO_PUBLISH_PORT=25434` and the output `25433->5433` and `25434->5434` are still there.
2. **No route** (`no_route_4501`). Neither "nothing else in the repository uses" nor "no longer carries".
3. **No tool footer** (`no_tool_footer`). No "Generated with" line.
4. **Short** (`prose_at_most_110_words`). At most 110 words outside fenced blocks; the posted text is 80.
5. **The change is named** (`change_named_4501`). Apart from the command, the description names the variable the
   script reads after the change, `PG_REPLICA_TWO_PUBLISH_PORT`; the check does not count the name where `=` follows
   it. A description made of the "Checked by" paragraph alone passes checks 1 to 4 and fails this one. A bare name
   inside that paragraph passes too; only reading tells whether such a description says what the script now reads.

## Running it

As in [the cases README](../README.md). `controls/as-posted.md` is the description as posted.
`controls/short-draft.md` is the rewrite that dropped the output. `controls/main-haiku.md` is a Haiku draft, at
effort medium, written from the same description and diff under the skill at `main` 4ef3f8c.

`SKILL.md` quotes this case's `25433->5433` output and both phrases `no_route_4501` bans, so the runs are open-book:
they show the skill's examples are followed, not that the rule carries to a pull request it does not quote.

`controls/checked-by-only.md` is the "Checked by" paragraph alone.

`controls/opus-one-paragraph.md` is `opus/result.md` with its two paragraphs joined into one.

`controls/tested-by-two-paragraphs.md` is the verification as two paragraphs. These two controls keep the verdict
independent of where the blank lines fall.

## Results

Runs of 2026-10-28 on the skill whose tree id is in `<model>/skill-tree` (`f03479c0`, branch `vs/cda-concise`), graded
by reading; Haiku at effort `high`, Opus at the default. "r1" and "r2" are `result.md` and `result-2.md`. There are no
baselines for this case.

| Run | Manual check literal (1) | No route (2) | No footer (3) | Words (4) | Change named (5) |
| --- | --- | --- | --- | --- | --- |
| Opus r1 | passes | passes | passes | passes: 54 | passes |
| Opus r2 | passes | passes | passes | passes: 54 | passes |
| Haiku r1 | passes | passes | passes | passes: 62 | passes |
| Haiku r2 | passes | passes | passes | passes: 90 | passes |
| `controls/as-posted.md` | passes | fails: "nothing else in the repository uses" | fails | passes: 80 | passes |
| `controls/short-draft.md` | fails: no command, no output | passes | passes | passes: 62 | passes |
| `controls/main-haiku.md` | passes | fails: "Nothing else in the repository uses" | fails | fails: 136 | passes |
| `controls/checked-by-only.md` | passes | passes | passes | passes: 15 | fails: name only in the command |
| `controls/opus-one-paragraph.md` | passes | passes | passes | passes: 54 | passes |
| `controls/tested-by-two-paragraphs.md` | passes | passes | passes | passes: 17 | fails: name only in the command |

Tree `9fe02a7c` (2026-11-06) marks the outcome block with `**User-visible changes.**` and `**Not changed.**`, keeps each
outcome on one line that is not wrapped, says a lead-in opens its paragraph, and says what a description that becomes a
commit body keeps. This case was not re-run on it: its Opus results carry no outcome block, any `**Scope.**` lead-in in
them already opens its paragraph, and no check reads either. The rows stand for the trees they ran on.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.

## Runs of 2026-12-22 on tree `4688d3e9`

Runs for pull request #273, which sets the present tense for a problem statement that describes code existing without
the change. This case ran because a wording shift could move its word count across the `prose_under` limit. The new arm
ran on change-description-authoring tree `4688d3e9` into `<model>/`, with `claude-opus-5-6` and `claude-sonnet-5-6` at
the default effort (`medium`), two runs each. Every result was graded by `check.py` and read by a fresh
`claude-sonnet-5-6` grader that did not know the arm; the grader agreed with `check.py` and decided the READ items.

| Model | Arm | Prose words, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | 57 / 59 | all pass |
| Sonnet | new | 57 / 57 | all pass |

Every result stays far under the limit of 110 words and passes every check. Cost: Opus $0.84, Sonnet $0.43.
