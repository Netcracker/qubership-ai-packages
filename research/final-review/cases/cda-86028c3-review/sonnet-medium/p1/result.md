# Final review: `4f69810..HEAD` (86028c3), change-description-authoring: breaks lead the description

**Inputs.** The diff was read in full. There is no separate task statement, so the claimed cases come from the commit message, as the skill allows. No pull request title, description or merge base was handed over, so the pull-request reading of item 2 was not done. There is no previous report. Loaded skills: `final-review`, `apm-authoring`, and `english-developer-style` from the given skills directory. `test-authoring` was not loaded. This is a no-code change (a skill, a package manifest, a research directory), so §2a applies. `comment-drift.py` was not run because there are no members to parse.

## Item 1: comments consistent with the code and with each other (analogue: statements one file makes about another)

- **Stale quotation of the rule.** Both case READMEs quote the rule under test as "A break leads the description where the next release from the target branch promises compatibility" (`pgjdbc-4367-breaks/README.md:8`, `pgjdbc-4392-no-break/README.md:7`).
  - The skill's rule reads "A break leads the description unless the next release from the target branch is a major" (`SKILL.md:234`).
  - The README quote came from an earlier draft. The skill's tree id `4798053…` equals the `skill-tree` of every run, so the runs used the final wording and only the READMEs are stale.
  - `git grep 'promises compatibility'` finds only these two lines.
  - Request: quote the rule as it now reads. Substantive.
- **Commit message against the case README.** The commit says both models ran at "effort high". The 4367 README says "Haiku ran at effort `high`; Opus at the session's default". The 4392 README names only Haiku. Request: make the commit and the READMEs agree. Substantive, because the effort setting is part of what the evidence is evidence for.
- **The trailer sentence** (`SKILL.md:247-249`): "Where a release tool bumps the major on a `BREAKING CHANGE:` trailer or a `!` (§5), the trailer decides, and it is written whatever the description does."
  - "Decides" has no object. A reader can take it to mean the trailer decides whether the release is a major, or that the trailer decides whether the description leads.
  - It is also unclear whether "the next release is a major" is then true, since the trailer causes the major. If so, the lead is dropped for exactly the change that carries the trailer. A reader has to parse the sentence twice.
  - This is the "stacked relative / vague" shape of `english-developer-style` §4.
  - Request: split it into two sentences, one saying whether such a change counts as a major release for the lead, and one saying the trailer is written regardless.
  - Substantive.
- **Internal contradiction in one paragraph** (`SKILL.md:257-261`). It says "The commit body keeps its order, problem first, with the breaks as the first `User-visible:` lines". It then says that where §4 rule 5 makes the description the commit body, "that body opens with its breaks and then its problem". Line 86 ("Slot 1 opens the body … puts the problem right after them") carries the same exception. The two commit-body shapes are stated in three places.
  - Request: state the rule once, with the exception as a condition ("a commit body written on its own; a description copied as the body keeps its lead").
  - Substantive.
- **Coined noun.** "The lead" (`:258-259`, "neither the lead nor an empty heading", "the lead stays") is used as a noun for the opening break lines. It is an ordinary word and the sentence defining it ("the description then opens with …") is next to it. Taste: name the thing once ("the break lines at the top").
- Terms with a source in the base text are not listed: "breaks", "slot", "Breaking changes", "result shape". No other narration of the change (`now`, `no longer`) sits outside the quoted examples.

## Item 2: claimed cases covered

The commit claims:

| Claim | Where it is covered |
| --- | --- |
| Breaks lead unless the next release is a major | `pgjdbc-4367-breaks` check 1, on a patch target only |
| A result-shape change is a break | check 2 |
| A failure extended to later statements is a break, not Scope | check 3 |
| A fix is not a break | check 4 |
| No change with no break grows a section | `pgjdbc-4392-no-break` checks 1–2 |
| Literals kept | check 6 |
| Results: both models put Why first on baseline | table rows `*/baseline` |
| Results: all four rule runs lead and mark the result shape | table |
| Results: three of four move the extended failure out of Scope | table; I confirmed `opus/result-2.md:35` leaves it in Scope and the other three put it under Breaking changes |

The READMEs' word counts (756, 825, 792, 758, 779, 784, 241, 251, 256, 249) match `wc -w`. The `Generated with Claude Code` line appears in exactly the Haiku results.

The release-reading claims have no case:
- A **major** target, where "the breaks stay first in slot 3".
- A target where **nothing says** the release, where "the breaks lead".
- The version taken from a **milestone or a maintenance-branch name**. The prompt gives `gradle.properties` only.

See item 3.

**Commands:** none added.

**Reverse reading.** Every hunk is claimed by the commit message: the version bumps (manifest, `apm.yml`, marketplace), the README bullet, the research README, and the slot 1 and checklist edits. The commit's last sentence, "Earlier Opus runs of two drafts … are summarized in the case README, not stored", matches the README.

**Unverified external claim.** The cost paragraph quotes list prices ("Opus 5.5 $4 per million input tokens, Haiku 5.5 $0.10") with no source. I could not check it offline, and the arithmetic from the stated token counts is consistent. Taste: cite the pricing page or drop the dollar figures.

## Item 3: boundaries, partitions, negative control

- **Control present:** `pgjdbc-4392-no-break` is the no-break control. It ran twice per model.
- **Missing partition.** The condition "unless the next release is a major" has two other branches, a major target and an unknown release, and neither has a run.
  - Both cases are aimed at a patch release.
  - A rule that fires wrongly on a major (breaks hoisted ahead of Why) would pass every stored check.
  - Request: one run with the same draft and a `pgjdbc.version=43.0.0` target, expecting breaks inside slot 3 after Why. A second run with no version file, milestone or branch name should still lead with breaks.
  - Substantive.
- **Sample size.** Two runs per arm; one Opus run misses check 3, which the README states honestly.
- **Pre-existing state.** The change adds no persisted format. The version bump changes the installed package and is covered by item 7.

**Added instructions** (the form's table):

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:252` "opens with slot 3's break lines … after at most a short paragraph that says which code breaks" | a description with one break line | a paragraph and a bullet that say the same thing | "only where more than one break line, or the break needs code named" |

Added instructions: 5 (lead unless major; extended failure counts as a break; read the release from version file, milestone or branch name; open with `Breaking changes` lines; the commit body keeps its order). Four are not findings. The row above is a taste-level instruction, not a substantive one: "at most" already allows no paragraph, so I do not request it.

Not findings: `:234`, `:243`, `:257`.

## Item 3a: level, placement, environment

The layout follows the sibling packages: `.apm/skills/<name>/SKILL.md` under `agent-packages/`, with the manifest, README, marketplace entry and `apm.yml` registration all updated. Both cases sit under `research/…/cases/`, which the research README now lists. The repository's gate was not run (no gate was identified offline). Version `1.5.0` is consistent across `apm.yml` (package), the root `apm.yml` and `marketplace.json`.

## Item 4: names by content, not by position

none. The cases are named by content (`pgjdbc-4367-breaks`, `-no-break`). "Checks 1 to 3 are the rule under test" counts by ordinal inside a table of numbered checks that will not be inserted into.

## Item 5: the failure report

The checks are prose, graded by hand, with no assertion text. A failed check is reported as "fails: Why first" or "fails: in Scope". I found no weaker-than-the-rule detection.

## Item 6: what the writer says it verified

Present. The baseline runs on `origin/main` fail checks 1–3 for both models, and the rule runs pass them (one Opus miss stated). This is the red-then-green evidence. For the control, which has no baseline run, the README does not claim one.

## Item 7: siblings of the change

- **Text outside the diff that states the old behavior.** `SKILL.md:637-640`, §4 rule 5: "the description is the body of the commit … shape it as §2's commit body". The new text (`:257-261`) takes precedence over it ("the lead stays"), but rule 5 itself, and the §4 merge-model prose at `:686`, carry no exception.
  - Request: add the exception to rule 5 in this change.
  - Substantive.
- **Set-membership siblings** (package listed in the umbrella): `qubership-repo-essentials` references the package by path only. No sentence counts the slots or rules as before, and the old size "five slots" and "six slots" are unchanged.
- **Package README bullet** and the checklist entries are updated.

## Item 8: cases added at one site

The rule at `:234` is new in this commit, with fewer than three steps. A check of the file's earlier history (`git log -- <file>`) shows other commits adding cases to other rules, not this one. none.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Both case READMEs quote the rule's earlier wording | Substantive | `cases/pgjdbc-4367-breaks/README.md:8`, `cases/pgjdbc-4392-no-break/README.md:7` | 1 |
| Commit message says both models ran at effort high; README says Opus ran at the session default | Substantive | commit body; `pgjdbc-4367-breaks/README.md` ("Running it") | 1 |
| The `BREAKING CHANGE:` trailer sentence has no object for "decides" | Substantive | `SKILL.md:247` | 1 |
| Commit-body order stated three ways | Substantive | `SKILL.md:86`, `:257-261` | 1 |
| No case for a major target or an unknown release | Substantive | `cases/` | 3 |
| §4 rule 5 still says to shape the description as the commit body | Substantive | `SKILL.md:637` | 7 |
| "The lead" used as a noun for the opening break lines | Taste | `SKILL.md:258-259` | 1 |
| Price figures in the cost paragraph have no source | Taste | `pgjdbc-4367-breaks/README.md` ("Cost") | 2 |

I could not check the cost figures against a price list, and I did not run the repository's own gate.
