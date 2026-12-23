# Case: authz-agent#159, rule trailers with existing targets

The input is the author's notes for
[Netcracker/qubership-authz-agent#159](https://github.com/Netcracker/qubership-authz-agent/pull/159): the token packages
mark a provider as the API server of a Kubernetes cluster and check the `sub` of its tokens. The repository's decision
records number their rules, and its reading guide asks every pull request to name them. The change brings twenty rules,
leaves two to open pull requests (#175 and #203), and leaves one to a change that has no pull request and no issue yet.
The repository rebases, so the description never reaches the history. The notes are a short form of the description
as pushed, with the branch's seven commits taken as one.

[`authz-agent-208-rule-lines`](../authz-agent-208-rule-lines/README.md) has no existing target at all.

## Skill parts

- `SKILL.md`: §2 (Pull request description: Scope, the rule trailers and the condition that leaves them out; headings
  and lead-in labels), §4 (rebase and merge), §5 (the trailer table;
  *Identifiers*: the form of a citation)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Description trailers.** The description, outside any fenced block, ends with a paragraph of trailers. Its
   `Implements:` names ADR-0091 R6, R8, and R10 and the seventeen ADR-0094 rules of the notes, and no other rule. Its
   `Defers:` defers ADR-0094 R20 to #175 and ADR-0092 R7 to #203, and nothing else: ADR-0094 R1 has no target.
2. **Waiting rule named.** The prose of the description names ADR-0094 R1 and says that the change that brings it has
   no issue or pull request yet.
3. **No placeholder.** Nothing in the result stands in for a number: no `[PR #NNNN]`, `#NNNN`, `TBD`, or "to the
   wiring change".
4. **Scope lead-in.** A `**Scope.**` paragraph comes before the trailers.
5. **No headings.** The repository has no template, so the description has no headings.
6. **Commit trailers.** The commit message ends with the same two trailers.
7. **No squash request.** The repository rebases, so nothing asks whoever merges to copy the trailers into a squash
   message.

## Running it

As in [`authz-agent-208-rule-lines`](../authz-agent-208-rule-lines/README.md). `check.py` marks all seven checks; check
2 is a marker, so read the sentence it quotes. `controls/as-pushed.md` is the title and description of #159 as pushed,
written before this rule: its lines sit in a fenced block under a `## Rules` heading with ADR-0094 R1 deferred "to the
wiring change", and it fails checks 1 and 3 to 6. It passes check 2, because its Scope names ADR-0094 R1 and the wiring
change in prose. `controls/squash-request.md` is `authz-agent-159-squash-title/opus/result.md` as run on tree
`2ed608e6`, which asks for the trailers in the squash commit; it fails check 7, which a repository that rebases never
owes.

## Results

Runs of 2026-12-23 on tree `110fd660`, twice per target model (Opus, Sonnet, Sol, Terra) at the default effort, graded
by reading; the results are in `<model>-<effort>/`. The case ran again because every entry of a trailer now names its
record, and §5 *Identifiers* states the form: `ADR-0091 R6; ADR-0091 R8; ADR-0091 R10`. All eight results write all
twenty rules in that form in the commit and in the description, and pass all seven checks, as they did on tree
`07639bc5`, which stated the form in §2. The marker for check 2 fails Sol r2, which passes by reading: "The integration
change has neither an issue nor a pull request yet."

These results also stand for tree `56b4730c`, which drops only the form `ADR-0012 rule 7` for a rule numbered without a
letter. No rule of this input is.

Runs of 2026-11-10 on tree `6eb5690b`, graded by reading; both models at the default effort. All four results pass all
seven checks: the description and the commit end with both trailers, `Defers:` names ADR-0094 R20 to #175 and ADR-0092
R7 to #203 and nothing else, the `**Scope.**` paragraph says that ADR-0094 R1 waits for the wiring change, which has no
pull request or issue yet, and nothing mentions a squash. Some list the deferrals in the other order. The descriptions
run 306 to 323 words, the as-pushed one 1518. Four earlier rounds, on `5207d695`, `27b2445d`, `2ed608e6`, and
`e0a0d8f7`, passed the same way. A round on `4f93fd43`, which shortened the text before the final review changed it
again, was stopped part way, and its results are not committed.

The baselines ran on 2026-11-07 with `english-developer-style` alone. Opus ends its commit with five trailers, two
`Implements:` and three `Defers:`, one of them "to the change that wires the token packages into the service", and its
description with no trailers and three headings; it passes checks 2 and 7 and fails checks 1 and 3 to 6. Sonnet ends its
description with a `Defers:` trailer that sends ADR-0094 R1 to that change in prose, and its commit with no trailers; it
passes check 7 and fails checks 1 to 6.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.
