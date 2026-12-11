Reviewed `d79c43d..4f69810` as one commit. I took the claimed cases from `git log d79c43d70cd8e503a8ea2c08ef0bd050d83e588f..HEAD` because there was no separate task statement. No pull request title, description, merge base, or previous review was supplied. The change contains skill text, a README, and package metadata, so I used the review form for changes without code. I skipped both comment-drift modes because the diff has no code members. [Reviewed skill](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md)

## 1. Comments consistent with the code and with each other

I checked the skill’s rules, worked examples, and README summary against each other.

- **Substantive. The audit rule leaves precedence unclear.** `SKILL.md:81, 90–101, 135` tells writers to end the sentence at what found the defect, permits a consequence traced to the caller, and requires a symptom string when an issue exists. An audit followed by a reproducer with a known diagnostic fits more than one instruction. The README summary at line 29 leaves out the traced-consequence case. Make the discovery-only rule apply when discovery is the only established fact, specify how to include an observed or fully traced symptom, and use the same condition in the table, issue guidance, and README. This is the truth-condition check in `english-developer-style` §4.

- **Substantive. The silent-leak example fails the “by construction” criterion.** `SKILL.md:94–96` uses an error-path leak with no logging as proof that the defect has no symptom. Repeated use of the path can make resource loss observable. Use a case where the code establishes that callers cannot observe the defect, or state the narrower fact about the missing diagnostic.

- **Substantive. The pool example keeps the material its rule cuts.** The What example at `SKILL.md:353–359` puts the early caller’s immediate failure in What even though the skill assigns that outcome its own line. It also ends by paraphrasing the direct-send edit from the Before example. Show the startup rationale in What, then show the early-call condition and `IllegalStateException` on an actual “User-visible changes” line. An agent copying the example should get the intended result without applying a caveat after it. See `apm-authoring`, *One canonical example per concern*.

- **Substantive. The alternative rule can discard measured evidence.** `SKILL.md:369–377` requires a mechanism stated as a fact about the merged code. The same paragraph permits a measurement on a tried alternative, and the Approach check at line 809 accepts a number. An agent can read the new requirement as excluding a measured comparison whenever the behavior that lost the comparison exists only in the rejected implementation. Allow measured comparisons explicitly and apply the merged-code check to prerequisites and obstacles claimed to still hold.

- **Substantive. The Scope rule can put a pending decision into permanent history.** `SKILL.md:458–465` puts a maintainer-only compatibility decision in Scope. The “title and description” merge setting at lines 608–613 makes the description a commit body and excludes reviewer-only content. State where the pending decision and its evidence go under that setting, such as a PR comment until the maintainer resolves it. This applies the boundary rule in `apm-authoring`, *Fix a bad output where the rule stops*.

## 2. Claimed cases covered

For this skill change, the rule and its detection are the analogues of a named test.

| Claim from the commit message | Rule and detection |
| --- | --- |
| An audit or code reading found the defect. Name the discovery and end the sentence there, without claiming that no failure was seen. | *Commit body → Impact and trigger*, audit Before/After, and *Symptom*. Precedence gap in item 1. |
| A consequence derived from code must be traced through initialization, retries, or fallbacks to the caller and marked as derived. | *Impact and trigger*, caller-trace paragraph, and *Symptom*. Detection gap in item 5. |
| A defect with no symptom by construction may say so. | *Impact and trigger* and *Symptom*. Example gap in item 1. |
| A changelog for an audit or code-reading discovery carries the condition alone. | *Changelog entry → The symptom and the trigger*. Boundary gap in item 3. |
| Cut one-hunk paraphrase even inside a sentence with a reason. Name an added, removed, or renamed public identifier once. | *What*, pool Before/After, *When to write nothing*, and *Translation*. Example and detection gaps in items 1 and 5. |
| Check the rejected alternative against the merged code. Treat an obstacle the change removes as a step in the change. | *What → Rejected approaches* and *Alternatives*. Measured-evidence gap in item 1. |
| Answer a question settled by verified evidence. Keep a maintainer-only decision with its evidence. Drop a question only if it is unrelated to the change. | *Scope* and *Discussion*. Merge-mode gap in item 1 and trial coverage in item 6. |

The diff adds no prescribed command. The existing `apm pack --check-versions --check-clean --dry-run` command checks the changed marketplace configuration with the same flags in the `validate` job. The `1.4.0` bump and generated entry publish the claimed contract change under `apm-authoring`, *Versions*. The reverse check found no unrelated behavior, version, or dependency change. [Marketplace validation](.github/workflows/marketplace.yml:68)

## 3. Boundaries, partitions, and the negative control

I counted six added or widened instructions, treating checklist restatements and exceptions as part of their governing rules. The table uses the skill’s own diagnostic and discovery cases. The conflicts covered in item 1 have no separate rows.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `SKILL.md:475` “the condition alone” **(Substantive)** | An audit finds the documented restartpoint defect and a reproducer captures `TRAP: failed Assert("TransactionIdIsValid(initial)")`. | The backup condition alone, leaving the on-call reader without the literal to grep. | Only where neither observation nor a complete caller trace establishes a symptom. |

Not findings: `:92`, `:98`, `:345`, `:371`, `:464`.

## 3a. Level, placement, and the environment

**none.** The drafting rules live in the on-demand skill and the activation trigger remains in the paired instruction. The package manifest, root registration, and generated marketplace entry agree on `1.4.0`. The read-only workspace blocked the uv cache initialization for `make check` and `make check-descriptions`. A read-only YAML/JSON check confirmed the changed registration matches and all 27 skill descriptions fit the 1020-character limit. `git diff --check` passed. [Package manifest](agent-packages/change-description-authoring/apm.yml:2)

## 4. Names by content, not by position

**Substantive.** The changelog rule at `SKILL.md:475` points to “§2, slot 2.” Section 2 has a second slot in both the commit-body and pull-request forms. Refer to “Impact and trigger” in “Commit body” so the cross-reference survives a slot insertion and identifies the intended rule.

## 5. The failure report

I checked whether each new checklist item detects the behavior its rule requires.

- **Substantive. The Symptom check can pass a partial trace.** `SKILL.md:803–806` asks if the symptom was traced in code and marked as derived. The missing-call draft described at lines 98–101 can pass that check after its author marks the inference as derived, even though a later step prevents the failure. Ask whether the trace reaches the caller after every intervening mechanism.
- **Substantive. The Translation check can delete the sole public identifier.** `SKILL.md:826–827` says to leave a sentence deleted if the diff still says it. An added flag whose only mention is in What meets that test, although lines 345–347 require the name once. Make the check identify the material to cut and explicitly preserve the sole searchable mention and any rationale the hunk cannot supply.

The Alternatives and Discussion checks reach the rules as written. Their rule conflicts are filed in item 1.

## 6. What the writer says it verified

The commit reports that two drafts without the symptom rule predicted a failure, five of ten under a word ban claimed no failure had been seen, and zero of two using the final symptom wording made that claim. It reports that the retold obstacle fell from two of four drafts to zero of four, that repeated open questions fell from three of three to zero of four under an earlier rule, and that hunk translation persisted in about half the drafts. The audit Before/After distinguishes the unsupported absence claim from the discovery statement. The pool Before shows hunk paraphrase, and the After fails the current rule as described in item 1.

**Substantive.** The commit explicitly identifies the final Discussion rule and pool example as unrun. It also gives no control result showing that the new elements stay out of drafts that have no use for them. Record a comparison on the final skill with a case for each of the three Discussion outcomes, a pool draft with the outcome in its own slot, and an unaffected description that already states a verified symptom and has no relevant open question. The comparison should show what the old draft gets wrong and where the final draft stays the same. The repository has no frozen cases for this skill. [Package guidance on testing skill changes](agent-packages/AGENTS.md:24)

## 7. Siblings of the change

**Substantive.** The paste-ready merge rules still prescribe `problem, symptom, approach` without qualifying `symptom` for audit-only defects. The same wording appears in the README’s default-squash block. An agent using one of those blocks as repository instructions can still be told to supply a symptom. Make the blocks refer to the skill’s “Impact and trigger” rule or give them its condition. The activation trigger, marketplace description, and umbrella dependency still route to the same artifacts and scope. [Merge-model reference](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/references/merge-model.md:24) · [README merge block](agent-packages/change-description-authoring/README.md:73)

## 8. Cases added at one site

**none.** The per-file history within the review range contains one commit, so no rule meets the three-change threshold for repeated additions at one site. The README and manifests have no instruction history to assess under this item.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Audit discovery and verified symptoms have unclear precedence | Substantive | `SKILL.md:81, :92, :98, :135`, `README.md:29` | 1 |
| The silent leak fails the construction criterion | Substantive | `SKILL.md:94` | 1 |
| The pool example keeps an outcome and a hunk paraphrase in What | Substantive | `SKILL.md:353` | 1 |
| The merged-code requirement can discard measured alternatives | Substantive | `SKILL.md:370` | 1 |
| A pending maintainer decision can enter permanent history | Substantive | `SKILL.md:460, :608` | 1 |
| An audit-discovered changelog can lose its verified diagnostic | Substantive | `SKILL.md:475` | 3 |
| The changelog cross-reference points to an ambiguous slot number | Substantive | `SKILL.md:475` | 4 |
| Symptom detection can pass a partial caller trace | Substantive | `SKILL.md:803` | 5 |
| Translation detection can delete the sole public identifier | Substantive | `SKILL.md:826` | 5 |
| Final wording and unaffected controls lack recorded trial evidence | Substantive | `SKILL.md:353, :458` | 6 |
| Paste-ready merge rules still require an unqualified symptom | Substantive | `references/merge-model.md:24, :38, :51, :63`, `README.md:73` | 7 |

The pinned gates could not finish because uv could not initialize its cache, the blind drafts were unavailable for inspection, and the supplied skill directory had no `docs-page-authoring` copy for the README-specific review.
