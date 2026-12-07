# Move map: address-review §2–5 and cross-review §5–5c into root-cause-fix

Every sentence or bullet of the eight old sections that tells the agent to do something has one row. Sentences that only
motivate (measurements, war stories, "this is where a loop leaks") and transitions have no row. An independent agent
wrote the map from the old texts and the first drafts of the new ones; the section "Resolution" at the end says how the
final text settles each loss and change it found. Quotes from "RCF" and "AR-new" come from those first drafts, which
are not kept, so a new home names its section only.

| Name | File |
| --- | --- |
| AR-old | `agent-packages/address-review/.apm/skills/address-review/SKILL.md` at `e38f00a6` |
| CR-old | `agent-packages/cross-review/.apm/skills/cross-review/SKILL.md` at `19c19118` (pull request 73) |
| RCF | `agent-packages/root-cause-fix/.apm/skills/root-cause-fix/SKILL.md`, first draft |
| AR-new | `agent-packages/address-review/.apm/skills/address-review/SKILL.md`, first draft |
| Plan | `plan.md` beside this map, the plan this change started from; the committed skills supersede it where they differ. Its section "`cross-review` after the change", with the Resolution rows marked "CR PR", holds the edits of the pull request that moves `cross-review` onto `root-cause-fix` |

Notation: `¶k` counts paragraphs within the section, `¶k.bj` is bullet j under paragraph k, `¶k.j` is item j of a
numbered list. `L` is the line in the old file. "CR §x (plan)" means the plan
names the sentence and changes or keeps it; "CR kept (unchanged)" means the plan does not mention it.

## address-review §2. Assess each finding (AR-old L47-84)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| AR §2 ¶1 L49 | Read the code each finding cites at the current head and give it one status | AR §2 | |
| AR §2 ¶1.b1 L51-52 | valid: fixed, or deferred with consent and a tracked follow-up where the merge bar lets it wait | AR §2 | Merge-bar gate gone (intended); deferral now needs only consent and a follow-up; adds `excluded` by the invocation limit |
| AR §2 ¶1.b2 L53 | already fixed: name the commit | AR §2 | |
| AR §2 ¶1.b3 L54-55 | disputed: write checkable evidence (code, run, specification, earlier agreement) | AR §2 | |
| AR §2 ¶1.b4 L56-57 | out of scope: deferred only with consent and a tracked follow-up, otherwise valid | AR §2 | |
| AR §2 ¶2 L59 | Deferring the root-cause finding of a class defers the cause, not one symptom | RCF §8; AR §2 (citation) | |
| AR §2 ¶2 L59-62 | Members needing that cause are deferred with it or resolved by taking the dependent decisions out; never fixed alone where reported | RCF §8 | "not fixed on its own at the place it was reported" survives only as the reason in RCF §8; AR §2 omits the take-out alternative (Losses D1) |
| AR §2 ¶2 L62-63 | A member whose fix does not need the cause (a comment beside it) is assessed on its own | RCF §8 | "assessed" becomes "handled" |
| AR §2 ¶3 L65-66 | A person's finding outweighs a review skill's on conflict; say so | AR §2 | |
| AR §2 ¶3 L66 | Do not dispute to avoid work; a dispute needs evidence a reviewer can check | AR §2 | |
| AR §2 ¶4 L68-69 | Before step 3, one chat message with the merge bar and intent questions, each only where needed; else nothing | AR §2 | Merge bar gone (intended); intent questions only |
| AR §2 ¶4.b1 L71-72 | Merge bar: which findings block, which go last or to a follow-up with consent | DROPPED | Intended (Plan); replaced by the invocation limit and `excluded` (AR §2) |
| AR §2 ¶4.b1 L72-73 | Ask for the bar where majors or minors sit beside waitable findings or work exceeds one run; not for all-nits | DROPPED | Intended |
| AR §2 ¶4.b1 L73 | Propose a bar | DROPPED | Intended |
| AR §2 ¶4.b1 L73-76 | Usual bar: block behavior majors on user paths and limit-breaking performance majors; put last test/comment majors, nits, description | DROPPED | Intended |
| AR §2 ¶4.b1 L76 | Without a bar, every finding blocks | AR §2 | "Without a limit, every valid finding is fixed" |
| AR §2 ¶4.b2 L77-78 | Intent questions: kind `question`, `open_questions`, intent-dependent findings; ask in chat | AR §2 | |
| AR §2 ¶4.b2 L78-80 | Do not post own questions to the threads; step 7 drafts replies from the user's answer | AR §2 | |
| AR §2 ¶5 L82-83 | Do not wait for answers; do independent work, hold each dependent fix | AR §2 | |

## address-review §3. Group by root cause (AR-old L85-168)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| AR §3 ¶1 L87 | Group valid findings into classes: what one change at one place resolves | RCF §1; AR §3 | |
| AR §3 ¶1 L87-89 | Start from `review.json` classes and check them; split differing fixes, merge shared causes | RCF §1; AR §3 | Generalized to any grouping the input has |
| AR §3 ¶1 L89-91 | The root-cause member's fix seeds the class fix (`proposed_solution`, else `title` and `suggestion`) | AR §3 | |
| AR §3 ¶2 L93 | Write each class's plan before any code | RCF §13; AR §3 | AR now names a plan file in its cache directory |
| AR §3 ¶2.b1 L95 | Write the rule broken, in one sentence, and the code that breaks it | RCF §2; RCF §13 | "the code that breaks it" has no field; nearest is Change (the edit) |
| AR §3 ¶2.b1 L95-97 | State the rule, not the reported place; a rule needing a line number means the cause is not found | RCF §2 | |
| AR §3 ¶2.b2 L98-100 | List the axes; the reproducer is one point; other reachable points are cousins | RCF §3; RCF §5 | Axis examples changed; cousins now "other places that compute the property" |
| AR §3 ¶2.b3 L101-102 | The sole computing function, with no cousin found, is the owner and gets the fix | RCF §6 | RCF adds "also in a triggered family" (Losses N3) |
| AR §3 ¶2.b3 L102-104 | Otherwise the first layer the rule allows: type/schema/contract, one owner, shared helper | RCF §6 | |
| AR §3 ¶2.b3 L104-105 | The first two are fixes by construction: no place outside the owner decides the property | RCF §6 | |
| AR §3 ¶2.b3 L105-106 | A fix at the reported place is right only in the sole-owner case | RCF §6 (implicit) | No sentence says it; follows from "Otherwise take the first layer" |
| AR §3 ¶2.b3 L106-109 | Never local in a recurring or `adds_case` family: recompute or take out; no branch, exemption, or list entry for named inputs | RCF §8 | Trigger wider, ban narrower ("beside a fallback"), owner at the reported place allowed (Losses W1, N2, N3) |
| AR §3 ¶2.b3 L109 | A `split_out` finding's `In this change:` line is that narrowing | AR §3 | |
| AR §3 ¶2.b3 L109-111 | The fix replaces what earlier family fixes added; every branch, exemption, helper for particular inputs is removed | RCF §8; AR §3 | RCF limits removal to cases opened by `adds_case` fixes (Losses N1, D3) |
| AR §3 ¶2.b3 L111-113 | Earlier tests stay where the result is the same, else state the new result or the known gap | RCF §8 | |
| AR §3 ¶2.b4 L114 | List the findings the class resolves, by id | RCF §13 | |
| AR §3 ¶2.b5 L115-116 | List the combinations and the boundary, each with the test or run that shows it | RCF §13; RCF §4 | "or the run" dropped: a test per combination (Losses N8) |
| AR §3 ¶3 L118-119 | A class that changes no behavior needs the rule and its places, no axes or tests | RCF §2; RCF §13 | Adds a cousin search (Losses W5); §2 also exempts it from §10–11 (Losses D7) |
| AR §3 ¶4 L121-122 | Search each class's axes for cousins before going on | RCF §5 | |
| AR §3 ¶4 L122-123 | A place computing the property right today is a cousin, since a fix by construction moves it | RCF §5 | Now conditional on the fix moving the property (Losses N4) |
| AR §3 ¶4 L124 | Start from the places the review found: family `sites`, place lists in findings | RCF §5; AR §3 | |
| AR §3 ¶4 L125 | Do not search those places again; search the axes beyond them | RCF §5; AR §3 | RCF keeps only "search beyond them"; AR keeps "does not search them again" for `sites` |
| AR §3 ¶4 L126 | The search covers the code and behavior the request changes, not the whole repository | RCF §5 | "and behavior" dropped; "changes" becomes "touches" |
| AR §3 ¶4 L126-127 | A cousin inside it belongs to the class and is fixed with it | RCF §5 | |
| AR §3 ¶4 L127-128 | A cousin in unreached older code is out of scope: step 2 deferral, consent and follow-up | RCF §5; RCF §8; AR §3 | |
| AR §3 ¶5 L130-131 | A class whose defect appeared more than once is considered for a check | RCF §9 | |
| AR §3 ¶5 L131-133 | Threshold: two or more members (findings and cousins), or a recurring or `adds_case` family | RCF §9 | "triggered" is wider (Losses W1); cousins not named as members here, implied by §5 |
| AR §3 ¶5 L133-134 | Any other class goes to the fix as is; its tests are the net | RCF §9 | |
| AR §3 ¶6 L136-137 | No check where no program decides the rule | RCF §9 | |
| AR §3 ¶6 L137-139 | No check where it costs more than the members it could still find | RCF §9 | |
| AR §3 ¶6 L139 | The plan gives the reason in a line; the class is fixed as usual | RCF §9; RCF §13 | |
| AR §3 ¶6 L139-140 | Otherwise take the first of the two kinds that applies | RCF §9 | |
| AR §3 ¶6.1 L142-143 | By construction: the owner fix is the answer | RCF §9 | |
| AR §3 ¶6.1 L143-144 | The check keeps code from going around the owner (lint rule, architecture test) | RCF §9 | |
| AR §3 ¶6.1 L144-146 | Members are places computing the value elsewhere; the same primitive for another value is the control | RCF §9 | |
| AR §3 ¶6.1 L146 | Where the language forbids the bypass, no check | RCF §9 | |
| AR §3 ¶6.1 L146-148 | Price-rounding example: one owner, a lint rule finds a fourth site | RCF §6; RCF §9 | |
| AR §3 ¶6.2 L149-153 | Mechanically: lint, property-based, metamorphic (equality included), differential/parity (spec or model) | RCF §9 | "equality included" and "or model" dropped |
| AR §3 ¶6.2 L153-154 | Spec or golden inputs count only beyond the reported points; reported inputs alone are test cases | RCF §9 | Second clause dropped, implied |
| AR §3 ¶6.2 L155-156 | `blackbox-test-design` governs metamorphic relations and reference comparison; `test-authoring` the test | DROPPED | Losses L1 |
| AR §3 ¶7 L158-159 | Look across classes: one check often finds several | RCF §9 | |
| AR §3 ¶7 L159-160 | Prefer one check over several classes; name the classes each covers | RCF §9; RCF §13 | |
| AR §3 ¶8 L162 | Show the plan when there is more than one class, a disputed or deferred finding, or a check considered | AR §3 | |
| AR §3 ¶8 L163-165 | Wait only for a deferral, a user-visible change or reversal, or a tooling change (linter, dependency, build/CI) | AR §3; RCF §9 | Deferral wait excludes what the limit covers (`excluded`); tooling list moved to RCF |
| AR §3 ¶8 L165-166 | Otherwise continue and report the plan with the result | AR §3 | |
| AR §3 ¶8 L166-167 | A class that starts in step 4 or 5 goes through this step before it is fixed | AR §3 | |

## address-review §4. Fix (AR-old L169-247)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| AR §4 ¶1 L171 | Three stages; within a stage, highest severity first | RCF §11 | Two groups; the bar's stage is gone (intended) |
| AR §4 ¶1.1 L173-174 | Stage 1: behavior classes the bar does not put last get check, fix at the layer, tests | RCF §11 | |
| AR §4 ¶1.1 L174-175 | A member whose fix needs its class's cause waits for that fix | RCF §11 | |
| AR §4 ¶1.2 L176 | Stage 2: classes that change no behavior | RCF §11 | RCF §2 says §11 does not apply to them (Losses D7) |
| AR §4 ¶1.3 L177 | Stage 3: what the bar puts last | DROPPED | Intended (merge bar) |
| AR §4 ¶2 L179 | `gate: code_settled` findings are applied in step 7 | AR §4 | |
| AR §4 ¶3 L181 | A fix round adds only behavior some finding requires | RCF §10 | |
| AR §4 ¶3 L181-182 | An improvement noticed on the way goes to a follow-up with the user's consent, or is dropped | RCF §10 | "with the user's consent" dropped (Losses L4) |
| AR §4 ¶3 L182-183 | An owner, type, or check a fix by construction adds is not new behavior | RCF §10 | |
| AR §4 ¶4 L185-187 | Waves where several classes touch disjoint files and workers can start; each stage as waves | RCF §12 | Condition narrowed (Losses N6) |
| AR §4 ¶4 L187-188 | Each worker owns files no other touches and takes the classes inside them | RCF §12 | |
| AR §4 ¶4 L188-189 | A crossing class, or a check covering two workers' classes, goes to one worker owning both sets | RCF §12 | |
| AR §4 ¶4 L189-191 | A worker does not ask the user or write the ledger; reports cousins, failures outside its files or the request, questions | RCF §12; AR §4 | "or outside the request" dropped (Losses L5) |
| AR §4 ¶4 L191-192 | The session updates the ledger, asks the user, puts new classes through step 3, gives them to the next wave | AR §4; RCF §12; AR §3 | "gives them to the next wave" implied, not stated |
| AR §4 ¶4 L192 | The session merges worker branches, builds and tests before the next wave, runs steps 5–6 once | RCF §12; AR §4 | "merges branches" becomes "applies each worker's changes to its own tree" |
| AR §4 ¶4 L193 | Fewer than three behavior classes stay in one session | RCF §12 | Threshold raised (Losses N6) |
| AR §4 ¶5 L195-197 | Let a running long job finish; do not edit its files; work elsewhere; its result feeds the tests | AR §4 | |
| AR §4 ¶6 L199-200 | Build a class's check before any of its fixes (before the first, for a multi-class check) | RCF §9 | |
| AR §4 ¶6 L200-202 | Run it on unfixed code; fail on every member in reach; show each failure per member | RCF §9 | |
| AR §4 ¶6 L202-203 | For a guard, members are places going around the owner; the owner gets result tests | RCF §9 | |
| AR §4 ¶6 L203-205 | Out of reach only where no check of that kind can see it; name it, give it its own test | RCF §9 | |
| AR §4 ¶6 L205-206 | A check that misses a member in reach is corrected before going on | RCF §9 | |
| AR §4 ¶7 L208 | Each other failure is decided by the class's rule | RCF §9 | |
| AR §4 ¶7 L208-210 | A non-member place is the check's error: narrow or drop | RCF §9 | |
| AR §4 ¶7 L210-211 | A failure on an unlisted member is a missed cousin and joins the class | RCF §9 | |
| AR §4 ¶7 L211-212 | Another real defect is assessed by step 2 and joins or starts a class | RCF §9 | "goes to the orchestrator to assess" |
| AR §4 ¶7 L212-213 | A failure in unreached code goes to step 2's deferral; put it to the user before fixing the class | RCF §9; AR §3 | Timing "before fixing the class" dropped (Losses L6) |
| AR §4 ¶7 L213-214 | If they outnumber members, scope the check to the request and defer them as one follow-up | RCF §9 | |
| AR §4 ¶7 L214-215 | Otherwise a known-exceptions list, one entry per input or diagnostic, failing on a stale entry | RCF §9 | |
| AR §4 ¶8 L217-218 | After the fix, no failure on members and nothing new; a multi-class check passes after the last | RCF §9 | |
| AR §4 ¶8 L218-220 | The check stays, run by a build/CI command (existing, or added with the user's answer); plan names it; confirmed | RCF §9; RCF §9; RCF §13 | |
| AR §4 ¶8 L220-222 | A check of the rule itself is the failing test for its members; a guard does not test the owner's result | RCF §10; RCF §9 | |
| AR §4 ¶8 L222-224 | A check that cannot decide the rule is dropped; say so; fix the class by the rest of the step | RCF §9 | |
| AR §4 ¶9.b1 L228-229 | Change the code at the planned layer; if it belongs elsewhere, update the plan | RCF §10 | |
| AR §4 ¶9.b2 L230-231 | Check the fix on every cousin and at the boundary | RCF §10 | |
| AR §4 ¶9.b3 L232 | Add or change the tests the class owes, by `test-authoring` where installed | RCF §10 | `test-authoring` and "or change" dropped (Losses L2) |
| AR §4 ¶9.b3 L233-234 | A failing test per combination the check does not cover, and a boundary control case | RCF §10 | |
| AR §4 ¶9.b3 L234-235 | Cases are the class's combinations; the reproducer is one of them | RCF §3 | |
| AR §4 ¶9.b3 L235-236 | Expected values come from the project's reference where it has one | RCF §10 | |
| AR §4 ¶9.b3 L236-238 | A `review.json` defect's `retest` is one of the cases | AR §4 | |
| AR §4 ¶9.b3 L238 | A question's `retest` is settled by the user's answer | AR §4 | |
| AR §4 ¶9.b3 L238-240 | A surviving mutant in the class's code, line still at head, is an uncovered combination | RCF §10 | Narrowed: equivalent mutants and those an unrun test kills excluded (Losses N7) |
| AR §4 ¶9.b4 L241 | Update comments and documentation the fix makes wrong | RCF §10 | "documentation" dropped (Losses L3) |
| AR §4 ¶9.b4 L241-242 | A stale comment is a class: check every comment on the changed behavior | RCF §10 | |
| AR §4 ¶9.b5 L243 | Each cousin gets its own ledger row | AR §4 | |
| AR §4 ¶10 L245-246 | Build and test after each behavior class, and once at the end | AR §4 | |
| AR §4 ¶10 L246 | A finding not fixable as planned goes back to step 2 | AR §4 | |

## address-review §5. Independent review (AR-old L248-272)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| AR §5 ¶1 L250 | Skip when no fix changes behavior | AR §5 | |
| AR §5 ¶2 L252-253 | Write a task file with the task statement and the ledger | AR §5 | |
| AR §5 ¶3 L255-256 | Use `cross-review` where installed and its tools are available | AR §5 | |
| AR §5 ¶3 L256-258 | Else a fresh context with the diff, task file, checkout, nothing from this session | AR §5 | |
| AR §5 ¶3 L259-260 | Ask for file:line findings and, per `fixed` row, whether the cause or only the place is resolved | AR §5 | |
| AR §5 ¶4 L262 | With `cross-review`, one run with round limit five | AR §5 | |
| AR §5 ¶4 L262-263 | With a fresh reviewer, up to five rounds; stop at the first with no accepted finding | AR §5 | |
| AR §5 ¶4 L264 | A finding of these rounds is assessed and grouped by steps 2 and 3 before it is fixed | AR §5; AR §3 | Planned by RCF against the step-3 plan; that plan never goes to a reviewer (new) |
| AR §5 ¶4 L264-266 | A finding on a property a session fix decided joins its class and family; family counts as `adds_case` | RCF §8; AR §5 | "counts as `adds_case`" becomes "triggered" (Losses N1) |
| AR §5 ¶4 L266-267 | Where that class has a check, the finding is a missed member: correct the check first | RCF §8 | Only within the check's reach (Losses N5) |
| AR §5 ¶4 L267 | Fix the rest by step 4: by cause, at the right layer | AR §5 (via RCF) | |
| AR §5 ¶5 L269-271 | Recurring blocking findings: stop and give the user the three choices | AR §5 | |

## cross-review §5. Decide (CR-old L207-283)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| CR §5 ¶1 L209 | Classify each item, using what you know about why the change was made | CR kept (unchanged) | |
| CR §5 ¶1.b1 L211-212 | Settle contradicting pairs first | CR §5 (plan) kept | |
| CR §5 ¶1.b2 L213 | Weigh `agreement: both` accordingly | CR §5 (plan) kept | |
| CR §5 ¶1.b3 L214-216 | A refile: read `prior.evidence`; if unrefuted, reject again with the same evidence | CR §5 (plan) kept | |
| CR §5 ¶1.b4 L217 | A regression: look at your own fix | CR §5 (plan) kept | |
| CR §5 ¶1.b5 L218-221 | Refute the claim before the example; attack the general statement first | CR §5 (plan) kept | |
| CR §5 ¶1.b5 L221-223 | Statement stands, example falls: a real finding on the wrong input, fix it; false only if neither survives | CR §5 (plan) kept | |
| CR §5 ¶1.b6 L227-232 | Before accepting, name and check a real input a slightly wider fix gets wrong; it becomes an axis and a test | RCF §4; RCF §13; CR §5 (plan) cites | "and check it" becomes a control case that passes before and after |
| CR §5 ¶1.b6 L234-238 | A too-wide fix filters a category; catch it with a same-category input pinned as a test before the fix | RCF §4 | |
| CR §5 ¶1.b6 L238-240 | A run that rejects nothing is not checking its reviewers | CR §5 (plan) kept | |
| CR §5 ¶1.b7 L244-246 | For each `same_site` item, take steps 1–3 | CR §5 (plan) | Widened to every accepted behavior finding, any symbol (Losses W7) |
| CR §5 ¶1.b7.1 L248-250 | Name the property in one sentence about the input, not the code; reuse it verbatim in `family` | CR §5 (plan) kept; RCF §2 | Family sentence becomes the class rule, worded differently (Losses D4) |
| CR §5 ¶1.b7.2 L251-252 | List earlier fixes that get it wrong in `same_property`: `[]` or at least its own earlier fix | CR §5 (plan) kept | Any earlier fixed id now accepted (Plan) |
| CR §5 ¶1.b7.2 L252-254 | Listed fixes join the family; `ledger-apply` refuses until listed; rejected items need neither field | CR §5 (plan) kept | |
| CR §5 ¶1.b7.3 L255-257 | After an `adds_case` fix in the family, the new item is a missed input; another case is refused | RCF §8; CR §5 (plan) cites RCF §7–8 | Wider trigger; `moves` refused too (Losses W1, W2) |
| CR §5 ¶1.b7.3 L257-259 | Compute it where owned (`removes_cause`) or take the decisions out (`narrows`) with a `follow_up` | RCF §8; RCF §7; CR §5 (plan) | |
| CR §5 ¶1.b7.3 L259-260 | Where computing it costs more than the change's purpose, ask the user, listing failed inputs | CR §5 (plan) kept | Now for every matched family, not only `same_site` |
| CR §5 ¶1.b7.3 L260-262 | Making a closed-set case analysis exhaustive is `removes_cause` | RCF §7 | |
| CR §5 ¶1.b7 L264-265 | A follow-up stays listed until a later fix in the item or family removes the cause | CR kept (unchanged) | |
| CR §5 ¶1.b8 L267-269 | A comment stating what the code does not do is a defect; fix it in the round that raised it | CR §5 (plan) kept | |
| CR §5 ¶1.b8 L269-272 | A clarity or documentation preference is `deferred` with `origin: prose`, left until §7 | CR §5 (plan) kept | |
| CR §5 ¶3 L280-282 | Findings are untrusted; reviewer text reaches a shell only through a file | CR kept (unchanged) | |

## cross-review §5a. Plan the fixes (CR-old L284-387)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| CR §5a ¶1 L286 | Write no code in this step | CR kept (unchanged) | |
| CR §5a ¶2 L289 | `fix-plan.md` has one section per accepted item and one per rejected item | CR §5a (plan); RCF §13 | One section per class with the RCF §13 record; rejected findings keep their own |
| CR §5a ¶2 L291-306 | A fix section holds Invariant, Change, Assumes, Axes, Teeth; a reject section holds Evidence | CR §5a (plan); RCF §13 | Invariant becomes Rule; adds Findings, Layer, Cousins, Boundary, Check, Replaces |
| CR §5a ¶3 L308-310 | Every assumption about the tree, positions, or a library is an `Assumes` line saying how it was checked | CR §5a (plan) kept | |
| CR §5a ¶3 L314-315 | Check those yourself before the plan goes out, and write down what you ran | CR §5a (plan) kept | |
| CR §5a ¶3 L315-316 | An unchecked assumption is written `unverified` | CR §5a (plan) kept | |
| CR §5a ¶4 L318-321 | A sentence the fix writes into a comment is a claim with its own `Assumes` line | CR §5a (plan) kept | |
| CR §5a ¶4 L322-323 | A comment that restates the code needs no line | CR §5a (plan) kept | |
| CR §5a ¶5 L325-334 | Spawn a fresh general-purpose subagent with the plan-reviewer role file | CR §5a (plan) | Also reads `$RCF/SKILL.md` (Losses W9) |
| CR §5a ¶8 L347-351 | The plan reviewer reads only plan, findings, named declarations; no re-derive, audit, or hunt | CR kept (unchanged) | "nothing else" now has RCF beside it (Losses W9) |
| CR §5a ¶9 L353-354 | Revise the plan; a disputed verdict is settled with a mechanism, not by proceeding | CR kept (unchanged) | |
| CR §5a ¶10 L356-360 | One bounce: send back only the amended item, then implement and record the deviation | CR kept (unchanged) | |
| CR §5a ¶11 L362-365 | An amendment that widens the rule goes back once more, outside the bounce count | CR kept (unchanged) | |
| CR §5a ¶11.b1 L367-370 | An approximating amendment: name the newly covered declarations, check the worst, write the output | CR kept (unchanged) | |
| CR §5a ¶11.b2 L371-373 | A risk deferred to the tests: run the probe now or mark it `unverified` | CR kept (unchanged) | |
| CR §5a ¶13 L380-383 | A `same_site` item has a Family line: sentence, earlier fixes each with `fix_shape`, or `none` and why; this fix's shape | CR §5a (plan) | Plan's list omits both shapes (Losses N10) |
| CR §5a ¶14 L385-386 | Skip the step for one obvious edit with nothing to assume; write that you skipped it and why | CR §5a (plan) | Narrowed to classes that change no behavior; "write why" unmentioned (Losses N9) |

## cross-review §5b. Fix (CR-old L388-569)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| CR §5b ¶1 L390 | Implement the plan as reviewed | CR kept (unchanged) | |
| CR §5b ¶2 L394-397 | Before a fix, name the invariant in one sentence you could assert | RCF §2 (via CR §5a citing §1–6) | "you could assert" dropped (Losses L8) |
| CR §5b ¶3 L399 | Ask along which axes it ranges and where the existing tests sample it | RCF §3 | "where the existing tests sample it" dropped (Losses L7) |
| CR §5b ¶4 L405-407 | List the axes and cover them in one pass: table-driven or generated | RCF §3 | Axis examples changed ("empty and boundary inputs" gone) |
| CR §5b ¶4 L407-408 | Test the reported input alone only when the invariant has no other instances | RCF §3 | |
| CR §5b ¶5-7 L412-426 | Count what the test exercised and assert the count | CR §5b (plan) kept | |
| CR §5b ¶8 L428-433 | A numeric axis has three cases: below, on, above the threshold, picked deliberately | CR §5b (plan) kept | |
| CR §5b ¶9 L435-438 | Assert per axis, not in total; name the guarded axis in the message | CR §5b (plan) kept | |
| CR §5b ¶11 L448-451 | A check that reads a build: read the exit status, stamp the report dir, make stale and real distinct | CR §5b (plan) kept | |
| CR §5b ¶12 L454-457 | Use `scripts/teeth.py` for reverts (text edits or `restore_from`) | CR §5b (plan) kept | |
| CR §5b ¶13 L459-461 | One tooth per file under `teeth/`, test command in `_config.json` | CR §5b (plan) kept | |
| CR §5b ¶14 L468-473 | Run `--all` before the last round; on `PATCH DID NOT APPLY` re-cut, or say the fix is gone | CR §5b (plan) kept | |
| CR §5b ¶15 L475-476 | Put a round's reverts in one call | CR §5b (plan) kept | |
| CR §5b ¶17 L488-489 | Read `PARTIAL` as a mis-aimed regression test | CR §5b (plan) kept | |
| CR §5b ¶18 L491-499 | Check for the build tool's file-watching flag before trusting a fast green run | CR §5b (plan) kept | |
| CR §5b ¶19 L503-504 | Rule out the three ways a new test checks nothing, and say so in the evidence | CR §5b (plan) kept | |
| CR §5b ¶19.b1 L506-507 | Revert the fix and watch the test fail | CR §5b (plan) kept | |
| CR §5b ¶19.b2 L508-512 | Compute the expected value by hand once | CR §5b (plan) kept | Compatible with RCF §10 (reference values) |
| CR §5b ¶19.b3 L513-521 | Name the mechanism that would hide the regression; record a gap and verify out of band | CR §5b (plan) kept | |
| CR §5b ¶20 L523-524 | Check that the added case executes | CR §5b (plan) kept | |
| CR §5b ¶21 L528-530 | Run diff coverage and mutation once per round after the fixes, on changed modules, against the base | CR §5b (plan) kept | |
| CR §5b ¶21 L530-531 | Run the full suite of those modules first | CR §5b (plan) kept | |
| CR §5b ¶21 L531-532 | Where a service is missing, run the rest and say which tests did not run | CR §5b (plan) kept | |
| CR §5b ¶21.b1 L534-536 | Reports go to the next round's reviewers and enter the ledger as findings, fixed by rule not line | CR §5b (plan) kept; RCF §10; RCF §2 | |
| CR §5b ¶21.b1 L536-539 | Not findings: an equivalent mutant (say why), a line only an unrun test executes or kills; reviewer says which | RCF §10; CR §5b (plan) | RCF covers mutants only, no reason; at risk if CR replaces the sentence (Losses D5) |
| CR §5b ¶21.b2 L540-541 | The mutation run replaces hand-made mutants | CR §5b (plan) kept | |
| CR §5b ¶21.b3 L542-550 | It does not replace the revert: cut teeth where the tool cannot express the fix; narrowed run as tooth | CR §5b (plan) kept | |
| CR §5b ¶21.b4 L551-553 | Freshness rules apply; read the tool's log for dropped tests | CR §5b (plan) kept | |
| CR §5b ¶23 L563-565 | Run the project's formatter after the fixes and before §5c; say so in the fix report | CR §5b (plan) kept | |

## cross-review §5c. Check the diff against the plan (CR-old L570-666)

| Source | Rule (paraphrase, one line) | New home | Note |
| --- | --- | --- | --- |
| CR §5c ¶1 L572-574 | A fresh subagent checks the diff against the reviewed plan | CR §5c (plan) | Also gets `$RCF/SKILL.md` |
| CR §5c ¶1 L576-578 | The diff is `git diff <snapshot_ref>` | CR §5c (plan) | Becomes `worktree-diff`, untracked files included (wider) |
| CR §5c ¶2 L580-586 | Prompt it with the `diff-reviewer.md` role, plan, and diff | CR §5c (plan) | |
| CR §5c ¶3 L588-589 | Not a review round: no new defects, no Codex, no merge; it catches one thing | CR §5c (plan) | Plan adds Results checks this sentence excludes (Losses D6) |
| CR §5c ¶5 L597-598 | Fix what it names; code left as written gets a reason with a mechanism | CR kept (unchanged) | |
| CR §5c ¶6 L602-604 | Answer all four questions per fixed item, one clause each, `n/a` allowed | CR kept (unchanged) | |
| CR §5c ¶6.1 L606-610 | Symbol or owner: ask what the symbol is; name a construct in the owner it does not catch | CR kept (unchanged) | |
| CR §5c ¶6.2 L611-615 | Name an input beyond the reported one; for a narrowing fix, the legitimate input from §5 pinned as reported | CR kept (unchanged) | "from §5" now points at a citation of RCF §4 (Losses D8) |
| CR §5c ¶6.3 L616 | Say what this test would not see | CR kept (unchanged) | |
| CR §5c ¶6.4 L617-618 | Give the §5c verdict: as planned, or the deviation and why | CR kept (unchanged) | |
| CR §5c ¶7 L620 | Fix what you accept, then write a fix report | CR kept (unchanged) | |
| CR §5c ¶8 L634 | `kind` is `fixed`, `rejected`, or `deferred` | CR kept (unchanged) | |
| CR §5c ¶8 L634 | A `fixed` item names its `fix_shape` | CR kept (unchanged) | |
| CR §5c ¶8 L634-636 | Definitions of `removes_cause`, `adds_case`, `narrows`, `moves` | RCF §7; CR §5c (plan) cites | Definitions changed (Losses N11) |
| CR §5c ¶8 L636-637 | A `same_site` item carries `same_property` and, where non-empty, `family` | CR §5 (plan) | Every accepted behavior fix names `family`; adds `replaces`, top-level `follow_ups` (Losses W7) |
| CR §5c ¶8 L637-640 | A blocking item is deferred only with origin and follow-up, or as prose; an introduced defect is narrowed | CR kept (unchanged) | |
| CR §5c ¶8 L640-641 | A text the change leaves false is a defect the change introduced | CR kept (unchanged) | |
| CR §5c ¶8 L641-643 | Read what reviewers said about the cause before writing `preexisting` | CR kept (unchanged) | |
| CR §5c ¶8 L643 | Where the code departed from the plan, the evidence says so and why | CR kept (unchanged) | |
| CR §5c ¶8 L644-646 | `evidence` is required: name the file and the declaration that settles it | CR kept (unchanged) | |
| CR §5c ¶8 L646-648 | For a `fixed` item, the evidence names the axes the new test covers | CR kept (unchanged) | |
| CR §5c ¶9 L651 | Run `ledger-apply --fix-report` | CR kept (unchanged) | |
| CR §5c ¶11 L663-665 | Before adding a section, say which existing one would have caught the defect | CR kept (unchanged) | |

## Losses and changes

The merge bar (AR-old L71-76, L177) is the only intended drop and is not repeated here. Everything below is either a
rule with no home (L), a rule whose new wording asks less (N) or more (W), a rule stated in two places that disagree
(D), or a rule this change adds that needs a `cross-review` change to hold there (E).

### L. Rules with no home

**L1. Delegation to `blackbox-test-design` and `test-authoring` for checks.** Neither RCF nor AR-new names either skill.

- AR-old:155-156: "`blackbox-test-design`, where installed, governs metamorphic relations and the comparison with a
  reference, and `test-authoring` the test."
- RCF lists the mechanical checks with no skill named; `grep -n 'test-authoring\|blackbox'` over both drafts
  finds nothing.

**L2. Tests written by `test-authoring`; existing tests changed.**

- AR-old:232: "Add or change the tests the class owes (by `test-authoring`, where installed)"
- RCF: "Add a test that fails before the fix for each combination the class changes that its check does not cover"

**L3. Documentation the fix makes wrong.** RCF keeps comments only.

- AR-old:241: "Update comments and documentation the fix makes wrong."
- RCF: "A comment the fix makes wrong is a class too: check every comment that describes the changed behavior"

**L4. Consent for an improvement's follow-up.**

- AR-old:181-182: "An improvement noticed on the way goes to a tracked follow-up with the user's consent, or is
  dropped."
- RCF: "An improvement noticed on the way goes to a tracked follow-up, or is dropped."
- RCF leaves consent to "a deferral" to the orchestrator; an improvement is not a deferred finding, so no rule
  covers it.

**L5. A worker reports check failures outside the request.**

- AR-old:189-190: "it reports the cousins it found, the check failures outside its files or outside the request, and
  its open questions"
- RCF: "it reports the cousins it found, the check failures outside its files, and its open questions"
- A failure inside a worker's files but in code the request does not reach is a deferral (RCF), which the worker
  may not ask about (RCF), and nothing now tells it to report one.

**L6. When the user hears about a check failure in unreached code.**

- AR-old:212-213: "put those to the user before fixing the class, since a deferral needs their consent."
- RCF: "A failure in code the change does not reach is a deferral."
- AR-new: "A cousin or a check failure in code the request does not reach goes to step 2's deferral."
- AR-new waits only at plan time; a failure found when the check first runs (step 4) comes after it.

**L7. Where the existing tests sample the axes.** CR replaces the subsection with a citation (Plan).

- CR-old:399: "**Along which axes does that invariant range, and where do the existing tests sample it?**"
- RCF: "List the axes along which the case varies: ... The reported input is one point in that space."

**L8. The rule as an assertable sentence.**

- CR-old:394-395: "name the **invariant** the finding violates, in one sentence you could assert"
- RCF: "write the rule the code breaks: one sentence about the property the code computes wrongly, not about the
  place it was reported."

### N. Rules that now ask less

**N1. Which earlier cases a triggered family's fix removes.** AR-old removed every special case the family's earlier
fixes added; RCF removes only those opened by a fix recorded `adds_case`. A fix recorded `removes_cause` or `moves` that
added a branch anyway now triggers the family (RCF) but keeps its branch. AR-old also made a session family
"count as having had an `adds_case` fix", which put that fix's additions in scope; RCF's "triggered" does not.

- AR-old:109-111: "That fix replaces what the earlier fixes of the family added at its sites ... every branch,
  exemption, or helper they added for particular inputs is removed."
- AR-old:265-266: "and the family then counts as having had an `adds_case` fix."
- RCF: "The fix removes every production branch, exemption, or helper that is still open: added by an earlier
  `adds_case` fix and not removed by a later one."

**N2. The ban on branches for the reported inputs.** RCF bans only branches "beside a fallback" and allows the reported
value as a branch of an exhaustive closed-set analysis (taken from CR-old:260-262).

- AR-old:108-109: "and adds no branch, exemption, or list entry for the inputs the finding names."
- RCF §8: "The fix adds no branch, exemption, or list entry beside a fallback for the inputs the defect names. Its
  shape is `removes_cause` or `narrows` (section 7)"
- RCF §7: "making a case analysis over a closed set (an enum, a sealed hierarchy, the productions of a grammar)
  exhaustive" is `removes_cause`.

**N3. A fix at the reported place in a triggered family.** AR-old forbade it; RCF allows it where that place owns the
property.

- AR-old:105-107: "A fix at the place each finding was reported is right only in that first case. It is never local
  for a finding in a `recurring` family, or in a family that has had an `adds_case` fix"
- RCF: "that function owns the property and the fix goes there, also in a triggered family (section 8)."
- RCF §8: "at the layer section 6 picks"

**N4. A correct place as a cousin.** Now only where the fix moves the property to an owner.

- AR-old:122-123: "A place that computes the class's property elsewhere is a cousin even where it computes it right
  today, since a fix by construction moves it to the owner."
- RCF: "A place that computes the property right today is still a cousin when the fix moves the property to an
  owner."

**N5. A later finding as a member the check missed.** Now only within the check's reach.

- AR-old:266-267: "Where that class has a check, the finding is a member the check missed: correct the check by step 4
  before fixing the member."
- RCF: "Where the class has a check and the defect is within its reach ... the check missed a member ... A wrong
  result at the owner is outside a guard's reach; it extends the owner's tests and its computation."

**N6. When waves run.** Three behavior classes were enough; now two of them must also need a check or a cousin fix, and
combination tests do not count.

- AR-old:185-187: "Where the plan has several classes whose fixes touch disjoint sets of files, and the agent can start
  workers ... run each stage as one or more waves."
- AR-old:193: "A plan with fewer than three classes that change behavior stays in one session"
- RCF: "the record has three or more classes that change behavior, at least two of which need a check or a
  cousin fix; ... Tests over several combinations do not count toward it."

**N7. Surviving mutants in address-review.** Two exclusions arrive from CR-old:536-539 (Plan names the source).

- AR-old:238-240: "A surviving mutant in a class's code, from any mutation run, is a combination its tests do not cover
  yet, where its line still exists at the current head."
- RCF: "... An equivalent mutant is not one, and neither is a mutant that a test outside the mutation tool's run
  would kill."

**N8. Evidence for a combination or the boundary.** A run no longer counts; the record asks for a test.

- AR-old:115-116: "the combinations the fix must cover and the boundary where the rule must not apply, each with the
  test or the run that shows it."
- RCF: "**Axes** and **Tests:** section 3, the combinations and the test that covers each."

**N9. Skipping the plan review.** Now only for a class that changes no behavior, and the plan does not say whether
"write that you skipped it, and why" survives.

- CR-old:385-386: "Skip the step for an item whose fix is one obvious edit with nothing to assume: a typo, a comment, a
  renamed identifier. Write in the plan that you skipped it, and why."
- Plan: "The skip for an edit with nothing to assume applies to a class that changes no behavior ... a class
  that changes behavior gets its record and the plan review."

**N10. The Family line's shapes.** The plan lists the line without the earlier fixes' shapes or this fix's shape, which
the plan reviewer's new `moves` attack (Plan) needs.

- CR-old:381-383: "the property sentence and the earlier fixes listed in `same_property`, each with its `fix_shape`, or
  `none` and why each earlier fix is unrelated; and this fix's shape."
- Plan: "keeps its `Family` line: the family sentence and the earlier fixes in `same_property`, or `none` and
  why each earlier fix is unrelated."

**N11. The fix-shape definitions.** `moves` and `adds_case` are narrower; a move to an owner that also corrects the
computation is now `removes_cause`; every `narrows` carries a follow-up (CR-old asked for one only in the `same_site`
step, L258-259).

- CR-old:634-636: "`removes_cause` where the cause is gone, `adds_case` where one more input is handled, `narrows`
  where the change no longer makes the decision, `moves` where the decision moved to another place."
- RCF: "`removes_cause`: ... Moving a decision to an owner that computes it right is this shape ... `adds_case`:
  one more input is handled, and the computation is unchanged for the rest. `narrows`: ... It carries a follow-up ...
  `moves`: the decision moved to another place and computes what it computed before."

**N12. A member of a class, for the check.** Two failing inputs of one wrong decision at one place no longer count as
two members.

- AR-old:131-133: "at different places or on different inputs at one place (the findings and the cousins the search
  found; two reports of the same input at the same place are one member)"
- RCF §9: "A member is one wrong decision at one place, with every input it gets wrong: two reports of one decision are
  one member, and two wrong decisions in one function are two."

**N13. Cousins right today, for the check.** A cousin that computes the property right today no longer counts toward
a check's threshold.

- AR-old:131-133 counted "the findings and the cousins the search found", and AR-old:123 makes a place right today a
  cousin.
- RCF §9: "the reported defects and the cousins the search found wrong today".

**N14. Known exceptions of a generated check.** One entry per combination, where AR-old kept one per failing input.

- AR-old:214-215: "one entry per failing input or diagnostic, not per place, and fails on an entry that no longer
  applies"
- RCF §9: one entry per diagnostic of a source check, or "per combination of the axes together with the failure expected
  there", for a failure left unfixed, deferred or excluded, inside the check's scope.

### W. Rules that now ask more

**W1. When a family is triggered.** A third trigger: any defect on the property after any fix. It reaches the
never-local rule, the removal of open cases, the check threshold (RCF), and CR's refusals (Plan).

- AR-old:106-107: "a `recurring` family, or in a family that has had an `adds_case` fix"; AR-old:133 "or one whose
  family is `recurring` or has had an `adds_case` fix."
- CR-old:255-256: "Where an earlier fix in the family added a case (`fix_shape: adds_case`)"
- RCF: "... or when a defect on its property arrived after one of its fixes, whatever shape that fix recorded."

**W2. `moves` is banned in a triggered family.** Neither old text banned it.

- RCF: "Its shape is `removes_cause` or `narrows`, never `adds_case` or `moves`."

**W3. A reason does not keep an open case.** New.

- RCF: "Such a case stays only by making the fix a different one; a reason written beside it does not keep it."

**W4. A deferral's follow-up names the cause.** AR-old asked only for a tracked follow-up (L56-57, L127-128).

- RCF: "A deferral carries a tracked follow-up that names the cause"

**W5. A class that changes no behavior gets a cousin search.**

- AR-old:118-119: "needs the rule and the places it covers, and no axes or tests"
- RCF: "needs the rule ..., the cousin search of section 5 for the other copies of the text, and the places it
  covers."

**W6. Deferring a valid finding no longer needs the bar to let it wait** (consequence of the intended drop).

- AR-old:51-52: "it is fixed, or, where the merge bar below lets it wait, deferred with the user's consent and a tracked
  follow-up"
- AR-new: "it is fixed, or deferred with the user's consent and a tracked follow-up, or excluded by the limit the
  user gave at invocation"

**W7. `family` on every accepted behavior fix, compared across symbols.**

- CR-old:244-246, 636-637: steps 1–3 and `family` apply to "each item that `merge-apply` lists under `same_site`".
- Plan: "for every accepted finding that changes behavior ... its decision names `family` ... compares that rule
  with every family `merge-apply` lists for the run, at any symbol"

**W8. The diff check reads the Results and a worktree diff.**

- CR-old:576-577: `git -C <repo> diff <snapshot_ref>`
- Plan: the diff includes untracked files; the checker verifies Replaces, cousin dispositions, and check output.

**W9. The plan reviewer reads one more file.**

- CR-old:348-349: "the declarations the plan names — and nothing else."
- Plan: "The fresh plan reviewer gets `$RCF/SKILL.md` to read beside its role file."

**W10. A failing test for each reported input, whatever the check covers.**

- AR-old:221-222: a check that decides the class's rule "is the test that fails before the fix for every member it
  finds"; AR-old:232-233 asks a failing test only "for each combination the class changes that its check does not
  cover".
- RCF §10: a test that fails before the fix "for each reported input the code still gets wrong, whatever the check
  covers".

### D. Rules in two places that disagree

**D1. Deferring a class's cause.** AR-new's paraphrase drops the take-out alternative.

- AR-new: "defers the other members that need that cause (`root-cause-fix` section 8)."
- RCF: "defers every member whose fix needs that cause, or takes out of the change the decisions that depend on
  it."

**D2. When a family is triggered.** AR-new keeps the two old triggers; RCF has three.

- AR-new: "A family that is `recurring`, or that has had an `adds_case` fix, is triggered"
- RCF (W1).

**D3. Which cases the fix replaces.** AR-new says every case the earlier fixes added; RCF says only open `adds_case`
cases (N1).

- AR-new: "the cases those earlier fixes added are the ones the class's fix replaces."
- RCF: "every production branch, exemption, or helper that is still open: added by an earlier `adds_case` fix"

**D4. The property sentence.** CR keeps step 1, and the plan makes `family` the class rule from RCF §2.

- CR-old:248-249: "Name the property the new item gets wrong, in one sentence about the input rather than the code"
- RCF: "one sentence about the property the code computes wrongly, not about the place it was reported."
- Plan: "its decision names `family`, the rule sentence of its class (`root-cause-fix` §2)"

**D5. Mutation results that are not findings.** RCF covers mutants only, with no reason asked; CR-old also excludes
unexecuted lines and asks the reviewer to say which exclusion applies and why. The plan "cites
`root-cause-fix` §10 ... and keeps its procedure", which leaves open whether this sentence stays.

- CR-old:536-539: "an equivalent mutant (... say why), and a line that only a test the tool did not run executes or
  would kill"
- RCF: "An equivalent mutant is not one, and neither is a mutant that a test outside the mutation tool's run
  would kill."

**D6. What the diff check does.** The kept sentence contradicts the plan's new duties unless it is reworded.

- CR-old:588-589: "It finds no new defects, runs no Codex, and merges nothing. It catches one thing"
- Plan: "It reads the Results and checks them against that diff: each branch named under Replaces is removed
  ..."

**D7. RCF on classes that change no behavior.** §2 exempts them from §10–11, which hold rules for them.

- RCF: "Sections 3, 4, and 6–12 do not apply to it."
- RCF: "Classes that change no behavior come after." (AR-old:176 stage 2 ordered them explicitly.)
- RCF: "A comment the fix makes wrong is a class too"

**D8. A cross-reference left behind.** Fix-report question 2 points at a §5 paragraph the plan replaces with a
citation.

- CR-old:614: "name the legitimate input from §5 that the test pins as *still* reported."
- Plan: "The boundary paragraph is replaced by a citation of `root-cause-fix` §4."

### E. Rules that need a `cross-review` change

**E1. A later finding in an excluded class, inside `cross-review`.** AR §2 and §5 exclude a later finding that joins a
class the user's limit excluded, where the code the review saw already gives that wrong result. `cross-review` has no
status for it: `rejected` claims the finding is wrong, and a blocking deferral of a defect the change introduced is
refused. AR §5 records it as `rejected`, with a reason that says the finding stands.

**E2. When a review round starts another.** AR §5 starts another round of the fresh reviewer only where a round's fixes
changed behavior or a test, and AR §6 reruns `final-review` on the same condition; RCF §9 does not extend a source check
to a form no code has. A `cross-review` run with AR's round limit still goes on while any finding is accepted, so rounds
on wording and on a guard's reach repeat there.

### Minor wording drops (no rule lost on a fair reading)

- AR-old:95 "and the code that breaks it": no record field; Change (RCF) names the edit.
- AR-old:126 "the code and behavior the request changes" becomes RCF "the code the change touches".
- AR-old:151-152 "equality included" and "or model" are gone from RCF.
- AR-old:154 "the reported inputs alone are cases of the tests of step 4" is gone from RCF.
- AR-old:191 "gives them to the next wave" is implied by RCF.
- CR-old:405 axis examples "sizes, languages, empty and boundary inputs" become RCF "the size against a limit".
- CR-old:231 "write one clause naming a real input ... and check it" becomes a control case (RCF).

## Resolution

How the final text of this change settles each item above. "CR PR" items are edits of `cross-review`, made in the pull
request that moves it onto `root-cause-fix`.

| Item | Resolution |
| --- | --- |
| L1, L2 | Restored: RCF §9 names `blackbox-test-design`, RCF §10 names `test-authoring`, each "where installed". |
| L3 | Restored: RCF §10 covers a comment or a documentation page the fix makes wrong. |
| L4 | Restored: RCF §10 sends an improvement to a follow-up "with the consent the orchestrator requires for one". |
| L5 | Restored: RCF §12 has a worker report check failures outside its files or in code the change does not reach. |
| L6 | Restored: RCF §9 settles such a deferral by the orchestrator's consent rules before the class is fixed; AR §3 says the same. |
| L7 | Intended: no later step read the note of which points the existing tests sample, so RCF §3 drops it. |
| L8 | Restored: RCF §2 asks for a sentence "which a test could assert". |
| N1 | Restored, wider than AR-old: RCF §8 replaces what any earlier fix of the family added for particular inputs, whatever shape it recorded. |
| N2, N3 | Intended: a general computation at the owner, including an exhaustive case analysis over a closed set, is the fix of a triggered family. Each earlier case is removed or becomes an arm of that computation (RCF §8). |
| N4 | Restored: RCF §5 makes a place that computes the property right today a cousin. |
| N5 | Intended: a guard's reach is a place that goes around the owner; a wrong result at the owner extends the owner's tests (RCF §8). |
| N6 | Intended: waves need three behavior classes, at least two of which need a check or a cousin fix (RCF §12). |
| N7 | Intended: the two mutant exclusions apply to `address-review` too (RCF §10). |
| N8 | Restored: RCF §13 accepts the run that shows a combination where no test can. |
| N9, N10, N11 | CR PR: the §5a skip keeps "say that you skipped it, and why"; the `Family` line keeps each fix's shape; §5c cites RCF §7. |
| N12, N13, N14 | Intended: a member is a wrong decision, and a cousin right today has none, so the count no longer depends on which inputs a reviewer picked; a generated check cannot stay green with a known defect excepted per input, since it draws other inputs of the same combination, so its entry keeps the combination and the failure expected there. |
| W1–W6, W10 | Intended; each is a decision of the plan this change implements. W10 keeps a reported input as a case when a generated check covers it. |
| W7, W8, W9 | CR PR: `family` on every accepted behavior fix, compared across symbols; the diff check reads the Results and a worktree diff; the plan reviewer reads `root-cause-fix` beside its role file. |
| D1, D2, D3 | Resolved: AR §2 and §3 cite RCF §8 instead of paraphrasing it. |
| D4, D5, D6, D8 | CR PR: the property sentence cites RCF §2; the mutation paragraph keeps its exclusions and "say why"; §5c lists what the diff check checks; its pointer to the legitimate input goes to RCF §4. |
| D7 | Resolved: RCF §2 says that only §5, §11, and §13 apply to a class that changes no behavior. |
| E1 | CR PR: `cross-review` gains a decision for a finding the user excluded; until then `address-review` step 5 records it there as `rejected`, with the ledger row of its class's excluded finding and the user's words as evidence. |
| E2 | CR PR: a `cross-review` round starts another only where its fixes changed behavior or a test. |
