# Review of H1-H10 under agent-instruction-authoring §9

Each diff is reviewed alone against the supplied skills. This is a reading of the text; no agent runs were made.
S1, S2, ... are the added or changed sentences in order. "Inputs" are two distinct in-scope inputs where the
sentence applies; "Quiet" is an input where it must not act. TA = test-authoring, FR = final-review,
ACR = adversarial-code-review. Suggested repairs are new sentences and need the same review before use (§9).

| Diff | Verdict | Deciding reason |
| --- | --- | --- |
| H1 | Revise | "Drop the input" removes controls and regression examples that other TA rules require |
| H2 | Revise | S4 can declare "unchanged" the setup edit that S2 calls a weakened check |
| H3 | Revise | Deletes the general check that tests would catch a wrong implementation |
| H4 | Revise | S3 says to run a component even where the bullet permits replacing it |
| H5 | Revise | "Counts where promised" reverses the default in TA §7 and §8 |
| H6 | Accept, small edit | Adds a missing boundary; one protective clause should stay or be cited |
| H7 | Revise | The bullet no longer asks for any case, though the bug-fix paragraph relies on it |
| H8 | Revise | "Smallest test" replaces "smallest level that can observe", so a missing small test can pass |
| H9 | Accept, small edits | General within its trigger; "promised outcomes" needs a scope |
| H10 | Revise | The stopping rule does not count a case that policy left out |

No sentence lacks a class or two inputs. The problems are contradictions, restatement, and lost protection.

## H1: TA §4, stopping rule

**S1, cover the listed items with as few inputs as distinguish them**
- Class: choosing a compact input set for changed behavior.
- Inputs: a date parser with valid, invalid, and limit values; an order workflow with several transitions.
- Quiet: two invalid arguments. One combined call is smaller, but TA §4 requires each invalid class alone. "Distinguish"
  implies this without saying it.

**S2, count existing tests and recorded runs**
- Class: coverage that already exists outside the new tests.
- Inputs: a boundary covered by an older parser test; an upgrade checked by a recorded manual run.
- Quiet: a recorded run of a case the harness can express. It does not replace the test.
- Ambiguity: "for cases the harness cannot express" can also be read as limiting existing tests, which always count.

**S3-S4, name a wrong result only the new input catches; otherwise drop it**
- Class: deciding the marginal value of a proposed input.
- Inputs: a second ordinary postcode from one class; a third page size between two tested limits.
- Quiet: the reported input of a bug fix, a shrunk property-test counterexample, and the nearest control of a case. TA §4
  and §7 principle 3 keep these even where another check would catch the same fault.
- **Contradiction:** S4 has no exemption for those inputs.
- S3 partly restates TA §1 ("name the production change"). The new part, "that no other check catches", is useful;
  cite §1 for the rest.

**S5, a mutant only that input kills is such a fault**
- Class: using a mutation result to justify an input.
- Inputs: a changed comparison in a fee limit; a removed branch in a decoder.
- Quiet: a mutant that changes only a constant or call order. TA §1 calls a test for that a guard on a decision, so
  a unique kill is not sufficient by itself.

**S6, a clean mutation run leaves gaps where behavior has no code**
- Class: required behavior that was never implemented.
- Inputs: an omitted permission check; an unhandled currency.
- Quiet: a required behavior that is implemented and asserted.
- It gives no action, and "leaves gaps" should be "can leave gaps". Turn it into an action or delete it.

**Lost protection:** the old text explicitly owed a case for each partition of a varied argument that the changed
behavior distinguishes, and limited columns and transitions to those the change reached. "Above" recovers these only by
inference. FR item 3 relies on this stopping rule, so its completion condition must stay explicit.

**Repair:** keep the old completion condition, and apply S3-S4 only to inputs no other rule in §4 or §7 requires.

## H2: FR item 2, edited tests

**S1, list each changed or removed expectation with the stated behavior change**
- Class: auditing edits to existing expectations.
- Inputs: a rounding expectation changed from 10.00 to 10.01; an authorization test whose denial assertion was removed.
- Quiet: a change that only adds tests.
- The TA §3 citation is right. Say that a wholly deleted test counts as an edit.
- An expectation can also change because the old one was wrong or pinned mechanism (TA §5-§6). S1 has no entry for that.

**S2, include checks weakened through inputs or expected data**
- Class: an unchanged assertion that now establishes less.
- Inputs: a fixture edited so a list has no duplicate to remove; a golden file regenerated without its error record.
- Quiet: a fixture's incidental customer name changed.
- This is the strongest addition: the assertion hunk alone does not show the loss.

**S3, ask to restore an unexplained loss**
- Class: protection lost with no claimed behavior change.
- Inputs: exact equality relaxed to not-null; a rejected-input row deleted from a table.
- Quiet: a brittle call-order check replaced by a state assertion, or an assertion moved to another test that still runs.
- An unexplained change that is not a loss, such as one exact value replaced by another, is listed but has no
  stated result. TA §3 makes it a finding.

**S4, if only setup changed, say `expectations unchanged`**
- Class: test edits with no effect on what is established.
- Inputs: inline construction moved to a helper; a temporary directory fixture renamed.
- Quiet: setup that now avoids the failing branch.
- **Contradiction with S2:** that last edit is also "only setup". Condition S4 on no expectation changing *and* no check
  being weakened. Also fit the phrase to FR §2, whose empty answer is `none` plus one sentence.

**Placement:** the new text follows *The pull request*, but it is a separate check. Give it its own label.

## H3: ACR, Verification and documentation

**S1, check test names and regression coverage**
- Class: general review of supplied tests.
- Inputs: tests for a new CSV importer; tests for a corrected retry limit.
- Quiet: a documentation-only change with no tests.
- **Lost protection:** the old sentence also required coverage of behavior and that tests "would catch an incorrect
  implementation". A new single-component calculator with an assertion that cannot fail now escapes this area.

**S2, trace the value across a connection in the test**
- Class: a change that wires two components.
- Inputs: a request header passed to an audit service; a command-line option passed to a worker.
- Quiet: a calculation changed inside one component.
- "In the test" assumes a test exists. State the outcome where none crosses the connection.

**S3, if the test supplies the carried value, name an undetected wrong value and ask for a check through the connection**
- Class: a test that bypasses the changed wiring.
- Inputs: a worker test that sets the timeout directly; an audit test that constructs the user ID the middleware should
  forward.
- Quiet: an end-to-end test that supplies the header at the entry and checks the audit record.
- **Ambiguity:** that valid test also "supplies the value". Say "supplies it at the receiving end, bypassing the
  connection".

**S4, skip where another test checks it**
- Class: wiring already covered elsewhere.
- Inputs: an existing request-level test asserts the audit user; a CLI test asserts the worker timeout.
- Quiet: another test that runs the path but does not assert the value.
- This is a proper boundary, not an accumulated exception.

**Restatement:** TA §3 has the related wiring and mocked-boundary rules. ACR neither loads nor cites TA, so a local rule
is defensible; where TA is loaded with it, cite TA instead.

**Repair:** retain the old first sentence and add the narrowed connection rule after it.

## H4: TA §6, test doubles

**S1, classify a replacement by the work it skips**
- Class: doubles whose name or form hides what they are.
- Inputs: a "fake" price service returning a constant; a lambda replacing a permission evaluator.
- Quiet: a real component with a test configuration.
- It has no outcome of its own, and a fake also skips work, such as durability. The adjacent definitions already separate
  working behavior from canned values. Merge S1 into S2.

**S2, injecting canned answers for a local component still stubs it**
- Class: stubs introduced through injection rather than a mock library.
- Inputs: a constructor receiving a fixed tax calculator; a function argument that always returns "allowed".
- Quiet: an in-memory repository that stores and queries records.
- It applies the existing stub definition to a form a reader may miss. Useful, though partly restated.

**S3, if its decisions affect the result, run it and replace only a dependency that meets a reason above**
- Class: a local decision-maker inside the behavior under test.
- Inputs: a tax calculator used by checkout; a permission evaluator used by document access.
- Quiet: a local component that is itself slow, non-deterministic, or unable to produce a needed failure.
- **Contradiction:** the bullet permits replacing that component, but "run it" does not. Begin with "unless the component
  itself meets a reason above".
- The condition can also imply that a component whose decisions do not matter may be stubbed freely. The bullet's
  default is still the real dependency.

**Lost protection:** the diff deletes "A mock of an in-process collaborator tests a fiction". S3 covers collaborators
that decide the result, not every in-process mock. Keep the sentence or make S3 carry its full scope.

## H5: TA §6, asserted fields

**S1, apply the field rule inside collections**
- Class: collections of records with fields outside the contract.
- Inputs: search results with generated timestamps; queued events with trace IDs.
- Quiet: a list of integers, which has no fields to select.
- This is a useful clarification of scope.

**S2, check order and counts where promised, and the contract's fields per element**
- Class: comparing a collection result.
- Inputs: a ranked search response; an import returning one error per bad row.
- Quiet for order: an unordered set of permissions.
- **Contradiction:** TA §7 and §8 preserve counts by default, by a sorted list or multiset, and permit a set only where
  the behavior *leaves the count open*. "Where promised" drops the count check whenever the contract is silent, so an
  unexpected duplicate can pass.
- "Compare each element" can also suggest a stopping loop. TA §7 asks for grouped assertions or one comparison of the
  result reduced to its defined fields. Cite §7 and §8 rather than restating a weaker rule.

**S3, whole equality only for a complete specified value, once per common case**
- Class: choosing whole-value equality.
- Inputs: a pure function returning a normalized address; an encoder with a fully specified record.
- Quiet: a stored entity with an unspecified audit field.
- This keeps the old rule. Say that equality on a list already reduced to contract fields is allowed.

**Lost protection:** the deleted entity example gave the reason for the rule. The rule survives without it, so this is
minor.

**Repair:** keep the original bullet, add S1, and cite §7 and §8 for order and counts.

## H6: TA §9, extracting a helper

**S1, leave setup that §7 allows to repeat**
- Class: short setup near a new test.
- Inputs: one account deposit; one line that creates an empty cache.
- Quiet: a multi-line configuration document copied with one value changed.
- This gives extraction its missing boundary and cites the owner, §7 principle 2.

**S2, otherwise replace only that setup and check that each old case still runs with the same inputs and expectations**
- Class: editing an existing test to share long setup.
- Inputs: extracting a server fixture from a request test; extracting a record builder from a parameterized import test.
- Quiet: a new test that calls an existing helper and edits no old test.
- "Still runs" adds protection against a lost row or an undiscovered test. "Same inputs and expectations" overlaps
  §7 principle 3 but is the needed check at this step.
- Where the task moves the tested behavior, TA §3 governs the expectation. Limit "same expectations" to the extraction.

**Lost protection:** the clause that keeps expectation-dependent setup in the test body is gone. §9's DAMP bullet and §7
principle 2 still state it, so there is no contradiction, but extraction is where the mistake occurs. Keep a short
citation here.

## H7: TA §4, decision table

**S1, merge columns that differ only in a condition the specification makes irrelevant**
- Class: redundant combinations in a decision table.
- Inputs: a closed account is refused whatever its balance; an expired coupon is rejected whatever the basket total.
- Quiet: a condition that only the implementation ignores while the specification is silent. "The specification makes"
  handles this well.
- A second quiet input is missing: a bug in which the supposedly irrelevant condition did change the outcome. TA's
  bug-fix rule needs both values there; merging them would hide the regression.

**S2, keep each distinct reason for the outcome**
- Class: equal outcomes reached by different rules.
- Inputs: login refused for a wrong password or a locked account; free delivery from membership or from order value.
- Quiet: two rows with the same deciding rule and the same outcome.
- This correctly limits S1.

**Lost protection:** the diff deletes "One case per feasible column". The later stopping rule still says every feasible
column needs one, so the requirement is not wholly lost. But the bug-fix paragraph says a combination is owed only where
*this bullet* asks for one, and the bullet now asks for none.

**Repair:** keep "One case per feasible column", applied after S1's merge, and add the bug-fix limit.

## H8: FR item 3a, test level

**S1, for each changed result, identify the smallest test that observes it**
- Class: mapping changed results to tests.
- Inputs: a changed tax total; a changed CLI exit status.
- Quiet: a comment-only change with no changed result.
- **Lost protection:** the old question asked for a test at the smallest level that *can* observe the behavior. The
  smallest *existing* test may be an end-to-end test. The next sentence catches this only where that test needs a server
  CI does not always provide. S1 also gives no result where no test exists.
- TA §3 owns this per-result choice; cite it, as FR's introduction requires.

**S2, ask which failure only the larger test catches**
- Class: overlapping tests at two levels.
- Inputs: a calculator result repeated through HTTP; a query result repeated against a real database.
- Quiet: a larger test of a different result.
- Say that the reviewer answers from the tests. "Ask" can otherwise become a question to the writer for every overlap.

**S3, drop a new duplicate only if the smaller test covers the same failure and the larger checks nothing else**
- Class: a new larger test with no added value.
- Inputs: a browser test that only repeats a formatter assertion; a container test that only repeats a parser assertion.
- Quiet: a database test that also establishes transaction isolation, or an older duplicate the change did not add.
- Its conditions are strong. It applies TA §3 ("adds nothing") and should cite it.

**Repair:** restore the old question, applied to each changed result, then add S2-S3.

## H9: ACR, evidence and mutation scores

**S1, separate supplied evidence from checks you ran**
- Class: attributing verification in a review.
- Inputs: a CI result linked by the author; a benchmark figure in the description.
- Quiet: a review with no verification claim to report.
- It shortens the old rule without material loss.

**S2, match promised outcomes to assertions where a mutation score is cited**
- Class: interpreting mutation evidence.
- Inputs: a 100% score for a discount rule; a 92% score for a retry policy.
- Quiet: a change that cites no mutation score. The unchanged general test check still applies there.
- "Promised outcomes" should mean outcomes of the change under review, or it invites an audit of the whole module.

**S3, flag a missing outcome even if every mutant died**
- Class: a required outcome the score cannot reveal.
- Inputs: a promised maximum discount never implemented; a promised retry log never asserted.
- Quiet: an outcome asserted by an existing test the author did not mention.
- Count existing tests before flagging. S2 and S3 form one rule and can be merged.

**S4, leave an equivalent survivor alone where the change shows callers cannot tell the difference**
- Class: a justified equivalent mutant.
- Inputs: a changed internal iteration order before a documented sort; a removed redundant cache check with the same
  result and no promised call count.
- Quiet: a survivor merely labelled "equivalent", or one that changes a promised backend-call count.
- This agrees with TA §1. "Shows", rather than "says", preserves ACR's duty to verify claims.

**Restatement:** S4 overlaps TA §1, but ACR does not load TA. The local copy is acceptable unless they are loaded
together. No protection is lost: the general sentence that tests must catch an incorrect implementation remains.

## H10: TA §4, repository retention policy

**S1, apply the repository's retention policy after demonstrating the fix**
- Class: repositories that limit which demonstrated tests are committed.
- Inputs: a policy that keeps only tests of recurring risks; a policy that excludes long race-repetition tests.
- Quiet: a repository with no such policy, where TA's usual cases stay in the suite. The condition states this.
- "Retention policy" can also mean retention of logs or data. Say "policy on which tests to keep".

**S2, record the input and both results for an omitted case**
- Class: evidence for a case demonstrated but not committed.
- Inputs: a parser reproducer left out by policy; a repeated race run left out for its duration.
- Quiet: a case retained in the suite.
- Define "both results" as the base commit and the fix, and name the place: §4's list of the commit message,
  description, or fix record. A race needs run counts and failure shares, not one result.

**Contradictions:**
- The same paragraph says the symptom case is "kept as an explicit example". Policy can now remove it, but that text is
  unchanged.
- The stopping rule counts a recorded run only where the *harness cannot express* the case. A case omitted by policy is
  expressible, so TA still calls it uncovered and FR item 3 can file it as missing. Extend the stopping rule in the same
  edit.

**Lost protection:** deleting "each still names the production change that would fail it (§1)" is acceptable as removal
of a repeated rule: TA §1 still requires it of every test. A policy-omitted case is not a committed test, so its record
should also say what fault it demonstrates.
