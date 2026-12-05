# Research: problem-report-authoring

Why a report of an unfixed problem is a different artifact from a description of a change, what its
rules are, and which of them anyone can check. The pipeline ran on 2026-09-07 and produced
[`agent-packages/problem-report-authoring`](../../agent-packages/problem-report-authoring/README.md).

## Why the research was run

An agent was asked to draft issues for `gradle/gradle` and `junit-team/junit-framework` after a
session in which it had reproduced a test-reporting defect. It wrote them in the only form it had, the
form of a pull request description: mechanism first, symptom second. It also proposed filing against a
project that had already shipped the fix, asserted an expected form it had never executed, framed the
request around an available configuration setting, merged two independent symptoms, and used bare
argument values where the reader needs parameter names. Six rounds of correction followed. Nothing
installed covered the ground: `change-description-authoring` mentions an issue only as a link and a
number a description carries, never as an artifact to write, and `english-developer-style` treats a
bug report only as provenance to be verified.

## The readers

Fixed before the first search and not reopened by a pass. Pass 1 ruled that a backlog owner needs no
row of its own: its questions belong to R2 in a request mode.

| Reader | Situation | Holds |
| --- | --- | --- |
| R1 Triager on a project the reporter does not maintain | A queue of new issues, about a minute per item | The report, the project's templates and support policy |
| R2 Maintainer deciding whether to act | Has accepted the report as real | The whole report and the project's design constraints |
| R3 Whoever picks the work up months later | A fresh checkout | The report and the current code |
| R4 A searcher | Hit the same error, or has the same use case | An error string and a version, or their own case |
| R5 A colleague | Interrupted mid-task | A few lines of chat |

## Method

| Pass | Model | Brief | Result | What it produced |
| --- | --- | --- | --- | --- |
| 1A Discovery: essays, project guides, tracker standards, oracles, empirical work | Opus 5 | `phase1_prompt.md` | `phase1a_result.md` | 20 candidates, 8 shortlisted |
| 1B Discovery: requests, backlog practice, short form, machine-written reports | Opus 5 | `phase1_prompt.md` | `phase1b_result.md` | 20 candidates, 9 shortlisted |
| 2 Rules and verification | Opus 5 | `phase2_prompt.md` | `phase2_result.md` | 45 rules with detections, five of six conflicts settled, the baseline audited, every figure checked |

Discovery was split in two because the domain spans three genres; the two arms shared one brief and
were given different halves of the search scope. Verification ran inside pass 2 rather than as a
separate pass.

## Findings

- **The ordering rule is two rules, and only one survives.** Symptom before mechanism holds
  everywhere. Actual before expected does not: projects order those fields both ways, one project
  orders its bug form and its feature form oppositely, and one contradicts itself between its template
  and its worked example. The skill states the first and defers the second to the project's form
  (pass 1A, pass 2 conflict 1).
- **A request inverts the opening.** Every enhancement-proposal process found puts motivation first,
  and one project's feature form makes expected behavior the required first field while leaving
  current behavior optional (pass 1B).
- **Filling the template buys admission, not resolution.** Across a large corpus of GitHub issues, a
  project having a template predicts faster resolution while an individual issue's conformance to it
  predicts nothing. The rule survives with a different justification: projects close reports that skip
  the checklist, and component fields route them (pass 1A, pass 2 conflict 6).
- **Expected behavior is the weak point, three times over.** It is the field reporters omit most
  often; its grounding predicts whether a report is fixed or closed as invalid; and three of the
  maintainer's four unsourced rules were about it. The skill's center was a six-question test for one
  expected block (pass 1A, pass 2 §5); version 1.1.0 added a seventh.
- **Attribution across a stack is a procedure, not an exhortation.** Four projects converge on the
  same shape: re-run the failure with one layer removed, and report the innermost layer that still
  fails (pass 1A).
- **Machine authorship is now project policy with consequences.** Disclosure requirements, brevity
  stated as a rule about machine-written reports, a ban on speculative impact, and a requirement that
  a human be able to defend the report without the tool. These policies also turned out to be the only
  sources that state two of the maintainer's rules directly (pass 1B, pass 2).
- **Prior art exists and is thin.** One published agent skill for filing issues is `gh` mechanics with
  no content rules; a second could not be located at all (pass 1B, pass 2 §11).

## The baseline audit

All eight of the maintainer's starting rules survive. Two gained sources they did not have: checking a
proposed fix or form before reporting, and one report per independently fixable symptom, the second
with a merge test attached. Two are labeled derived in the skill, with the derivation kept here:
expected values stated by content rather than by position, and the workaround that must not become the
frame. One kept its rule and lost its rationale: filling the template's fields. The largest gaps the
baseline had were a supported-version check, a rule that an expectation must be grounded at all, and
any coverage of the request genre or the colleague message.

## Verification

Every figure in the results was checked against its primary source inside pass 2, and the corrections
are recorded in `phase2_result.md` §11. The load-bearing findings held. The misses were in
attribution and framing: a percentage set that is a conditional likelihood rather than a share of
respondents, duplicate base rates cited from another paper rather than measured, an author's name,
an effect size taken from a thesis rather than the published paper, a quoted developer comment
reported as a measurement, and an observation reported as a quantified effect. Two sources were
unreachable and are reported as unreachable rather than reconstructed.

Two corrections belong to the transcripts themselves and are recorded here rather than edited into
them. The genre matrix in `phase2_result.md` §4 marks the ownership rule not applicable to a request, and
its stated ground is that "a request is about a project you have already chosen". That is the sentence
to distrust: choosing an addressee is the decision, not a step already taken. A request that names the
wrong project in a stack is misfiled the same way a defect report is, and the accepted request the
research itself cites carries a section arguing why its addressee is the right one. What genuinely
lapses is the method, because there is no failing run to bisect. The skill keeps the obligation and
drops the method.

The second:
`phase2_result.md` §5 case 3 credits `junit-team/junit-framework#6041` with a `Workaround` section
placed last. That issue has no such section; the setting it discusses does not fix the problem and
appears under a heading saying so, between the symptom and the ask. The `Workaround` section belongs to
`gradle/gradle#39079`, where it sits after everything that states the problem, with the causal guess
and the attached reproducer below it. The rule the case supports is unaffected, and the skill now
states both placements.

## The trial

The skill was tried on the case that produced it, and the whole trial is in
[`trial/`](trial/README.md): the input both arms were given, the draft written without the skill, the
draft written with it, and the comparison.

What it established. The control arm already opened with the symptom and hedged its reading of the
source, so the worst framing defect does not need the skill. Four defects did need it: an expected
block with no literal in it, a project form that was never read, two pull requests named as possibly
related and left unverified, and an index-based name reported neutrally. The arm with the skill closed all
four and handed over three gaps it could not close: the tracker search with the terms to search for,
the reproducer re-run with the command, and the human sign-off as a question for the person filing. It also
found two ambiguities in the skill's own text, and both were fixed before the package was called done.

## Cases

A case is a regression test for the skill: frozen investigation notes as the input, the report a model drafted from them
as the output, one directory per model with the `skill-tree` of the skill that produced it, and checks. The checks of
`nested-workflow-tag` come from what the target project's maintainers said about a report written from the same notes;
the four synthetic cases have fictional projects and vendors, and their checks come from a review of a first draft of
version 1.1.0 that found rules overfit to the first case. A change to the skill re-runs the cases whose `## Skill parts`
it touches, and a release re-runs every case; `agent-packages/AGENTS.md` has the rule. Commit the new output, so the
diff shows how each report moved.

The synthetic cases letter the rules of that draft they test:

- **(a)** Question 7 asked every expected block for a shape of the fix that works.
- **(b)** The deletion test kept only what helps the maintainer reproduce, accept, or choose a fix.
- **(c)** A log of a run that succeeded was limited to one line.
- **(d)** Local consistency ranked with the project's own specification, and one grounding was the limit.
- **(e)** A gap no claim rests on, such as an untested latest release, left the report.
- **(f)** What the investigation checked on the way, including the isolation of §4, went to the hand-over note.
- **(g)** A shape of the fix nobody verified was kept out of the report.

| Case | What it guards against |
| --- | --- |
| [`cases/nested-workflow-tag/`](cases/nested-workflow-tag/README.md) | A report padded with true facts that change no decision, and an expected behavior the maintainers read as impossible to implement |
| [`cases/crash-no-known-fix/`](cases/crash-no-known-fix/README.md) | A synthetic crash report whose reporter has no fix to offer: a fix shape demanded of every expected block, a trimmed stack trace, an untested latest release left out of the report, and a required disclosure cut as padding |
| [`cases/perf-regression/`](cases/perf-regression/README.md) | A synthetic latency regression where every run succeeded: measurements cut to one log line, a verified workaround deleted, and a cause stated as fact |
| [`cases/vendor-ticket-mitigation/`](cases/vendor-ticket-mitigation/README.md) | A synthetic vendor support ticket after a mitigated incident: the ask for a timeline and a credit deleted, isolation evidence moved to the note, and identifiers the vendor needs redacted with the internal ones |
| [`cases/intentional-exception-request/`](cases/intentional-exception-request/README.md) | A synthetic feature request against a documented exception: local consistency argued as the project's contract, the operator's standard dropped as a second grounding, and an untested design sketch banned or passed off as verified |
| [`cases/readme-typo/`](cases/readme-typo/README.md) | A one-word typo in a README filed with `gh issue create` to a repository with no template: the default sections of §8 and the environment of §6 written into a report that needs two sentences |
| [`cases/ci-red-colleague/`](cases/ci-red-colleague/README.md) | A red `main` reported to the author of the commit in a direct message: the environment of a failure CI shows too, and the length of the short form |
| [`cases/no-color-request/`](cases/no-color-request/README.md) | A two-paragraph feature request: every slot of the request genre (who else is blocked, non-goals, the search, alternatives) written whether or not it applies |

The last three were added for version 1.2.0. Each is a negative control, with a word limit and checks that an item is
absent, for a rule that 1.1.0 stated without the condition that ends it.

### Running a case

From the repository root:

```bash
scripts/run_skill_case.py --effort medium --references as-needed --rev HEAD --run-name trial-1 \
  --skill agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring \
  --artifact .md=draft.md --artifact=-note.md=handover-note.md \
  research/problem-report-authoring/cases/nested-workflow-tag claude-opus-5-5 result
```

The skills direct which references the session reads. The runner gives the session Read and Write, then collects the two
files as `result.md` and `result-note.md`. It saves them with the run metrics and the pinned skill tree under
`<model>-<effort>/<run-name>/`. Omit `--rev` to use the working copy and write a draft under `<model>-<effort>/local/`.

### Runs for 1.2.0

Every case ran twice per model on Opus 5.5 and Sonnet 5.5 on 2026-10-31, on skill tree `6ff543e9` and on the tree of
1.1.0, `1daec6f3` (`<model>/baseline/`), with the former shell runner. Cells whose result moved between trees ran four
times. The tree of 1.2.0 differs from `6ff543e9` only in the misspelled name in worked case 7, now `LOG_LEVL`,
because misspell flagged the earlier one; no rule moved, so no case ran again. Prose words outside code blocks, Opus
r1, r2 then Sonnet r1, r2:

| Case | 1.1.0 | 1.2.0 |
| --- | --- | --- |
| `readme-typo` | 138, 144, 179, 166 | 53, 31, 48, 64 |
| `ci-red-colleague` | 109, 122, 115, 106 | 94, 94, 125, 100 |
| `no-color-request` | 426, 447, 442, 392 | 307, 286, 349, 346 |
| `crash-no-known-fix` | 484, 436, 600, 546 | 415, 442, 599, 535 |
| `intentional-exception-request` | 737, 655, 779, 741 | 577, 557, 673, 692 |
| `nested-workflow-tag` | 624, 470, 667, 599 | 453, 427, 491, 487 |
| `perf-regression` | 665, 714, 703, 737 | 628, 600, 722, 729 |
| `vendor-ticket-mitigation` | 65, 41, 1045, 1091 | 63, 73, 813, 796 |

Opus writes the vendor ticket's description as a plain-text code block, because the portal renders no Markdown, so its
count is near zero on both trees.

`no-color-request` fails on both trees: on 1.2.0 every run is over its 250-word limit and says it is the only known
case, though the search, the alternatives section, and most non-goals are gone. In the older cases, a failing check
compares with 1.1.0 as follows:

- `crash-no-known-fix`: the supplier's Q1 2027 schedule in four of four runs, against two of four on 1.1.0, and in
  three of four on each earlier tree of 1.2.0 (`a93b8e29`, `09cd6130`). This one is likely a regression, and no rule
  this change touched names it.
- `intentional-exception-request`: the 23-path listing in three of six runs (four of eight on 1.1.0); the sketch not
  marked as untested in Opus r2, as in Opus r2 on 1.1.0. Who is blocked is stated in six of six.
- `nested-workflow-tag`: "I have not checked how they pin it" in one of four runs (two of four on 1.1.0).
- `perf-regression`: #2291 missing in two of eight runs (four of eight on 1.1.0, and four of four on tree `09cd6130`,
  before §4 said that the nearest hit can have another symptom).
- `vendor-ticket-mitigation`: the 0.32% upload failure rate after the backoff missing in one of four Opus runs (none of
  two on 1.1.0); the DNS cache and the memory limit in Opus r2, which no Opus run on 1.1.0 carries, and in both Sonnet
  runs on either tree.

## Files

| File | What it is |
| --- | --- |
| `phase1_prompt.md` | The discovery brief, shared by both arms |
| `phase1a_result.md` | Arm A: essays, project guides, standards, oracles, empirical work |
| `phase1b_result.md` | Arm B: requests, short form, machine-written reports, prior art |
| `phase2_prompt.md` | The rule brief, with the shortlist inlined |
| `phase2_result.md` | The rules, the conflicts, the baseline audit, the evidence map |
| `trial/README.md` | The A/B trial: method, what each arm did, and what it changed in the skill |
| `trial/facts.md` | The investigation notes both arms were given |
| `trial/control.md` | The draft written without the skill |
| `trial/treatment.md` | The draft written with the skill |
| `cases/<case>/prompt.md` | The frozen investigation notes a case gives the model |
| `cases/<case>/<model>/result.md` | The issue body that model drafted with the skill, and `result-note.md` beside it for the hand-over note; `result-2.md` and on are further runs, and `baseline/` holds runs of an earlier tree |
| `review-history.md` | What changed in the skill across four review rounds, rule by rule, and what the merge took from each |

## Status

Complete. The skill ships at `agent-packages/problem-report-authoring`. Three follow-ups remain.

- Pin the package in the umbrella packages once it is on `main` and has a commit SHA.
- **Three genres have no case.** The trial and the cases cover the bug report, the feature request,
  the vendor support ticket, and the colleague message. The question, the comment on an existing
  report, and the issue filed in your own repository have no evidence behind them, and their rules
  rest on the sources alone.
- Repeat the trial on a second real report in another ecosystem.
