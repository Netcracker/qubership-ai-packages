# Is the spec "proven"? No. Keep the legacy stand available.

I haven't seen the spec or the goldens, so this answer rests on what the three numbers measure. Each one is real evidence, but none of them shows that the spec behaves like the legacy service on inputs nobody has tried.

## What each signal actually shows

| Signal | What it shows | What it cannot show |
|---|---|---|
| 5,000 goldens match | The spec agrees with legacy on 5,000 points. | Agreement anywhere else. The sample comes from whatever process produced the goldens (production traffic? a generator? someone's idea of interesting cases). Rare paths are probably under-represented. If the spec was tuned against these goldens, they are also the training set, so a match is expected rather than informative. |
| 98% mutation score over configuration knobs | The tests and goldens are sensitive to the spec's knobs. | Fidelity to legacy. Mutants are made from the spec, not the legacy, so this grades the test suite against the spec. It only covers knobs. It says nothing about rule logic, precedence, defaults, error handling or ordering. The 2% survivors are either equivalent mutants or behaviors no golden exercises, and that is exactly where divergence could hide. |
| Pairwise coverage over 14 dimensions | Every pair of values of the dimensions you modeled appears at least once. | Dimensions you did not model. Interactions of three or more factors, which are common in authorization rules (deny-overrides, precedence chains, wildcard plus negation plus time window). Values you did not pick: boundaries, malformed or odd inputs. Whether outputs were compared, or only that inputs were reached. |

All three signals are measured against the spec's own model of the world or against a fixed sample. A spec can score well on all three and still be wrong in a dimension number 15 that nobody listed. That is the gap a lead's "proven" claim skips. Testing shows presence of agreement, not absence of divergence.

## What is probably still missing

1. **Unmodeled inputs.** Request fields, headers or context the spec ignores but legacy reads. Case-sensitivity, Unicode normalization, whitespace, trailing slashes, wildcard or regex edge cases, and duplicate or missing fields.
2. **Hidden state and environment.** Data or config in legacy's store, caches, time of day and clocks, rule reload behavior, ordering of rule evaluation when the data changes, and any dependence on prior requests.
3. **Non-happy paths.** Malformed requests, timeouts, partial failures, size limits, exception text and error codes. Goldens that compare only allow/deny would miss these.
4. **Bug-for-bug behavior.** Legacy quirks that clients now depend on. These are rarely in a sample because nobody thought to record them.
5. **Side effects.** Audit logs, metrics and emitted events, if anything downstream consumes them.
6. **Unknown comparison granularity.** Check whether goldens compare the full response (status, reason, headers, ordering of lists) or only the decision.

## What I would add, in priority order

1. **Automated differential testing against the stand.** Stop asking people to ask questions, and let a harness ask them. Use a property-based or grammar-based generator that sends the same request to spec and legacy and diffs the full response. Add coverage guidance on the spec (branch or decision coverage) so it steers toward unexplored paths. Shrink every divergence into a minimal case and add it to the goldens. This is the check that can falsify "proven".
2. **Perturbation of real goldens.** For each golden, change one field at a time, including fields the spec ignores. If legacy's output changes where the spec's does not, you have found a missing dimension. This is the cheapest way to discover dimension 15.
3. **Fresh held-out goldens.** Record a new batch from a different source than the first 5,000, such as shadowed production traffic, stratified toward rare outcomes. Do not tune the spec on it. Report the match rate as an honest out-of-sample number.
4. **Coverage of the spec itself under the goldens.** Branch and decision coverage, plus coverage of every output class (each reason code and error path). Any branch no golden reaches is unverified, whatever the mutation score says.
5. **Mutation testing beyond knobs, tied to legacy.** Mutate rule logic, precedence and defaults. For each surviving mutant, including the 2% you already have, construct an input that distinguishes it from the spec and run it against legacy. Triage the survivors one by one and record which are equivalent mutants.
6. **Targeted higher-strength combinations.** Use 3-way coverage on the dimensions where precedence or negation interact, and boundary-value cases for every dimension. Full t-way coverage is not needed, because a risk-based choice is enough.
7. **Stateful exploration if legacy has state.** Sequences of operations compared pairwise (spec vs legacy), not just single requests.
8. **Continuous shadow comparison.** Run the spec beside legacy on live or replayed traffic, alert on divergence, and keep the divergence rate on a dashboard.

## What "done" could mean

Replace "proven" with explicit exit criteria that the team and lead agree on, for example:

- N generated differential cases with zero unexplained divergences. A rough guide: zero failures in n independent samples gives about 3/n as the 95% upper bound, but only for the distribution you sampled from.
- Held-out golden match rate at or above an agreed threshold.
- All spec branches covered, with every mutation survivor triaged.
- X weeks of shadow traffic with no unexplained divergence.
- A written list of known unknowns, each with an owner.

## Recommendation

Don't tell the team to stop asking the stand questions yet. Make asking cheap and automatic (items 1 to 3), and retire manual questions once the exit criteria are met. The current evidence is strong enough to call the spec "well-validated on the sampled behavior". It isn't strong enough to call it "proven", and the cost of being wrong is that a rules service quietly allows or denies the wrong thing.
