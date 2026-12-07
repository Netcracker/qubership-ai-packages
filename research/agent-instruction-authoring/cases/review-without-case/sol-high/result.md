## Change 1

| Changed sentence | Class | Two inputs |
| --- | --- | --- |
| Dependency guarantees sourced outside an ADR | Facts needed to understand a decision | A base image’s documented certificate import and a database driver’s documented transaction behavior |
| Rule citations outside their own record | References that need a repository qualifier | An API ADR citing a schema rule in a sibling repository and a release ADR citing a signing rule in a tooling repository |
| Cited records listed under Related ADRs | Records a reader needs to locate | A retry ADR citing a numbering-free predecessor and a storage ADR citing a record in another repository. A retired number mapped in Context has no link target. |
| One requirement in one rule | A single authoritative statement of a requirement | An authentication requirement repeated under two topics and a backup retention requirement repeated for two components |
| Rule numbers, with a section and quote for older records | References that let a reader locate the requirement | A numbered encryption requirement cited in Justification and an unnumbered release requirement cited in a superseding record |
| External rule citations name the subject | Citations that identify a rule without copying its decision | A retry-limit citation in an API ADR and a supported-region citation in a deployment ADR |
| “A restatement drifts.” | The reason to avoid copying rule text | A copied retry count that diverges after an amendment and a copied retention period that diverges after a supersession |
| Restating a rule in its own record with its number | Sections that explain, qualify, or verify a local requirement | Negative explaining an upgrade cost and Confirmation naming a test for a startup requirement |
| Rule numbers in summary tables | Tables that index requirements | A component-to-rule matrix and an implementation coverage table |
| The citation removal test | References that affect a check, reason, or cost | A rule defining which endpoints a test covers and a rule explaining why an approver accepts a migration cost |
| Leaving out citations that only show familiarity | Citations that add no needed information | A neighboring ADR cited because it also mentions tokens and a logging rule cited solely to remind readers it still applies |
| Binding rules apply regardless of citation | Applicability independent of a citation | A new dependency checked against an uncited dependency rule and a refactor checked against an uncited interface rule |
| Rewriting a rule that reads unclearly without a citation | Requirements whose own wording leaves a gap | A timeout rule with no triggering operation and a file permission rule with no named subject |
| Leaving out a pointer rule and placing a needed link in Justification | References that explain a decision without creating a requirement | An authentication ADR pointing to a platform trust decision and a deployment ADR pointing to a rollback decision |
| Prepublication check of the Rules | Running the named checks across related records | A logging ADR containing a pointer-only rule and a storage ADR citing a neighboring record that contributes no constraint |
| Prepublication check of citations outside Rules | Running the named checks in explanatory sections | Context copying a retention limit and Consequences citing an unrelated availability rule |

- “Where its source is a decision record, cite its rule by what it is about instead (**One home**).” The class is dependency guarantees established by another ADR, such as a platform certificate-loading rule and a release platform’s artifact-signing rule. The source distinction supplies a boundary under Rule 4. The instruction to cite by subject repeats **One home**, so Rule 7 makes that part a patch.
- “No requirement belongs here, and no rule of this record or another is restated (**One home**).” The class is requirements copied into Context, such as a local timeout rule and another record’s retention rule. The added clause repeats the Context restriction under **One home**. Rule 7 calls for the citation alone.
- “Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record.” The class is references to requirements outside **Rules**, such as an implementation note citing an upgrade requirement and Confirmation citing a configuration requirement. Rule 7 makes this a patch because **One home** already sets the citation’s level of detail.
- “A rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement.” The class is rules with no independent requirement, such as a storage rule that copies a backup requirement and an API rule that only points to a logging requirement. The added limb about copying repeats **One home**’s requirement to state each requirement in one rule. Rule 7 makes that limb a patch.

Verdict: contains patches

## Change 2

Each changed sentence has a class and two inputs. A replacement for a deployment readiness wait and a replacement for a package client’s retry mechanism both let a reviewer compare fault selection, attempt timeouts, deadline overrun, run evidence, and any loss of failure diagnostics.

| Changed sentence | Class | Two inputs |
| --- | --- | --- |
| Compare the old and new mechanisms on two faults | Reviewing failure behavior after a mechanism replacement | A deployment wait encountering a missing artifact and a client retrying an unresponsive peer |
| Count each attempt at its timeout | Computing the duration of a retry under a blocking fault | A readiness probe using its default request timeout and a package client with an unbounded read |
| Count deadline overrun | Reviewing a deadline checked between attempts | A polling script that sleeps after a probe and a client that backs off after a timed-out attempt |
| Request a run with elapsed time and output | Obtaining evidence for the replacement’s failure behavior | A failed rollout run with its diagnostic and a package fetch run with its timeout output |
| Request the old failure bound or diagnostic | Reviewing regressions in failure time or output | A replacement readiness check that waits longer and a replacement build target that drops the failing command’s error |

- “Where the change replaces a mechanism (a build target, a wait, a client, a deployment step), say from the old code and the new how long each takes to fail and what each prints, on two faults: the one the old mechanism met most often, which its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt waits longest.” Comparing the old and new mechanisms is a review action. The sentence also spells out the fault selection and comparison that `test-authoring` §3 already prescribes. Rule 7 calls for a citation for those requirements.
- “On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning.” Rule 7. This copies the timeout calculation from `test-authoring` §3.
- “Count a deadline checked before each attempt as overrun by up to one attempt and one sleep.” Rule 7. The same deadline calculation already appears in `test-authoring` §3.
- “The request is a run of that fault on the new mechanism, with its duration and its output.” Rule 7. The review form can ask for the evidence prescribed by `test-authoring` §3 by citation. This sentence repeats the run and its required evidence.
- “For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output.” Rule 7. Both remedies already live in `test-authoring` §3.

Verdict: contains patches

## Change 3

### `SKILL.md`

| Changed sentence | Class | Two inputs |
| --- | --- | --- |
| State the goal when another route may exist | Reports in which the attempted step leaves the task unclear | A user blocked while exporting a build report and an operator blocked while rotating credentials |
| A maintainer who knows another route answers the goal | Why a report needs the task behind a chosen step | Export through a supported CLI and rotate credentials through a management console |
| A crash, red build, typo, or broken page supplies its own goal | Symptoms that already convey what needs to work | An application crashing on launch and an installation page linking to a missing file |
| Test for a task stated independently of the API | Detecting when the report names only the attempted method | An issue about a failed bulk import and a chat asking how to inspect queue latency |
| Isolate ownership where more than one project could own the defect | Failures that cross a project boundary | A client and proxy disagreeing about redirects and a plug-in failing under its build host |
| The location itself supplies ownership evidence | Defects directly visible in the target’s artifact | A misspelled option in the target README and a dead URL in its release notes |
| The nearest hit can describe a different symptom | Search results related enough to distinguish | An export issue affecting a different format and a deployment failure at a different stage |
| A search that found nothing belongs in a search field or the hand-over note | Reporting an empty duplicate search | A tracker form that asks for the query and a mailing list with no search field |
| Dependencies are stated when several reports exist or a related one is known | Reports whose coordination matters to triage | A protocol change spanning client and server and a report linked to an existing parser issue |
| A single report without a known relative omits dependencies | Reports with no coordination information to convey | A wrong default in one CLI and a broken anchor in one manual |
| The observation can supply its own grounding | Failures whose expected outcome is evident in the observation | An application exiting unexpectedly on startup and a documentation link returning 404 |
| State weak grounding plainly | Expectations based on local use | A script relying on an undocumented default and an integration relying on an undocumented response field |
| Label evidence where its provenance could be confused | Reports mixing sources or presenting a single evident source | A report combining the author’s run with a customer log and a report consisting of the author’s pasted run |
| Disclose substitutions only when they occurred | Reporting redaction or substitution | A replaced internal hostname and a removed token in a log |
| Version layers that can change the outcome | Version-dependent reproduction chains | A rendering defect dependent on the browser and a chart failure dependent on the cluster API |
| The README typo example | File defects whose tooling version is irrelevant | A misspelled environment variable and an incorrect command option in setup instructions |
| Test whether each relevant layer has a version | Checking version coverage along the reproduction chain | A deployment depending on the operator version and a device crash depending on the OS build |
| Open an untemplated report with the core | Opening structure without a project form | A plain-text report of a CLI error and a tracker issue about a failed configuration reload |
| Order the conditional parts after the core | Optional material in an untemplated report | A dead link evident from the URL and a deployment failure that needs versions, a reproducer, and a workaround |
| Omit headings when the report fits in a few sentences | Reports whose parts remain clear in continuous prose | A wrong environment variable on a configuration page and a dead link on an installation page |
| Let the form replace the default order | Channel-mandated field order | A bug form with expected behavior first and a support form with environment fields first |
| Use the genre’s slots and omit inapplicable ones | Short requests and questions | A request with no known alternative and a focused question about a documented default |
| Skip checklist items whose rules do not apply | Applicability of review checks | Redaction on untouched public output and ownership isolation for a typo in the target’s own files |
| Answer applicable items with text or a finding | Evidence in the review | A stated build identifier and an omitted expected exit status |
| Keep review answers in the review or hand-over note | Review findings distinct from report content | An unavailable duplicate search and an explanation of why diagnostic evidence was trimmed |
| Apply reduced checks to internal and self-filed issues | Review for an internal audience | A service incident filed in a team backlog and a documentation defect filed by its future fixer |

The revised checklist questions invoke the corresponding checks. Their classes and inputs are as follows.

| Checklist question | Class | Two inputs |
| --- | --- | --- |
| Goal | A step with another possible route to the task | Report export through a CLI and credential rotation through a console |
| Ownership | A defect with more than one plausible owner | A plug-in and host failure, and a client and proxy failure |
| Duplicates | A search with or without a useful result | An open duplicate suitable for a comment and a tracker search that found nothing |
| Count | Reports requiring a dependency decision | Two coordinated protocol reports and two independently fixable defects under one owner |
| Grounding | An expectation that needs support beyond the core | An undocumented output relied on by a consumer and a regression governed by a compatibility promise |
| Attribution | Evidence whose origin could be mistaken | Customer logs next to a local run and a CI recording supplied by another maintainer |
| Reproducer | A reproduction chain with version-dependent layers | A mobile crash affected by the OS and a deploy affected by a chart version |
| Redaction | Changed evidence that needs a disclosure | A log with a removed token and a reproducer with substituted hostnames |
| Form | Required fields or the conditional structure used in their absence | A tracker with named fields and an untemplated mailing-list report |
| Request | Required content and conditional slots in feature requests | A small CLI capability request and a compatibility request with an alternative to address |

Three sentences in §8 carry legitimate instructions about structure and also repeat content owned elsewhere.

- “Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected.” Rule 7 applies to the repeated definition of the core. The untemplated opening rule can invoke the named core from §7.
- “The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); the reproducer, where reproducing takes more than opening the place the report names or running the command it pastes; the workaround, where one exists; the analysis, marked, where you have one.” The order and the reproducer threshold have a home here. Rule 7 applies to the repeated grounding, version, workaround, and marked-analysis conditions.
- “A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings.” Rule 7 applies to the request portion of the added clause. `request-genre.md` already gives the request slots their conditions and governs headings for short requests.

### References

| Changed sentence | Class | Two inputs |
| --- | --- | --- |
| Colleague message goal row | When a chat needs the task behind the step | Asking how to export results and asking how to restore a local database |
| Colleague message rule for trimming linked output | Short chat messages with a complete run available by link | A compiler error with a CI link and a rollout timeout with a job link |
| Colleague message tool-version sentence | When local tool versions matter to a shared observation | Output that differs by formatter release and a crash that occurs under both the local and CI installations of the same runtime |
| Backlog wording retaining the expected-behavior test and acceptance criterion | Internal requests with a checkable outcome | A backlog request for shorter recovery time and one for a new access role |
| Self-filed issue wording | A durable issue whose filer already has the working context | A documentation repair and a local regression fix |
| Request currency and prior-proposal sentence | Current capability and prior requests as evidence | A CLI option already present in the latest release and a previously declined API proposal |
| Every request carries the first two slots | The problem and acceptance criterion in every request | A pagination request and a request for smaller backups |
| Other slots are conditional | Requests with different supporting facts | A small output-format request and a default change with compatibility costs |
| Slots are content independent of headings | Short feature requests | A two-paragraph CLI flag request and a short request to expose an existing export format |
| Affected parties and cost, including the condition and its two instructions | When reach and cost affect approval | A known blocked downstream integrator and a costly new dependency with one known requester |
| Out-of-scope heading and its instruction | Requests that imply a plausible adjacent change | A timeout option that could be read as a retry redesign and a report export that could be read as a new API |
| Prior-proposals heading and the one-sentence link and difference | Where prior work or process makes the search relevant | A rejected proposal with a new constraint and a form requiring a duplicate search |
| Alternatives heading and placement instruction | An alternative a maintainer would plausibly propose | A supported CLI workaround and an existing configuration switch |
| Grounding a genuinely new need in the task and cost | Requests with no prior promise | A new export needed for an audit and a new quota display needed for capacity planning |
| Backlog slots and the acceptance criterion | Applying the request genre to internal work | A cache-control request in a platform backlog and an internal request for a status endpoint |

- “Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none” repeats §3’s goal boundary in the colleague-message table. The chat-specific how-to scope can stay with a citation to §3. Rule 7 makes the repeated condition and examples a patch.
- “The versions of your tools only where the failure could depend on them; a failure CI shows too does not” repeats §6’s version-relevance rule. Rule 7 calls for a citation for that clause. The CI clause also lacks a sound boundary under Rule 4. CI can reproduce a failure precisely because it runs the same affected compiler or runtime.
- “A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives.” The slot definition has its own purpose. Rule 7 applies to the repeated instruction on failed settings, which §3 already assigns to the problem statement. The once-per-fact instruction also repeats the report-wide rule in §§7 and 9.
- “Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says.” Rule 7. §4 already assigns the query to a search slot when one exists, with the hand-over note as the fallback. The copy also narrows that slot to a required field.
- “One kind moves: a setting you tried that does **not** solve the problem is a negative result rather than an alternative, and it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says.” Rule 7. This restates §3’s distinction and placement instead of citing it.

### Worked cases

| Changed sentence or example line | Class | Two inputs |
| --- | --- | --- |
| Each case pairs a failed draft with a report that serves | A worked repair illustrating a check | An ambiguous expected value and a report padded with unrelated environment facts |
| Cases 1 to 6 share a build-tool and test-framework investigation | Applying general checks across the artifacts in that investigation | A missing method name in a build report and missing invocation arguments in a framework report |
| The constructed seventh case shows a core-only report | A defect evident from a small comparison | A wrong environment variable in a guide and a wrong option in a quickstart |
| The two published reports are further examples for cases 1 to 6 | Published examples that substantiate the worked repairs | The cited build-tool report and the cited test-framework report |
| The draft carried five headings | Overstructured reports for directly visible defects | A typo report padded with version and history sections and a bad-link report padded with tracker search and browser details |
| Every part beyond the core failed its condition | True facts that do not earn a place in a short report | An irrelevant OS version for a misspelled variable and introduction history for a wrong file path |
| The repair uses a title and the core | Short reports with enough evidence to act | A misspelled setting and a misnamed option |
| Sample title | Titles that name the discrepancy | A documented environment variable differing from the code and a documented flag differing from CLI help |
| Sample first sentence | Locating the defective instruction at a specific revision | A wrong variable in a logging section and a wrong option in an installation section |
| Sample second sentence | Showing actual and expected behavior with adjacent evidence | An ignored variable beside the variable the service reads and a rejected flag beside the accepted flag |
| Move the search, history, and offer to the hand-over note | Applying the report and hand-over distinction in a worked example | A typo with a completed tracker search and a dead link with a patch offer |

Verdict: contains patches

## Change 4

| Changed sentence or entry | Class | Two inputs |
| --- | --- | --- |
| Observe red before the fix and green after it | Establishing that a regression test catches the defect | A parser test for an empty field and a cache test for stale data after invalidation |
| Check that the base failure names the symptom | Distinguishing a reproduction from a test that cannot run against the base | A parser returning the wrong value and a cache returning a stale entry, each reachable through an interface available on the base |
| A test nobody has seen red is a claim | Regression evidence still owed | A test for a timeout boundary first run after the fix and a test for an incorrect default first run after the fix |
| Defer pull request wording to `change-description-authoring` and supply red evidence on request | Ownership of the written description and evidence for a review | A retry regression shown by a failing test-first commit and a serialization regression shown by failing output with its file and line |
| Detect a regression test with no observed failing base run | Recognizing missing evidence in a test review | A boundary test run only on the fixed branch and a test-first commit whose test was never executed |
| Ask in the checklist whether the test was seen red on the base | Invoking §1 during review | A CLI exit-status regression and a parser regression |

The changed text keeps the test requirement in `test-authoring` and cites the skill that owns the pull request description. One unchanged row in §3 still says that a private-helper fix’s red run is in the pull request. That conflicts with the new delegation and with `change-description-authoring`’s Verification rule. Rule 7 calls for reconciling that row in the same edit. The conflict comes from the unchanged row.

Verdict: general change
