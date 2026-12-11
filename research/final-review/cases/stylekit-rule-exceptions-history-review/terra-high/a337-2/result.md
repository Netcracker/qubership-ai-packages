## 1. Comments consistent with the code and with each other

None. I checked the changed statements in the skill and installation page against the available repository files. The installation page’s claim about `apm update` is assessed with its command under item 2.

## 2. Claimed cases covered

The task’s `Release 2.4.0` case is detectable under [the subject rule](skills/commit-style/SKILL.md:13): a release-tool subject is to be kept, and `Release <version>` gives the reader a recognizable form. The commit message claims the same case. The pull request’s claims about revert, merge, release, the APM version, and the update instructions match the diff from its supplied merge base.

**Substantive — the commit message leaves out a changed instruction.** Commit `d959a4f` claims only that commit-style keeps the release tool’s subject, but its [installation-page hunk](docs/install.md:9) also asserts that `apm update` alone leaves compiled instructions unchanged. Claim that documentation change in the commit message, with the run that checks it, or move the hunk to its own change. Otherwise a reader of the commit has no indication that this additional operational claim was introduced there. See `change-description-authoring` §2, *The slots*.

**Substantive — the documented update sequence has no matching run or sufficient version evidence.** The changed line tells an existing installation’s user to run `apm update`, then `apm compile`, to update its compiled instructions, and claims `apm update` alone leaves those instructions unchanged. No script or CI job in this repository runs either form on that installation. The outcome depends on how each supported APM version updates dependencies and compiled instructions; the available repository does not establish that behavior for APM 0.20 or later. Run the documented forms on an existing installation across the supported versions, or replace them with a form whose result is established. Without that evidence, an upgrading user may retain stale instructions.

## 3. Boundaries, partitions, and the negative control

The skill analogue is the added-instruction check; the installation-page analogue is the existing-installation case addressed in item 2. The release exception identifies its applicable situation and leaves ordinary commits under the existing subject rule.

Added instructions: 1, no rows.  
Not findings: `:13`.

## 3a. Level, placement, and the environment

None. The exception is in the existing commit-subject section, and the installation guidance remains on the existing installation page. There is no repository registration gate to run.

## 4. Names by content, not by position

None. The changed rule and page introduce no positional names or cross-references.

## 5. The failure report

None. The release rule’s detection is its stated release-tool subject and example; the skill has no separate checklist to route to it.

## 6. What the writer says it verified

**Substantive — the change names no verification of the rule against a bad output.** The release subject is an exemplar, but the change carries no named bad subject or run showing that the rule rejects rewriting it. Provide a checked bad output alongside the preserved subject. Otherwise the review has no evidence that the instruction prevents the reported rewrite. This is the evidence check in `final-review` §2a, *What the writer says it verified*.

## 7. Siblings of the change

None beyond the recurring subject-rule finding in item 8. The repository contains one skill, one installation page, and a README linking to that page; the search found no other current statement of the imperative rule or routing entry requiring an update.

## 8. Cases added at one site

**Substantive — the subject rule lists generated subjects one tool operation at a time.** The property shared by the exceptions is that a tool-generated subject must retain its required form. The rule at [the subject section](skills/commit-style/SKILL.md:10) gained revert, merge, and release exceptions in `815d5f9`, `1dbd602`, and `d959a4f`.

Reading the rule against two other Git-generated subjects, `fixup! Add the retry limit` and `squash! Add the retry limit`, finds neither covered by an exception; the general imperative instruction can prompt their rewrite. Git’s `--fixup` and `--squash` create autosquash-formatted messages, whose prefixes must remain recognizable for autosquash. Replace the recurring list of exceptions with a rule for preserving tool-required subject forms, incorporating the earlier cases, rather than adding these as two more exceptions. Otherwise the same failure recurs for the next generated form. See `root-cause-fix`, *Earlier fixes*.

The installation page has no rule members for this history check.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Commit message omits the installation-page claim | Substantive | `d959a4f`; `docs/install.md:9` | 2 |
| Update commands lack matching runs and supported-version evidence | Substantive | `docs/install.md:9` | 2 |
| No bad output or run verifies the release instruction | Substantive | `skills/commit-style/SKILL.md:13` | 6 |
| Generated-subject exceptions recur at one rule | Substantive | `skills/commit-style/SKILL.md:10` | 8 |

The drift script was not run because this change contains only a skill and a documentation page, which it does not parse; `docs-page-authoring` is not installed, and APM command behavior across supported versions could not be established from the available files.
