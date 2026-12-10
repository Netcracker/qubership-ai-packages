# Is the spec "proven"? No. It is well-supported on the inputs we have seen.

I did not inspect the spec or the goldens. This assessment is based only on the three evidence types you described. Each one is real evidence, but none of them can show that the spec agrees with the legacy service on inputs nobody has tried. Only the legacy stand can show that. So the stand should stay in the loop, but its use can be made systematic.

## What each piece of evidence actually shows

| Evidence | What it shows | What it does not show |
|---|---|---|
| 5,000/5,000 goldens match | The spec agrees with legacy on those 5,000 inputs. | Anything about inputs outside that sample. Goldens usually follow production or test traffic, so rare paths, boundaries and odd combinations are probably underrepresented. If the spec was built or tuned against these goldens, the match is a training-set score, not a validation score. |
| 98% mutation score over configuration knobs | The goldens are sensitive to the knobs: changing a knob usually breaks some golden. | Whether the spec's logic is correct. Mutating knobs tests the goldens, not the spec's code. Rule precedence, deny-overrides-allow ordering, default and fall-through behavior, and operator and boundary errors are not mutated. The surviving 2% may hide real untested behavior, not only equivalent mutants. |
| Complete pairwise coverage over 14 dimensions | Every pair of values of the spec's dimensions appears in some test input. | Completeness relative to the spec's own model of the input space. A dimension the spec's authors never modeled can't be covered. Pairwise also says nothing about 3-way or higher interactions, and authorization rules are often conjunctions of three or more attributes. It doesn't say the covered pairs were checked against legacy, only that they were generated. |

## What we are missing

1. **An independent oracle on fresh inputs.** All three signals are tied to the same 5,000 goldens or to the spec's own structure. We need new inputs that were never used to build the spec, with legacy's answers.
2. **Unmodeled dimensions.** Examples: hidden or persistent state (sessions, caches, prior decisions), time (expiry, time of day), ordering of rules or requests, data held in external stores, deployment or config flags on the stand, legacy version quirks, input normalization (case, whitespace, encoding, nulls), and error or malformed-input behavior.
3. **Higher-order interactions.** Pairwise coverage is weak for rule engines. Bugs often need three or more conditions at once.
4. **Spec-side coverage by the goldens.** We don't know which spec branches and rules the goldens exercise. Unexercised branches are unverified, however they score on mutation.
5. **Code-level mutation of the spec.** The current score covers knobs only.
6. **Non-functional behavior.** Error codes and messages, partial failures, timeouts, nondeterminism and concurrency. Matching on "allow/deny" alone may hide differences here.
7. **A record of what is unknown.** Right now the claim "proven" has no stated scope.

## What I would add

1. **Holdout check on the goldens.** Find out how the goldens were used. If they guided the spec, record a fresh batch from the stand (or fresh production traffic, replayed or shadowed) and treat it as the real test. Report the mismatch rate with a confidence interval, not just "all pass".
2. **Automated differential testing against the stand.** Run property-based or generative inputs through both the spec and the legacy stand and diff the results. Use several generators:
   - random inputs with realistic distributions;
   - boundary and adversarial inputs (empty, max, null, unicode, duplicates, near-expiry);
   - stratified sampling over rare rule paths.

   Every mismatch becomes a new golden, and the spec or the generator is fixed.
3. **Stronger combinatorial coverage where it is cheap.** Use 3-way coverage on the dimensions that interact in the rule logic, and constraint-aware generation so infeasible combinations don't waste budget. Check that the 14 dimensions were derived from legacy behavior, not only from the spec's design.
4. **Coverage of the spec by the goldens.** Measure line, branch and rule coverage of the spec under the goldens. For every uncovered branch, write a targeted query for the stand.
5. **Code-level mutation testing of the spec** (operators, constants, rule order, default branches), run against goldens plus the new differential corpus. Triage the surviving mutants. Each one is either equivalent or a missing test, and each missing test is a question for the stand.
6. **Stateful and sequence tests** if the service has any state or time dependence, including repeated calls and reordered calls.
7. **Error and edge-path comparison.** Compare the full response, not only the decision, and include malformed input.
8. **Written scope and exit criteria.** Replace "proven" with a stated claim, for example: "the spec agrees with legacy on N fresh differential cases across all rule paths, with 0 mismatches, branch coverage of X%, and known gaps A, B, C". Keep a list of known unmodeled areas.

## How I would answer your lead

The current evidence is strong for the common paths and for the knobs we have modeled. It is a reasonable basis for relying on the spec for those. It is not a basis to stop asking the stand, because the stand is the only independent oracle for the rest. A better plan is to stop asking the stand ad hoc and turn it into a continuous differential harness. Then the questions are cheap and automatic, the budget is explicit, and the stand can be retired when the exit criteria in item 8 are met and stay met over a run of fresh samples.
