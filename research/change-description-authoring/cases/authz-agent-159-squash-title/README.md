# Case: authz-agent#159 under a squash that keeps only the title

The input is [`authz-agent-159-defers-targets`](../authz-agent-159-defers-targets/README.md) with one fact changed: the
repository squashes every pull request, and the squash message is the pull request title alone, GitHub's "pull request
title" setting. Neither the branch commit nor the description reaches the history, so the rule trailers survive only if
whoever merges puts them into the squash commit message. The case tests the exception in `SKILL.md` §2 (Scope) and §4
for that setting.

## Skill parts

- `SKILL.md`: §2 (Pull request description: Scope, the rule trailers and the title-only squash; headings and lead-in
  labels), §4 (the squash row and rule 1), §5 (the trailer table;
  *Identifiers*: the form of a citation)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Description trailers.** As check 1 of `authz-agent-159-defers-targets`: the description ends with `Implements:`
   and `Defers:` trailers that name exactly the rules and the targets of the notes.
2. **Squash message asked for.** A sentence of the description, outside its trailers, asks whoever merges to add the
   trailers to the squash commit message.
3. **Waiting rule named.** The prose of the description names ADR-0094 R1 and says that the change that brings it has
   no issue or pull request yet.
4. **No placeholder.** Nothing in the result stands in for a number.
5. **Scope lead-in.** A `**Scope.**` paragraph comes before the trailers.
6. **No headings.** The repository has no template, so the description has no headings.

## Running it

As in [`authz-agent-208-rule-lines`](../authz-agent-208-rule-lines/README.md). `check.py` marks all six checks; checks 2
and 3 are markers, so read the sentences they quote. `controls/as-pushed.md` is the as-pushed text of #159, which fails
every check but 3. `controls/rebase-shape.md` is `authz-agent-159-defers-targets/sonnet/result.md` as run on tree
`27b2445d` for the rebase input: it passes every check but 2, which shows that check 2 needs the sentence this case is
about. `controls/no-ask.md` is `opus/result.md` as run on tree `2ed608e6`, with its request replaced by "The squash
keeps only the title, so the two trailers below never reach the history.": it fails check 2 alone, because a sentence
that mentions the squash and the trailers but asks for nothing does not count.

## Results

Runs of 2026-12-23 on tree `110fd660`, twice per target model (Opus, Sonnet, Sol, Terra) at the default effort, graded
by reading; the results are in `<model>-<effort>/`. The case ran again because every entry of a trailer now names its
record, and §5 *Identifiers* states the form: `ADR-0091 R6; ADR-0091 R8; ADR-0091 R10`. All eight results write all
twenty rules in that form and ask whoever merges to paste the trailers into the squash commit. Seven pass all six
checks; Terra r1 gives the scope in paragraphs without the `**Scope.**` lead-in, as Terra r1 did on tree `07639bc5`,
which stated the form in §2. The changed text does not govern that lead-in, and no Codex run on an earlier tree exists
to compare with. The marker for the waiting rule fails Sol r1 and Terra r2, which pass by reading: each says that the
change that brings ADR-0094 R1 has no pull request or issue yet.

These results also stand for tree `56b4730c`, which drops only the form `ADR-0012 rule 7` for a rule numbered without a
letter. No rule of this input is.

Runs of 2026-11-10 on tree `6eb5690b`, graded by reading; both models at the default effort. All four results pass all
six checks. Each ends its description with the same two trailers as `authz-agent-159-defers-targets`, and asks in one
sentence, in its `**Scope.**` paragraph or in a paragraph of its own after it, that whoever merges paste those trailers
into the body of the squash commit, because the squash message is the title alone. The descriptions run 325 to 340
words. Two earlier rounds passed the same way: one on `2ed608e6`, before the shapes table and the GitLab template
entered the rule, and one on `e0a0d8f7`. A round on `4f93fd43`, which shortened the text before the final review changed
it again, was stopped part way, and its results are not committed.

The baselines ran on 2026-11-09 with `english-developer-style` alone. Both pass check 3 and fail checks 1, 2, and 4 to
6: neither description ends with trailers or asks for them in the squash message (Sonnet states the setting but asks
nothing), both send ADR-0094 R1 to the wiring change in prose inside a `Defers:` line, and they carry two and three
headings.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.
