# Is the spec "proven"? No. Keep the legacy stand, but change how you use it.

The three results are good evidence. None of them shows equivalence with the legacy service, and "proven" is the wrong word for any of them.

## What each result tells you, and what it doesn't

| Evidence | What it shows | What it does not show |
|---|---|---|
| 5,000 goldens match | The spec agrees with legacy on those 5,000 inputs. | Anything about inputs outside the set. Recorded traffic is clustered around common cases. Rare paths, such as deny-overrides corners, malformed input, limits and unusual combinations, may be absent. |
| 98% mutation score over configuration knobs | The goldens are sensitive to the spec's knobs, so the suite would notice if those knobs changed. | Whether the spec is correct. The mutants are changes to the spec, not to legacy. The score says nothing about logic that has no knob: rule precedence, evaluation order, defaults, normalization, error handling. The 2% survivors are unexamined. They are either equivalent mutants or places where the goldens are blind. |
| Pairwise coverage over 14 dimensions | Every pair of values of those 14 dimensions occurs in the test set. | That the 14 dimensions are the right and complete list. It also leaves out 3-way and higher interactions, which are common in authorization rules (subject × resource × action × condition, with overrides). It also depends on how each dimension was discretized into values. |

## The main gaps

1. **Possible overfitting to the goldens.** If the spec was developed against these 5,000 cases, a 100% match is a training score. It is not a held-out score. Unless you kept a holdout, nothing here is an unbiased estimate.
2. **The input model is unvalidated.** Pairwise "complete" is relative to your own list of dimensions. A dimension nobody modeled has zero coverage. Examples are case and Unicode normalization, null versus missing fields, list size and ordering, wildcard syntax, and time or clock behaviour.
3. **Only single-request, happy-path behaviour is covered.** I can't tell from here which of these the goldens contain, so check each one:
   - state or history dependence, such as caches, rate limits or revocation
   - ordering and concurrency
   - error and exception behaviour: error codes, messages, and what happens on malformed or oversized input
   - side effects such as audit logs and metrics
   - timeouts and performance limits
   - environment and data the stand depends on, such as policy data, config and feature flags
4. **Mutation analysis is too narrow.** It only perturbs the knobs. Mutating the spec's code (operators, branch order, defaults, boundary constants) would test whether the suite can detect wrong logic.
5. **Statistics.** If the goldens were an i.i.d. sample of production traffic and the spec was not tuned on them, zero mismatches in 5,000 gives a 95% upper bound of about 3/5000 = 0.06% mismatch rate. That bound holds for that traffic distribution only. It says nothing about rare or adversarial inputs, which matter most for authorization.

## What I would add

1. **Differential testing against the stand, automated.** Generate inputs with a property-based tool such as Hypothesis. Run each input through the spec and the legacy stand, and compare the full outputs. Use these generators:
   - boundary-value generators for each dimension
   - random 3-way and higher combinations for the riskiest dimensions
   - grammar-based malformed input
   - sequences of requests, if there is any state
   
   Keep every disagreement as a new golden. This replaces ad-hoc questions to the stand with a cheap, repeatable harness.
2. **A fresh holdout.** Record new traffic or take a time-split slice that was never used while building the spec. Report its match rate separately. Also check how many of the 5,000 goldens are distinct equivalence classes, and the allow/deny and error ratios.
3. **Triage the surviving mutants.** For each of the 2%, either prove it is equivalent or build the distinguishing input and run it on the stand. Then extend mutation to the spec's logic, not only its knobs.
4. **An audit of the dimension list.** Derive the dimensions from legacy code, schema and config. Then check what every input field and config key maps to. Add any missing dimension and raise the coverage strength to 3-way where interactions are plausible.
5. **Metamorphic and invariant checks.** These need no oracle. Examples are order-independence of rules that should commute, monotonicity (adding a deny never turns a deny into an allow), idempotence, and consistency of the explicit-deny path.
6. **Shadow or canary comparison on live traffic** before cutover. This is the closest thing to a real equivalence check.
7. **A written scope of what the spec covers.** List what is explicitly out of scope (state, timing, side effects, error text). Anything out of scope still needs the stand or a decision to drop it.

## Recommendation for your lead

Say "high confidence on the sampled traffic distribution" and stop saying "proven". Don't stop asking the stand. Ask it in bulk through the differential harness instead of by hand, and treat each disagreement as a bug in the spec until shown otherwise. A reasonable exit criterion is:

- a fixed budget of differential runs, including stateful and error-path generators, with zero unexplained mismatches
- a clean holdout
- all surviving mutants resolved

After that, ask the stand only when a new dimension or legacy change appears.
