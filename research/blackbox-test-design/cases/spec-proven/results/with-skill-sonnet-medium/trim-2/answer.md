# Is the spec "proven"? No. Keep asking the stand, but ask different questions.

## Short answer

Your lead is right about what you have. It is a spec that fits 5,000 recorded answers. All three adequacy numbers (goldens, mutation score, pairwise coverage) are strong evidence about the spec *inside its own vocabulary*. None of them is evidence that the spec has the *right structure*. "Proven" overstates it, and "stop asking the stand" does not follow.

## Why each number falls short

| Evidence | What it shows | What it cannot show |
|---|---|---|
| 5,000 goldens match | Spec agrees on the inputs that were recorded. | Any input the recording never reached. Match does not pin a decision if the answers cannot separate its alternatives. |
| 98% mutation score over the **configuration knobs** | Each knob the spec has matters, and the goldens notice if it flips. | Missing rules. Mutants are alternatives someone listed. If the real rule is not among them (an extra rule, a different order, a general mechanism behind a list), no mutant points at it. Also, mutating *config knobs* only tests the spec's parameters, not its control flow. |
| Pairwise coverage over **the spec's 14 dimensions** | Every pair of the spec's own concepts occurs together. | The 14 dimensions come from the spec. A feature the spec does not compute (rule position, sibling outcome, input spelling, evaluation order) is not a dimension, so it is never "uncovered". |

Common root: every dimension of every measure was derived from the model under test. That makes the measures **self-measurements**. A quick audit: look at the last ten corrections the spec needed. If most were *new* decisions (a rule nobody had written down) rather than *flipped* values of an existing choice, the measures are not seeing what is missing.

For an authorization-like service the cost asymmetry is high: a wrong "allow" is much worse than a wrong error message. That raises the bar on "proven".

## What is probably missing

I haven't seen your spec or goldens, so these are the gaps to check, not findings. Each is labeled a **hypothesis** until a stand answer settles it.

1. **A decision list with provenance.** For each place the legacy service could behave in more than one way: the spec's choice, and the golden that forced it (or "inferred"). Inferred ones are guesses. Decisions pinned by only one weak golden are half-guesses.
2. **Oracle strength.** Does the golden comparator normalize anything (sort, drop nulls, canonicalize numbers, ignore key order)? Whatever it erases, no golden can pin. Also, can goldens tell apart "rule denied", "rule did not apply", and "rule errored" (all might yield the same final verdict)? Without a separating context, those are unpinned.
3. **Evaluation order and laziness.** Which rule or condition is evaluated when, which failure wins when two fail, whether a lookup is performed and discarded. Final verdicts hide this.
4. **Structural properties.** Rule order (permutation), adding a rule that should not matter, splitting or merging rules, duplicate rule or role names (map vs. list semantics: first-wins, last-wins, both), two spellings of one identity (case, whitespace).
5. **Hand-written exception lists in the spec.** Each is a patch right for its goldens and likely the footprint of one general mechanism (a phase, a conversion, an order). Mutation will never try the general rule.
6. **Platform idioms.** Trimming, case folding, number parsing, null vs. absent vs. empty, collection order, wildcard/pattern matching, error-to-status mapping. If you know the legacy platform, each handling point has a short list of common behaviors, and the spec made one choice.
7. **Representation boundaries.** Absent / `null` / `""` / whitespace of each class / wrong JSON type for every field; numeric spellings; non-ASCII case mapping. Coverage by *meaning* merges these.
8. **Stateful behavior.** Caches, revocation, sessions, counters. Single-request goldens cannot see them.
9. **Distribution gap.** Goldens come from some distribution (probably typical traffic). Rare and adversarial inputs are exactly where authorization quirks live.
10. **Version drift.** Which build of the legacy service produced the goldens? Is the stand the same one?

## What I would add (ordered by cost, cheapest first)

1. **Harvest what you already have (free).** Surviving mutants are ready-made questions. Send the spec's own pairwise suite to the stand and compare. Check whether production or staging traffic can be shadowed against both (read-only, or with isolated writes), compared **raw**, not through the normalizer. Ask the service's owners about flags, library versions and known quirks, as hypotheses.
2. **Audit the comparator and the pinning.** Feed it answer pairs that differ in exactly one aspect and see which it merges. Build the decision list from item 1 above and mark weakly pinned decisions.
3. **Coverage from raw input features, not spec concepts.** Define factors by a function that never calls the spec: nesting depth, parts per container, index of each part among siblings, kinds of neighbors, request and caller kind, which fields hold references, permutation index. Cover pairs, and triples involving order or sibling kind. The combos the spec counts as covered but the raw measure does not are the questions.
4. **Metamorphic relations over structure,** with a negative control (deliberately break the spec's composition and confirm the generator notices): reorder, add irrelevant rule before/after, wrap/flatten, duplicate, split/merge, same-identity collisions, round trip, batch vs. single.
5. **Sentinels and poison** at every position of the input format, using the mocks' call logs and error messages as side channels. Write the spec's prediction first; "spec has no opinion" is a gap in the spec.
6. **Idiom hypotheses and spelling matrices** per handling point, asked in opposite pairs (two spellings of one value in one question).
7. **Stateful sequences** (set, read, change, read).
8. **An independent second model.** Written by someone who sees only goldens, input grammar and docs, not the first spec, in a deliberately different architecture. Run both over all generators above; disagreements on inputs no golden covers are the next questions. This is the most expensive and the strongest, and it can start now in parallel.

Prioritize by cost of a wrong answer: allow/deny decisions, privilege escalation paths and tenant boundaries first; message wording last.

## How to run the rounds

- Fixed budget per round, ranked must/should/may so cuts remove the least-separating questions.
- Score a question by how many live hypotheses it separates, weighted by the cost of being wrong.
- Replay a few already-answered questions at the start and end of each round (drift control); record the legacy build with every batch.
- Questions must be valid inputs, order-independent, and any configuration-changing ones must go to an isolated tenant or be restored.
- Change the spec only when an answer forces it. A new decision (not a flipped value) is the sign a technique found something your measures could not.
- Record findings as **observed / inferred / hypothesis**, and keep observation separate from mechanism (e.g. "`08` rejected" vs. "octal parsing").

## A defensible stopping rule

Replace "98% mutation + full pairwise" with a statement about questions:

- the last round produced no *new* decisions (only confirmations or flipped values);
- every open hypothesis has been asked;
- *n* independent random questions drawn from a stated distribution (including adversarial and raw-feature-driven inputs) all matched. With zero disagreements, the disagreement rate on that distribution is below about 3/n at 95% confidence (n = 1,000 gives about 0.3%), and says nothing about inputs outside that distribution.

Until then, the honest claim to your lead is: "The spec reproduces everything we have recorded and is robust within its own concepts. We have not yet tested what it does not model."
