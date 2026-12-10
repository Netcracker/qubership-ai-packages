# Is the spec "proven"? No. It's well-fitted, and that's a different claim.

I haven't inspected the repo or the goldens. This answer rests on what the three evidence items can and can't show. The "check first" points below are where my assumptions could be wrong.

## What each piece of evidence establishes

| Evidence | What it shows | What it doesn't show |
|---|---|---|
| 5,000 goldens match | The spec reproduces the legacy on those 5,000 inputs. | Anything about inputs drawn differently. If the goldens were used while building or tuning the spec, they're a training set, and a match is expected. |
| 98% mutation score over config knobs | The goldens are sensitive to the spec's own parameters. Change a knob and some golden fails. | Whether the legacy behaves like the spec where no golden looks. The score is about test sensitivity, not fidelity. |
| Pairwise coverage of 14 dimensions | Every pair of values of the spec's dimensions co-occurs somewhere. | Whether those 14 dimensions are the legacy's dimensions, whether the value sets are complete, or whether 3-way and higher interactions are covered. |

All three measure the spec against the spec's own model of the world, plus one sample of legacy behavior. None of them measures the legacy against anything independent of that model. "Proven" would need a claim about the whole legacy input space. This is evidence about a sample.

## Specific gaps

1. **Sampling distribution.**
   - Goldens recorded from real traffic or a hand-built set over-represent common paths. A match there says little about rare paths, and rare paths are where authorization-like rules do surprising things.
   - A clean 5,000-for-5,000 match only bounds the error rate at about 3/5000 = 0.06% (rule of three, 95%), and only for inputs distributed like the goldens. It says nothing about off-distribution inputs.
2. **Circularity.** If the spec was iterated until the goldens passed, the goldens aren't validation data. Check first: were any goldens held out and never used during development?
3. **Mutation scope.**
   - Mutating only knobs tests the parameters you chose to expose. It doesn't mutate rule precedence or ordering, deny-vs-allow overrides, default or fallthrough branches, missing-field handling, or error paths.
   - The 2% surviving mutants are behavior the goldens can't distinguish. That is exactly where the spec's answer is a guess.
4. **The dimension list is the spec's model.**
   - Pairwise completeness is relative to 14 dimensions someone chose. Behavior depending on a 15th factor is invisible to it. Candidates: caller identity or tenant, time or date, locale and case sensitivity, Unicode normalization, string length limits, null versus absent versus empty, ordering of rule or list inputs, legacy version or config flags, and backing-data state.
   - Authorization-style logic is dominated by precedence and override interactions, which are often 3-way or higher. Pairwise won't reliably hit them.
   - Boundaries inside each dimension, such as off-by-one limits, wildcard edge cases and empty sets, depend on which values were chosen. Pairwise says nothing about them.
5. **Statefulness and sequences.** If decisions depend on prior calls, such as caches, counters, sessions or revocations, single-shot goldens can't see it.
6. **Error and malformed inputs.** Do the goldens include rejected, malformed or oversized requests? Does the spec match legacy error codes, messages and partial-failure behavior, not just allow/deny?
7. **Non-functional behavior.** Timeouts, ordering of side effects, logging or audit emission, and latency-dependent fallbacks. These matter if anyone relies on them.
8. **Environment drift.** Goldens were recorded against one legacy version, config and dataset at one point in time. Does the stand still behave the same?

## What I would add (most valuable first)

1. **A fresh holdout.** Record new goldens after freezing the spec, with sampling fixed in advance. Keep them untouched until the final check. Report the mismatch count and the upper bound.
2. **Mutant-driven stand questions.** For each surviving mutant, generate an input that distinguishes the mutant from the spec, then ask the stand. This turns the 2% into the most informative questions you can ask. It also gives you a concrete reason to keep the stand, not a vague one.
3. **Mutate more than knobs.** Add structural mutants: swap rule order, flip precedence, remove a rule, change defaults, and drop null handling. Re-run and triage the survivors the same way.
4. **Differential fuzzing against the stand.**
   - Use grammar or constraint-based input generation, with the spec as the oracle and the stand as ground truth.
   - Weight toward boundaries and rare combinations. Go 3-way or higher on dimensions that interact in precedence logic.
   - Add metamorphic checks where they apply, such as permuting an equivalent rule set, adding an irrelevant field, or normalizing case.
5. **Legacy-side coverage.** If the legacy is instrumentable, measure branch or rule coverage of the legacy under the goldens. Unexecuted legacy branches are unverified spec behavior. This is the one coverage number that isn't relative to the spec's own model.
6. **Reconcile the dimension list against the legacy.** Inventory every field, config key, environment read and data lookup the legacy consults, from code, schema and config. Diff it against the spec's 14 dimensions. Every unmapped input is either proven irrelevant by a stand query or becomes a new dimension.
7. **Sequence and state tests**, if the legacy has any state. Include error and malformed-input cases explicitly.
8. **Shadow or replay on live traffic**, if it's allowed. Run the spec beside production, log divergences only, and let it soak across a real traffic cycle. This is the closest thing to confidence about the real input distribution.

## A defensible stopping rule

Instead of "proven," agree on criteria such as:
- a holdout run with zero mismatches, with the stated bound;
- every surviving mutant, knob or structural, either killed or shown equivalent by a stand query;
- no unmapped legacy inputs left;
- a fixed budget of targeted differential queries, say N thousand, with zero unexplained divergences, and a shadow period if available.

Once those hold, reduce stand questions to a trickle and keep the stand for any change in legacy version or config. Don't retire it. Until then the honest status is "strongly consistent with the legacy on everything tested so far."
