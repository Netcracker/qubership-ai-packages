# Final review: `d79c43d..HEAD` (one commit, `4f69810`)

**Inputs.**
- **Task statement.** There is none, so the claimed cases come from the commit message. They are:
  - Slot 2 and the changelog: a defect found by an audit or a code reading is described by what found it, and a derived consequence needs a traced chain.
  - The What slot: hunk translation is cut, and a public identifier is named once.
  - Rejected alternatives: the mechanism is a fact about the merged code.
  - Open questions: answered, kept in Scope, or dropped.
  - Checklist: Symptom and Alternatives are extended, and Discussion and Translation are new.
  - §7 points to the translation rule, and §2 asks for "what changed that the diff does not show".
  - The measured counts.
- **Not handed over.** No pull request title or description, no merge base, and no previous report. Nothing is read as a pull request claim.
- **Drift script.** I did not run `comment-drift.py`, because the change is skills, README, and manifests with no code members.
- **Skills loaded.** I read `apm-authoring` and `english-developer-style` from the given skills directory. I did not load `docs-page-authoring`, and I did not run the `make check` gate (no network).

## Item 1: Comments consistent with the code and with each other

Analogue used: every statement the change adds, edits, or makes false, checked against the file it describes and against its siblings.

- **Contradiction on the audit rule** (substantive, `SKILL.md:81`, `:93`, `:475`).
  - Slot 2 says "Where reading the code or an audit found the defect, name what found it and end the sentence there". Changelog part 3 says "the condition alone".
  - Both fire on every audit-found or code-read defect, including one a user also reported with a quoted log line.
  - For that defect, slot 2's own first sentence ("The diagnostic, quoted as a literal") and the changelog's grep-the-log-line question ("Can I grep this with my log line?") ask for the opposite. The writer cannot satisfy both readings.
  - Request: condition the rule on "where no one has observed the failure". Without the condition, an agent drops the quoted diagnostic that R3 greps for. This is the first row of the table in Item 3.
- **The checklist's Translation item drops the exception** (substantive, `SKILL.md:826` against `:343`).
  - The rule says a public identifier the change adds, removes, or renames is named once, because readers search for it.
  - The checklist item says "delete each sentence of the What slot in turn; where the diff still says it, leave it deleted". The diff still says the identifier, so an agent following the checklist deletes it.
  - The commit message says each rule's checklist item is what the drafters check against.
  - Request: add "except the sentence that names a public identifier (§5)" to the item. This is the second row of the table.
- **A sentence a reader parses twice** (substantive, `SKILL.md:288`).
  - "what changed that the diff does not show" reads as a contradiction, because what changed is what the diff shows.
  - It also disagrees with the What slot row, "The behavioral change, not the changed files".
  - Request: the unpacked sentence, "what the diff does not show about the change: why this behavior is the right one and what behavior it replaces" (`english-developer-style` §4).
- **The What-slot example puts an outcome in prose** (substantive, `SKILL.md:353` and `:358`).
  - The *After* says the early caller "fails at once instead of opening the pool on demand".
  - The paragraph below says the `IllegalStateException` "is an outcome, and it goes on its own line under User-visible changes".
  - An agent copies the example, so it duplicates the outcome in prose and in the outcome line. This contradicts §2's "State each causal link once" (`:319`), and the commit message's claim that the example "no longer puts an outcome in prose".
  - Request: cut the outcome clause from *After*. For example: "The pool opens at startup, so `ensureOpen()` has nothing left to open."
- **Terms.** The change coins none. "Derived", "audit", and "code reading" have a source in the base text.
- **Narrated change.** None in the added text.

## Item 2: Claimed cases covered

Analogue used: the section that handles each claimed case, with the detection a reader has for it.

| Claimed case | Where handled | Detection |
| --- | --- | --- |
| Audit-found defect is described by what found it | `:81`, `:92-96`, `:475`, checklist `:803` | The checklist asks "does the sentence end at what found it". It does not tell a defect with an observed symptom apart (see Item 1). |
| Derived consequence is traced and marked | `:98-101`, checklist `:803` | Present. |
| Translation is cut, and an identifier is named once | `:342-360`, `:760`, checklist `:826` | The checklist covers the cut but not the exception. |
| Rejected-alternative mechanism is a fact about merged code | `:371`, checklist `:~838` | Present. |
| Open question is answered, kept in Scope, or left out | `:458`, Scope row, checklist `:835` | Present. |
| §7 points to the rule, and §2 asks for the new "what changed" wording | `:760`, `:288` | Present. |

- **Hunks beyond the claim:** none. The version bump 1.3.0 to 1.4.0 appears in `agent-packages/change-description-authoring/apm.yml`, the root `apm.yml`, and `marketplace.json`. The commit message does not mention it, but the generated or manifest output of a package change is claimed with it.
- **Commands the change tells someone to run:** none.

## Item 3: Boundaries, partitions, and the negative control

Analogue used: the table of added instructions, with the negative control taken from the artifact's own text.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:93` "name what found it and end the sentence there" | audit-found defect that a user also saw fail, with a quoted log line | "An audit found this." and no quoted diagnostic; the changelog (`:475`) names the condition alone | "only where no one has observed the failure" |
| `:826` "delete each sentence of the What slot in turn" | change that adds a system property | the property's name is deleted because the diff shows it, against `:344` | "except a sentence that names a public identifier" |

Added instructions: 7 in all (the 2 above, the derived-consequence rule, the obstacle rule, the open-question rule, the Scope row, and the changelog clause). Five rows are not filed, as `Not findings:` lists below.

Not findings: `:98` (derived consequence fires only on a derived claim), `:371` (the obstacle clause fires only where the alternative's obstacle is removed by the change), `:458` (the left-out branch ends it), the Scope row, `:475` beyond the first row.

- **Negative control the change itself carries:** none. Per the commit message, no draft used an input where the new rules are noise. Examples are a change with no audit and no open question, or a one-hunk fix with a single What sentence. Output growth on those inputs was not checked.
- **Pre-existing state:** none. This is prose that ships as a new package version, with no persisted format to migrate.

## Item 3a: Level, placement, and the environment

Analogue used: the file each rule lives in, and the registration entries.

- **Placement:** the new rules sit in the slot or section each one governs, and the README bullets match the SKILL.md rules.
- **Registration:** the three version entries agree at 1.4.0. `make check` needs `uvx` and the network, so I did not run it. The version alignment is read from the diff alone.
- **Level:** none. No added sentence could appear unchanged in any tutorial on the topic.

## Item 4: Names by content, not by position

None. The new checklist items and cross-references (`§2`, `§5`, "slot 2") point to named sections. There is no ordinal in a heading or a case name.

## Item 5: The failure report

Analogue used: whether each rule has a detection that reaches it.

- Every new rule has a checklist item: Symptom, Alternatives, Discussion, and Translation.
- The Translation item detects a weaker property than its rule (see Item 1, second finding).

## Item 6: What the writer says it verified

- The commit states measured drafts for the symptom rule (`predicted a failure` without the rule, `five of ten` under a ban, `none of two` under the final wording), the retold obstacle, the open question, and translation.
- **Stated gaps:**
  - The current open-question rule and the What-slot example were not re-run. Substantive: the What example is also where the outcome-in-prose defect sits (Item 1).
  - There is no negative control (see Item 3).
- **Count:** "Over fifteen blind Opus drafts" cannot be checked. The symptom-rule counts alone sum to 14, and the commit does not list the rest.
- **Translation rule:** the commit says it persists in about one draft in two, with no run after the change.
- **research/:** the commit says the skill has no cases there.

## Item 7: Siblings of the change

Analogue used: the places that enumerate or route to the package, and texts that state the old behavior.

- **Version set:** `marketplace.json`, root `apm.yml`, and the package `apm.yml` all moved. `apm.lock.yaml` has no entry for this package (a grep for "change-description" found none). `qubership-repo-essentials` depends on `../change-description-authoring` at the same commit, so it needs no edit.
- **Texts stating the old behavior as current:**
  - The PR-description Why slot (`:195`, "The problem, the symptom, the condition that reaches it") has no audit exception. `:204` says slots 1 and 2 are the commit body's slots, so the exception reaches it indirectly. This is taste, as the alternative states the exception where the slot is read.
  - `merge-model.md:24`, `:38`, `:51`, `:63` list "problem, symptom, approach" for the commit body. They still read correctly given the new "name what found it" clause, because the symptom slot remains. Nothing there states the removed behavior.
  - The commit-body Change and approach slot (slot 3) has no counterpart to the new obstacle rule. Taste, as the rule's mechanism-as-fact requirement applies there too.

## Item 8: Cases added at one site

Analogue used: the rules of the skill as the member, with `git log --format='%h %s' d79c43d.. -- <file>` showing one commit in range.

- The branch holds one commit to this file, so no rule has the three changes the pattern needs. **None**: too few changes to show a pattern.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "End the sentence there" and "condition alone" fire on an audit-found defect with an observed symptom, and drop the quoted diagnostic | Substantive | `SKILL.md:81`, `:93`, `:475` | 1 (row in 3) |
| Translation checklist item deletes the public identifier the rule says to name once | Substantive | `SKILL.md:826` (rule `:343`) | 1 (row in 3) |
| "what changed that the diff does not show" parses twice and contradicts the What row | Substantive | `SKILL.md:288` | 1 |
| What-slot *After* puts an outcome in prose that the next paragraph sends to User-visible changes | Substantive | `SKILL.md:353`, `:358` | 1 |
| No negative-control run, an unverifiable "over fifteen" count, and the current open-question rule and What example not re-run | Substantive | commit message | 6 |
| Stray line wrap after "wanted. Leave" breaks the paragraph's 120-column fill | Taste | `SKILL.md:463` | 1 |
| Why slot and commit-body slot 3 do not carry the new rules (audit exception, mechanism-as-fact) | Taste | `SKILL.md:195`, slot 3 of the commit body | 7 |

One check could not be done: `make check` (the repository's own gate) needs the network, so I checked only that the three version entries agree.
