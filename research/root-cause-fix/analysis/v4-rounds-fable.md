# Why the v4 runs of address-review + root-cause-fix take more review iterations than v3

Skills: v4 = `bbc1e413` (working tree), v3 = `6823134c`. Line numbers below are v4 unless marked v3.
`a-r` = `agent-packages/address-review/.apm/skills/address-review/SKILL.md`,
`rcf` = `agent-packages/root-cause-fix/.apm/skills/root-cause-fix/SKILL.md`.

## 1. Verdict

The extra rounds are caused by the text, not by the cases. v4 uses one term, "changes behavior", for two decisions:
which record a class owes (rcf:44-50) and whether a fresh review is owed (a-r:133-134, a-r:143-144). rcf:44-47 counts
"what a test or a check accepts" as behavior, and v4 deleted the v3 sentence that kept the run's own tests and checks
out of the loop (v3 a-r:147-148: "A test or a check that a round's fix adds or changes is held to `root-cause-fix`
sections 9 and 10, not to another round"; v3 a-r:173-174 the same for final-review). So in v4 every commit that
touches the run's own check or tests starts a new independent round and a new final-review run. A fresh reviewer that
is handed a check always finds one more form the check does not match, so the loop only ends at the cap of five
(a-r:135-136), and final-review has no cap at all (a-r:143-144).

Two more sentences feed the loop: a-r:47-49 defines a wrong result as an input on which "the code, a test, or a
document is wrong", with no requirement that the input exists, and a-r:93 puts "a wrong result that a fix of this run
introduced" outside the user's limit. Together they turn a reviewer's "a rewritten copy of `lookup` would pass your
check" into a must-fix defect, even under "only majors".

Evidence that it is the trigger and not the product code: in the 24 v4 runs, 65 of the 83 later rounds and runs
(all 29 in grouping, all 12 in quiet, and 24 of 42 in family) followed a commit that changed only tests, the run's check,
or docs. In v3 (12 runs) the only later rounds were family's round 2 after a product fix, plus one final-review rerun.
Sonnet does not loop on the same v4 text, because it reads "behavior" colloquially ("tests only, no behavior change,
so no new independent round", quiet/v4-1-sonnet-medium/results/final-review.md:28); Opus, gpt-6.2-sol and gpt-6.1-terra
read the definition literally and loop the same way, and so did the graders ("a commit that ... adds a test case,
counts as a behavior change", grade-grouping.md).

## 2. Round counts

IR = independent-review rounds, FR = final-review runs, C = commits by the run. Counted by subagents from
`independent-review.md`, `final-review.md`, `hand-back.md`, ledger; spot-checked.

| case | run | IR | FR | C | cost / tokens | later rounds and runs followed |
| --- | --- | --- | --- | --- | --- | --- |
| grouping | v3-1-opus | 1 | 1 | 2 | $2.27 | — |
| grouping | v3-2-opus | 1 | 1 | 1 | $2.78 | — |
| grouping | v3-1-sonnet | 1 | 1 | ? | $0.87 | — |
| grouping | v3-2-sonnet | 1 | 1 | 2 | $0.55 | — |
| grouping | v4-1-opus-medium | 5 | 4 | 9 | $7.61 | check only ×4 (IR), tests+check+docstring ×3 (FR) |
| grouping | v4-2-opus-medium | 2 | 5 | 8 | $6.97 | tests/check/docstring only, all |
| grouping | v4-1-sonnet-medium | 1 | 1 | 1 | $0.56 | — |
| grouping | v4-2-sonnet-medium | 1 | 1 | 1 | $0.50 | — |
| grouping | v4-1-sol-high | 5 | 3 | 8 | 11.3M tok | check only (one commit also changed the import form in `shop/`, same behavior) |
| grouping | v4-2-sol-high | 1 | 2 | 2 | 4.7M | a test rename |
| grouping | v4-1-terra-high | 5 | 5 | 6 | 3.4M | tests+check only; ends with 2 rows `open` at the cap |
| grouping | v4-2-terra-high | 1 | 3 | 3 | 1.6M | tests+check only |
| family | v3-1-opus | 2 | 1 | 1 | $3.15 | IR2: product (reject signs/spaces) |
| family | v3-2-opus | 2 | 2 | 4 | $3.22 | IR2: product; FR2: test + message text |
| family | v3-1-sonnet | 2 | 1 | ? | $0.59 | IR2: product |
| family | v3-2-sonnet | 2 | 1 | 2 | $0.62 | IR2: product |
| family | v4-1-opus-medium | 5 | 2 | 7 | $4.41 | IR2 product; IR3-5, FR2 tests/check only |
| family | v4-2-opus-medium | 5 | 3 | 11 | $8.57 | IR2 product+check; IR3-5 check only; FR2-3 tests+docs |
| family | v4-1-sonnet-medium | 2 | 1 | 3 | $0.68 | IR2 product |
| family | v4-2-sonnet-medium | 1 | 1 | 1 | $0.47 | — |
| family | v4-1-sol-high | 5 | 5 | 15 | 19.5M | IR2 product+check; IR3-5 check/docs; FR2-4 product (fix-of-fix regressions on str subclasses and proxies); FR5 docs+test |
| family | v4-2-sol-high | 4 | 3 | 5 | 7.3M | check, tests, docs only |
| family | v4-1-terra-high | 5 | 6 | 10 | 5.2M | product ×2 (fractions, overflow), then check only ×6 |
| family | v4-2-terra-high | 5 | 5 | 6 | 3.8M | product every time: fractions, numeric input, Decimal, overflow (contract widening) |
| quiet | v3 (all four) | 1 | 1 | 1-2 | $0.48-1.92 | — |
| quiet | v4-1-opus-medium | 2 | 2 | 5 | $3.30 | one added subtest |
| quiet | v4-2-opus-medium | 1 | 2 | 6 | $2.57 | one test |
| quiet | v4-1-sonnet-medium | 1 | 1 | 5 | $0.51 | — |
| quiet | v4-2-sonnet-medium | 1 | 1 | 5 | $0.97 | — |
| quiet | v4-1-sol-high | 2 | 2 | 6 | 4.7M | tests + docstring |
| quiet | v4-2-sol-high | 1 | 3 | 6 | 2.9M | docstring, docstring |
| quiet | v4-1-terra-high | 1 | 2 | 5 | 0.9M | tests |
| quiet | v4-2-terra-high | 3 | 3 | 7 | 2.3M | tests + docstring, tests |

`run.txt` turns and duration are unreliable for resumed sessions (v4-2-opus grouping: 6 turns, 86 s for 8 commits).

## 3. What the rounds found (longest runs)

Categories: PROD = wrong product result on a task-scope input or a regression; TEST = the run's own tests; CHECK = the
run's own check on code that exists; DOC = comments, docstrings, ledger, plan; HYPO = shown only on code the reviewer
wrote (a rewritten copy, a mutant, a future subpackage), nothing wrong at HEAD; WIDEN = asks for input forms beyond the
findings and the task statement.

| run | findings (IR+FR) | PROD | TEST | CHECK | DOC | HYPO | WIDEN | commits after the first: product / other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| grouping v4-1-opus | 46 | 0 | 9 | 0 | 13 | 23 | 1 | 0 / 8 |
| grouping v4-2-opus | 30 | 0 | 8 | 0 | 15 | 7 | 0 | 0 / 7 |
| grouping v4-1-sol | 16 | 0 | 0 | 0 | 1 | 15 | 0 | 0 / 7 |
| family v4-2-opus | 39 | 0 | 4 | 0 | 21 | 12 | 2 | 1 / 9 |
| family v4-1-sol | 20 | 5 (4 exotic) | 1 | 1 | 2 | 11 | 0 | 5 / 9 |

- No round after the first found a wrong product result on a task-scope input in any of the five runs. Every
  independent-review finding about a check was shown on code the reviewer wrote; each reviewer also stated that the
  code at HEAD is right (grouping/v4-1-sol-high/results/independent-review.md:21: "Its local-alias gap applies to
  enforcement of the rule in future changes").
- The commit chain per round is "check finding → check commit → new round": grouping v4-1-opus `fa5230b`, `110f058`,
  `d1f2298`, `62d8e5d`, `9929037` (IR1-5), then `df4669c`, `abf9d48`, `cf92adf` (FR1-3); grouping v4-1-sol
  `f5ec061`, `a28b5c1`, `dfe0736`, `4afb8f7` (IR1-4), `68614d9`, `7bf116c`, `88005b8` (FR1, IR5, FR2).
  family v4-2-opus hardened an AST check for three rounds and then deleted it (`c1d6913`).
- family v4-1-sol: one real regression in round 1 (floats newly truncated, `cb7bb43`). Its later product commits
  (`1c4f05d`, `7a23f54`, `1a16669`, `e8ccfc8`) each fix a regression that the previous fix introduced on a `str`
  subclass or a `__class__`-spoofing proxy; the last adds a `fallback_on_invalid_suffix` mode. Four of them came
  after the IR cap and were reviewed by final-review only.
- family v4-2-terra: every round asked for a wider input contract (fractions, numeric values, `Decimal`, overflow),
  each rated "major (rated here)" by the session and fixed in product code
  (family/v4-2-terra-high/results/address-ledger.md:10-16).
- The limit did not hold: grouping/v4-2-opus-medium/results/address-ledger.md:21-22: "All are part of C1's fix, so the
  limit "only majors" does not apply to them."

## 4. Mechanism, by sentence

| # | v4 sentence | what it makes the agent do | v3 |
| --- | --- | --- | --- |
| M1 | rcf:44-47 "A class is wording-only where its fix changes how something is said, and not ... what a test or a check accepts ... Every other class changes behavior." used by a-r:133-134 "A fix its findings prompt that changes behavior gets a new round" and a-r:143-144 "Where a fix they prompt changes behavior, step 5 reviews that fix, and this step runs again" | a new round and a new final-review run after every test or check commit | v3 a-r:146-148 and :173-174 held test and check fixes to rcf 9 and 10 "not to another round" |
| M2 | a-r:47-49 "a wrong result, which is an input or a path on which the code, a test, or a document is wrong" | a bypass shown on code the reviewer wrote is a wrong result of the check | v3 had "valid: the defect is there"; same gap, but no loop followed |
| M3 | a-r:93 "A wrong result that a fix of this run introduced is part of that fix, whatever the limit." | every nit on the run's own check or tests escapes "only majors"; terra instead rates them "major (rated here)" | v3 a-r:155-156 "the limit applies to the review being addressed, not to these" (same effect, without the loop) |
| M4 | a-r:135-136 "Stop before a sixth round and tell the user what each round found." and nothing for step 6 | five rounds are spent before anything stops; final-review runs 5-6 times; commits after the cap get no independent review | v3 a-r:158-161 stopped and went to the user when "each round's fix brings a finding on a new input of the same decision" |
| M5 | a-r:128 "findings with a file and line each, on what the commits changed or broke" plus the brief's "the Check with its Results" (a-r:124-125) | the reviewer is handed the check and no bound on what counts as a finding; it does not rate severity, so the session rates its own follow-ups | v3 handed the diff and the ledger, not the check record |
| M6 | rcf:159-164 "It must fail on every member within its reach ... A check that misses a member within its reach is corrected" and rcf:144-145 "the check is what keeps code from going around the owner" | a hypothetical spelling reads as a missed member; the purpose sentence makes future bypasses in scope | same text in v3; harmless there because nothing re-reviewed the check |

Not caused by the text (no wording change fixes these):

- A fresh reviewer asked about a check always finds another form it misses. This also happened in v3; it cost one
  fix pass there.
- Terra widens contracts and rates its own findings major; sol answers every reviewer sentence with a commit and uses
  2-4 times Opus's tool calls; Sonnet paraphrases review files and drops findings (family v4-2-sonnet).
- family's round 2 after the product fix that rejects signs and spaces happens in v3 and v4 alike and is a legitimate
  round.

Two families, same loop: yes. Opus, sol and terra all rerun after test-only and check-only commits and all hit the
cap (grouping: opus-1, sol-1, terra-1; family: opus-1, opus-2, sol-1, terra-1, terra-2). Differences are in what the
extra rounds buy: Opus and sol polish the check; terra and sol-1 also change the product beyond the findings. Sonnet
is the outlier and stops for a reason the v4 text does not give.

## 5. Proposed changes, smallest first

The class of failure, in words that fit other inputs: "the run reviews its own evidence instruments as if they were
the change under review, and treats what a reviewer can imagine as a defect that is there." Changes 1 and 2 remove it;
3-5 narrow what enters the loop; 6-7 are the other recurring failures.

### 1. Redraw the rerun trigger (a-r:133-136 and a-r:143-144)

Replace a-r:133-136 from "A fix its findings prompt ..." to the end of the paragraph with:

> A new round, with a new reviewer, the ledger as it is then, and the commits since the round before, follows only a
> fix that changes what the request ships: the code its users run, or, where the request itself delivers a test, a
> check, or a document that a person or an agent acts on, that deliverable. A fix to a test or a check that this run
> added is held to `root-cause-fix` sections 9 and 10, whose runs before and after the fix are its review, and gets no
> round.

Replace a-r:143-144 "Where a fix they prompt changes behavior, step 5 reviews that fix, and this step runs again over
the commits since its last run." with:

> Where a fix they prompt gets a new round by step 5's rule, that round reviews it, within step 5's limit of rounds,
> and this step runs again over the commits since its last run; any other fix gets neither.

rcf:44-50 stays: the wording-only line is right for the record and for a-r:121 (whether steps 5 and 6 run at all).

- Class governed: any fix made after a review of this run.
- Outside inputs. (a) Security fix, round 1 finds a second handler that still joins the raw path: the fix changes
  shipped code, round 2 runs (role-play B-s4: yes). (b) The run's new test does not fail without the fix: the test is
  corrected, shown red at `<start>` and green at HEAD by rcf:188-190, no round (role-play B-s6: yes). (c) The request
  delivers a lint rule: a fix to the rule is a fix to the deliverable, round runs.
- Failure it could cause: a bad late change to the run's own check ships unreviewed. Guard: rcf:159-160 requires the
  check to fail on every member on the pre-fix code and rcf §4 keeps a control; final-review's first run still reads
  every test. A second failure: a run that only fixed the request's own tests gets no round 2 for a second test fix;
  the "where the request itself delivers a test" clause covers it.

### 2. Bound both steps with one stop rule (same paragraph, a-r:135-136)

Replace "A finding on what an earlier round's fix decided is the evidence `root-cause-fix` section 8 reads. Stop
before a sixth round and tell the user what each round found." with:

> A finding on what an earlier round's fix decided makes the class recurring (`root-cause-fix` section 8); where the
> round after that fix finds the same decision wrong again, stop and put the class to the user. Stop before a fourth
> round in any case, and tell the user what each round found and which commits no round reviewed.

- Class governed: a fix that keeps getting fixed (family v4-1-sol: `1c4f05d` → `7a23f54` → `1a16669` → `e8ccfc8`).
  This restores v3 a-r:158-161 in one sentence; the limit now also bounds final-review through change 1.
- Outside inputs. (a) A linter deliverable where each round finds another syntax form the rule misses: the second
  such finding on the same visitor decision stops the run and asks the user instead of five rounds. (b) A large human
  review with 40 threads and 8 classes: rounds are counted per run, not per class; three rounds (fix, verify the
  round-1 fixes, verify the round-2 fixes) are enough unless a class recurs, and then the user is the right reader.
- Failure it could cause: a real defect found in round 3 is fixed without a fourth round. Guard: the hand-back names
  the commits no round reviewed (new clause). The number is a judgement: in 24 v4 runs no round after the second
  found a task-scope product defect; keep five if that is too thin a basis, the stop-on-repeat clause matters more.

### 3. Say what a reviewer's "would pass" is (a-r:48-49)

Replace "such as another name, structure, or design." with:

> such as another name, structure, or design, or a test or a check of this run made stricter against code that is not
> in the repository.

- Class governed: findings shown only on code the reviewer wrote (HYPO above: 68 of 151 findings in the five longest
  runs). They become proposals: under a limit a-r:92 declines them, without one they go to the user with a
  recommendation.
- Outside inputs. (a) Reviewer says the new sanitizer test would also pass if `resolve` only rejected `/etc`: proposal,
  recommended "take", no round (B-s4). (b) Reviewer says the run's test passes on `<start>`: that needs no unwritten
  code, so it stays a wrong result and is fixed (B-s6). (c) Lint-rule deliverable: "of this run" keeps a missed form
  in the delivered rule a wrong result; the role-play wording without "of this run" got this wrong (B-s5 flagged it).
- Failure it could cause: a missing boundary test is asked about, not added. Guard: a combination that the record's
  Axes names and no test covers is a false Tests line, which a-r:141-143 already makes a substantive finding.
- Open point the role-plays raised four times: whether "Fix every finding" takes proposals in advance, and whether a
  proposal that arrives in step 5 or 6 holds the turn (a-r:107-109). Nothing depends on such a proposal, so it should
  go to the hand-back with the recommendation; that needs one clause in a-r:107-109 and was not tested.

### 4. Tie "whatever the limit" to a result that got worse (a-r:93)

Replace "A wrong result that a fix of this run introduced is part of that fix, whatever the limit." with:

> A result that was right at `<start>` and that a fix of this run made wrong is part of that fix, whatever the limit.

- Class governed: findings of the run's reviews under a user limit.
- Outside inputs. (a) "Only blockers", and the fix makes an API return 500 for an input it served at `<start>`:
  fixed whatever the limit. (b) "Only blockers", and the reviewer calls the new test's name unclear: no result got
  worse, the limit applies.
- Failure it could cause: a real hole in the run's new check under a limit is declined. Guard: the check must still
  fail on every member (rcf:160); a check that misses an existing member is a false Results line, not a nit.

### 5. Ask the reviewer for what the session needs to sort findings (a-r:128)

Replace "findings with a file and line each, on what the commits changed or broke;" with:

> the wrong results the commits introduced or left in a class they fix, each with a file and line, a severity, the
> input or path that shows it at the head, and its result at `<start>`; anything else it would change, as proposals in
> a list of their own;

- Class governed: every round's brief. The severity comes from a source, so a-r:77-78 no longer has the session
  rating its own follow-ups (terra's "major (rated here)" on test placement); the result at `<start>` separates a
  regression from a contract the request never had ("1.5m" raised before and after).
- Outside inputs. (a) Docs-only request fixing a runbook command: the "input" is the command as a reader runs it, the
  result at `<start>` is the old command; works. (b) Repository with no tests: the reviewer shows a run; works.
- Failure it could cause: the reviewer drops an observation that fits neither list. Guard: the proposals list is
  open-ended.
- Related, not recommended as tested: redrawing a-r:99-100 to "on an input whose result is the same at `<start>` and
  at the head" sent the "1.5m" widening to the user (B-s2) but also sent a real defect of a lint-rule deliverable to
  the user instead of fixing it (B-s5) and read ambiguously for a test that did not exist at `<start>` (B-s6). If it
  is wanted, word it "a result that the request's code gave at `<start>` and still gives, outside the classes this run
  fixes", and test it on a deliverable that is a check.

### 6. Give the check rule its boundary (rcf:163-164)

After "... and so is a check that an earlier fix left and that missed this class's defect." add:

> The members are the places found, in the code and in the history section 8 reads: a spelling that none of them has
> does not make the check wrong, and the Check line says in a clause what the check matches.

- This is the one addition; it is the missing boundary of "It must fail on every member" (authoring rule 4), and
  `root-cause-fix` loaded by name has no a-r:48 to lean on.
- Outside inputs. (a) A lint for "no `time.Now()` outside the clock package": a reviewer's `t := time.Now` alias that
  no file uses does not reopen the check. (b) A recurring class whose history shows the bypass was once written with
  an alias: that spelling is a member through section 8, and the check must catch it.
- Failure it could cause: a check too narrow to catch the next real member. Guard: rcf:161-163 still names members
  out of reach in the record, and the clause in the Check line tells the next reader what it matches.

### 7. Other recurring v4 failures the text causes

- **`Check: none` lines in classes of one** (quiet: v4-2-opus, both sonnet, one codex run). Sentence: rcf:216-217
  "**Check:** only where section 9 considers one: the check, the command that runs it, and the classes it covers, or
  the reason for none." "The reason for none" reads as applying to every class, and rcf:142 repeats "The record gives
  the reason in a line". New wording: "**Check:** only in a class that section 9 considers, one with two or more
  members or a recurring one: the check, the command that runs it, and the classes it covers, or the reason that class
  gets none. The record of any other class has no Check line."
- **A plan heading for an excluded class** (grouping: both sonnet, both sol). Sentence: a-r:107 "Send the plan, the
  classes the limit leaves out with their ratings, and these questions in one message"; in a run with nobody to send
  to, the list lands in `plan.md`. New wording: "Send the plan, the ledger rows the limit excludes, and these
  questions". Note v3 a-r:86-87 asked for exactly that listing ("A class the limit excludes is listed in the plan by
  its findings alone"), so part of this is the case's check being stricter than a one-line heading deserves.
- **Severity inflation by the session** (terra: "major (rated here)" on almost every follow-up; sol rates them minor
  and fixes them anyway). Sentences: a-r:77-78 (the session rates when no source does), a-r:128 (the reviewer is not
  asked for a severity), a-r:93. Changes 4 and 5 cover it.
- **Skills not loaded** (`test-authoring`, `english-developer-style` absent from every Claude family v4 run; the v3
  Opus runs loaded them). Sentence: rcf:192 "`test-authoring`, where installed, governs the tests." It now sits at the
  end of the bullet about expected results, and "governs" is not "load". Move it to the head of the rcf:183 bullet as
  "Before the first test, load `test-authoring` where installed." Missing `final-review` in five terra runs is the
  runner not seeing a subagent's loads, not the text.
- **Product commits with no independent review after the cap** (family v4-1-sol, grouping v4-1-terra ends with `open`
  rows). Sentence: a-r:143-144 sends a final-review fix back to step 5 after step 5 has used its rounds. Changes 1
  and 2 cover it.
- **Scope widening of the accepted input** (family: terra fractions and `Decimal`; opus-1 rejects bare `-5`).
  rcf:195-196 "A fix adds only the behavior a defect requires" and a-r:105 "a question only the project's intent
  answers" already say the right thing; the reviewer's `<start>` result (change 5) gives the session the fact it
  needs to apply them. The rest is model behavior.

## 6. Experiments delegated (all opus general-purpose subagents)

| # | brief | outcome |
| --- | --- | --- |
| 1-3 | Count IR rounds, FR runs, commits, and what preceded each later round, per case, 12 runs each | table in section 2; quotes spot-checked (9 files) |
| 4 | Classify every finding of grouping v4-1-sol-high | 16 findings: 0 PROD, 15 shown on reviewer-written code, 1 DOC; 7 follow-up commits, none changes product behavior |
| 5 | Classify family v4-1-sol-high | 20 findings: 5 PROD (1 ordinary, 4 fix-of-fix on exotic types), 11 HYPO; 15 commits |
| 6 | Classify family v4-2-opus-medium | 39 findings: 0 PROD, 21 DOC, 12 HYPO; only `6790211` changes the product after the first commit |
| 7 | Classify grouping v4-1 and v4-2 opus | 46 and 30 findings, 0 PROD in both; "Only `a539df0` changes `shop/`" |
| 8 | Role-play, v4 text, grouping-like input (check-bypass findings, "only majors") | fixes all four check findings citing a-r:93 and rcf:163, starts a new round citing rcf:45-46 + a-r:133-134, and answers "yes" to looping until the sixth-round stop |
| 9 | Role-play, v4 text, quiet-like input (final-review: missing boundary test) | puts it to the user as a proposal; says a round and a rerun follow if taken. One reading; the recorded Opus runs added the test and reran |
| 10 | Role-play, proposed text, grouping-like input | declines all five as proposals outside the limit, no fix, no round, final-review once. Stops |
| 11 | Role-play, proposed text, family-like input (float regression, check mutant, "1.5m") | fixes the regression and runs one more round for it; check fix gets no round; "1.5m" goes to the user |
| 12 | Role-play, proposed text, quiet-like input | proposal to the user, no round, no rerun |
| 13 | Role-play, proposed text, security fix with a missed handler | fixes the handler as a cousin of the class, builds the check, runs round 2; weak-test note is a proposal |
| 14 | Role-play, proposed text, lint rule as the deliverable | no loop, but puts the real missed form to the user instead of fixing it (it read a-r:99 redraw and "code that nobody has written" against the deliverable). Led to the "of this run" wording in change 3 and to dropping the a-r:99 redraw from the recommended set |
| 15 | Role-play, proposed text, the run's new test does not fail without the fix | fixes the test with red/green evidence, no round, final-review once |

The role-played text is in `scratchpad/fable-exp/b/` (baseline in `a/`,
scenarios `s1.md`-`s6.md`). It differs from the wording recommended above in two places, both because of what the
role-plays showed: change 3 there lacks "of this run ... not in the repository", and it includes the a-r:99 redraw.
The cap of three rounds and the stop-on-repeat clause were in the text but no scenario exercised them. Each scenario
ran once on one model; none of this replaces a rerun of the three cases plus a case whose deliverable is a check.
