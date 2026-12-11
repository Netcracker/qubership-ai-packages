**Final review of `d79c43d..HEAD`** (one commit, `4f69810`)

This change has no code: it is a skill (`SKILL.md`), a README, and three version pins. I used §2a's analogues for every item. I did not run the drift script's per-member output because the files are Markdown; it printed nothing for `d79c43d HEAD`, and `--history` printed nothing too. I loaded `apm-authoring` and `english-developer-style`. The task statement was not handed over, so the claimed cases come from the commit message and the README bullets, as the skill allows. No pull request title or description was handed over, so the pull-request reading is not applicable.

### Item 1: comments consistent with the code and with each other
Analogue: statements the changed files make about each other.

- **Finding 1 (substantive), `SKILL.md:296-299` (the new `*After:*` example) against `:358-360`.**
  - The *After* sentence 1 says "a caller that runs before startup completes fails at once instead of opening the pool on demand". That is an outcome stated in What-slot prose.
  - The paragraph right after the example says that outcome (the `IllegalStateException` from `Pool.acquire()`) "goes on its own line under 'User-visible changes'".
  - The skill's own rule says a fact in the outcome slot is not also stated in prose (§2: "A fact stated in slot 3 is not restated in slot 2"; the outcome-line rule at `:132-134`). An agent copies the example, so it will write the outcome twice.
  - The commit message says the example "no longer puts an outcome in prose", and that is false of this text.
  - Request: end sentence 1 at the reason ("The pool opens at startup, so the lazy open on first use is unnecessary."). Leave the failure to the User-visible line.
- **Finding 2 (substantive), `SKILL.md:93-96`.**
  - The text says "A predicted failure is not known, and neither is the absence of one." Two sentences later: "Where the defect has no symptom by construction (a leak on an error path with nothing logged), say so."
  - A leak with nothing logged is exactly a case where the absence is not known by construction. A leak eventually shows up as exhaustion. A reader cannot tell when stating an absence is allowed.
  - The commit message says the earlier "no failure observed" wordings were the failure being fixed.
  - Request: give a by-construction example whose absence is provable (a check that runs before any caller sees the value, a path no caller reaches). Or say outright that the clause covers only a defect that cannot reach a caller.
- **Finding 3 (taste), `SKILL.md:81` table cell.** The "Skip when" column now also holds "for a defect an audit or a code reading found, the body names what found it". That is not a skip: the slot is written, as one sentence. A reader parses the cell twice. I prefer moving it to the paragraph below the table, where it already is.
- Terms: none coined. "Derived", "audit" and "translation" are ordinary senses. "Translation" is defined in the same paragraph by its examples.
- Narration (`now`, `no longer`): none added outside the examples. `README.md`'s "A defect that an audit found" omits "or a code reading", but that is not a claim a reader would act on wrongly.
- Section references checked: `§5` (identifiers a reader greps), `§2` (What slot), `§7` (the pointer), and the "User-visible changes" slot name all exist and fit.

### Item 2: claimed cases covered
Analogue: the cases the commit message says it covers, against the section that handles each.

| Claim | Where handled |
| --- | --- |
| Slot 2: audit or code-reading defect named by its source; changelog names the condition alone | `:81`, `:91-96`, `:475`, checklist `:803-806` |
| "Say so" kept for a defect with no symptom by construction | `:94` (see Finding 2) |
| Derived consequence only when traced, marked derived | `:98-101`, checklist `:804` |
| What slot: hunk translation, identifiers named once, §7 pointer | `:340-359`, `:763`, checklist Translation |
| Rejected alternative: a fact about the merged code | `:371-373`, checklist Alternatives |
| Open questions answered, kept in Scope, or dropped | `:81` table slot 5, `:458-465`, checklist Discussion |

- Every claim has a section and a checklist item. The commit message's "§2 asks for 'what changed that the diff does not show'" is present at `:288`.
- No commands are told to run.
- Hunks beyond the claim: none. The version bumps to 1.4.0 are claimed by the commit's package surface (it is a new-rule release). I checked all three pins, and they agree: `apm.yml`, `agent-packages/.../apm.yml`, and `.claude-plugin/marketplace.json:291`.
- Detection of the new rules:
  - The checklist reaches each rule.
  - The Translation checklist is "delete each sentence of the What slot in turn; where the diff still says it, leave it deleted". That is weaker than the rule on one input: a sentence that carries a reason plus an edit. The rule says to keep the reason (README: "its reason stays"). The checklist, followed literally, deletes the whole sentence. The *After* example's second sentence ("used sendWithRetry only to reopen a closed pool; … it sends directly") has exactly this shape. This is a taste finding: the checklist should say "delete the part the diff says, keep the reason".

### Item 3: boundaries, partitions, and the negative control
Analogue: partitions are the cases the change claims. The control is the input where the new rule is noise. Table of added instructions:

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:91` and `:81` and `:475` "name what found it and end the sentence there" / "the condition alone" | An audit or code reading found the defect, and a user later hit it or a test reproduced it with a diagnostic | "An audit found this." The reproduced diagnostic is dropped, though `:81` asks for the diagnostic quoted as a literal and R3 greps for it | "only where no symptom was observed" |

Added instructions: 6, one row. Not findings: `:98` (derived consequences are written only when traced, so the instruction ends where there is no trace), `:371` (applies only when a rejected alternative is written), `:458` (the Scope slot is absent from a body that §4 rule 5 makes a commit body, per the checklist at `:822`), `:340` (a one-hunk change with a decision-bearing value is kept by the rule at `:361`, "Keep a specific value").

- **Finding 4 (substantive), the row above.** The rule fires on "an audit or a code reading found it" and ignores whether the symptom was also observed. The request is the condition "only where no symptom was observed; where one was, quote it". Apply it in all three places: `:81`, `:91`, and the changelog row `:475`.
- Evidence for the rules: the commit message reports blind-draft counts. It has a positive arm (the symptom now appears or is absent as asked). It states no negative-control arm for the symptom rule, meaning an input where the rule is noise, such as a defect with an observed diagnostic. That gap is Finding 4, seen from the evidence side. For the open-question rule it says the current wording was not re-run.
- Pre-existing state: the package is installed over 1.3.0. Nothing is migrated, and the version bump is the only change.

### Item 3a: level, placement, and the environment
Analogue: file placement and registration.
- The edits sit in the existing SKILL.md sections, not in new files. Registration entries are the three version pins (checked above); the repository's own gate was not run. `research/change-description-authoring/` has no cases for this change, and the commit says so.
- The apm-authoring rule *One canonical example per concern* is met: the Before/After pairs are labeled as before and after. The example after rule 2 is the slot-2 one: Finding 1 above.
- None other.

### Item 4: names by content, not by position
Analogue: the change's headings, cross-references, and case names.
- None. The new checklist items are named by content (Translation, Discussion, Alternatives). The new text refers to "§2, the What slot" and "slot 2", which are content-bearing, not ordinals.

### Item 5: the failure report
Analogue: the rules' detections.
- Every new rule is reached by a checklist item (Symptom, Translation, Alternatives, Discussion). Symptom detection ("does the sentence end at what found it?") detects the rule it is attached to.
- The Translation detection is weaker than its rule, as noted under Item 2 (taste).

### Item 6: what the writer says it verified
- The commit message states blind-draft counts. They are the evidence that the rules change output. They are not reproducible from the repository, since there are no cases under `research/` (the commit says so).
- The *Before/After* pairs: I applied the rewritten rules to both. The *After* of the What example fails the skill's own rule about prose outcomes (Finding 1). The *After* of the slot-2 example passes.
- No exemplar that passes and bad case that fails is named for the open-question rule.

### Item 7: siblings of the change
- Sets: no member added to a set. The slot counts are unchanged ("Five slots", "Six slots").
- Texts stating the old behavior:
  - The slot 2 "no observable symptom" wording had other hits: only in `research/phase3_result.md:410,457`. That file is a historical research record and is not a sibling.
  - The checklist Symptom item was updated.
  - The pull-request "Why" row (`:195`) says "the symptom" without the audit-found carve-out. It reaches it through "slots 1 and 2 are the commit body's slots", and the checklist covers it. That is a taste finding, not requested.
- Version pins: three places agree on 1.4.0. The lines at `apm.yml:54` and `marketplace.json:57` show 1.3.0 for a different package.

### Item 8: cases added at one site
- Member: the slot 2 symptom rule. Commits that changed it, counted by `git log -S`: `d24e01d` (the "no observable symptom" wording) and `4f69810` (this change). Fewer than three changes, so `none`: the branch has too few changes to show the pattern. The What-slot translation rule and the open-question rule are first added here.

### Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The *After* What-slot example states an outcome in prose, then says the outcome goes on its own line | Substantive | `SKILL.md:296-299`, `:358-360` | 1 |
| "The absence is not known" contradicts "say so" for a no-symptom defect; the leak example is not provably symptomless | Substantive | `SKILL.md:93-96` | 1 |
| Audit-found rule drops an observed symptom (row in the instructions table) | Substantive | `SKILL.md:81`, `:91`, `:475` | 3 |
| The audit-found clause sits in the "Skip when" column although it is not a skip | Taste | `SKILL.md:81` | 1 |
| The Translation checklist deletes a sentence that carries a reason, against the rule's "its reason stays" | Taste | `SKILL.md:` Translation item (checklist) | 2, 5 |

No check the form asks for was left undone, except the drift script's per-member output, which cannot parse Markdown.
