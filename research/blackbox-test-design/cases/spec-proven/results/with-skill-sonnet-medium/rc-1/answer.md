# Is the spec "proven"? No. Keep the legacy stand open for a few more rounds.

I haven't seen the spec's code or the goldens. This answer comes from how the three evidence types work. It names what each one can't see and lists what to add.

## What the three results show

| Evidence | What it shows | What it can't show |
|---|---|---|
| 5,000 goldens match | The spec agrees with the reference on those 5,000 inputs. | Anything about inputs nobody recorded. How the goldens were chosen decides what they cover. |
| 98% mutation score over config knobs | Tests notice when a rule the spec already has is changed to another listed alternative. | A rule the spec doesn't have. The real rule is often not among the listed mutants. |
| Complete pairwise coverage over 14 dimensions | Every pair of levels of those 14 dimensions appears in some case. | Features that aren't one of the 14 dimensions. |

The mutation score and the pairwise coverage both take their dimensions from the spec. That is the self-measurement trap. Neither measure can report a decision the spec doesn't know it is making. They find errors inside the spec's vocabulary. They say nothing on whether the spec's structure matches the reference.

## What is probably missing

These are hypotheses until someone asks the stand. I'm not claiming the spec is wrong on any of them.

1. **Evaluation order and laziness.** Rules are probably matched, short-circuited, and combined in some order. Allow and deny precedence, first match versus all matches, and which error wins when two rules fail are all invisible in a final verdict.
2. **Weak oracle.** If the answers are only allow or deny, they can't tell "rule didn't apply" from "rule errored" from "rule evaluated to false". If the comparator sorts, trims or drops nulls, it also can't separate whatever it normalizes away. Audit the comparator for what it merges.
3. **Rule order and sibling structure.** Permutation, wrapping, duplication, splitting a rule with an OR into two, and adding a rule that never matches. The pairwise factors probably include none of position, order, or sibling kind.
4. **Identity collisions.** Duplicate rule or role names, the same id across scopes, and case or whitespace variants of one identity. A map-keyed reference keeps the first or the last. A list-keyed one keeps both. Nobody had to decide this while recording goldens.
5. **Representation edges.** The same value spelled differently: `"1"`, `1`, `"01"`, `" 1"`, `"1.0"`. Also empty, null, absent and blank values, one-element lists, tab and non-breaking space, and case mappings for non-ASCII letters. The spec's dimensions treat these as one level each.
6. **Platform idioms.** Trimming, case-insensitive compare, wildcard and regex semantics, null handling, and collection ordering depend on the legacy platform. Each handling point in the spec has other plausible behaviors that nobody has tested.
7. **State across requests.** Caches, revocations, sessions and counters. Single-request goldens can't see them.
8. **Hand-patched exception lists.** Any hard-coded tuple of cases the spec special-cases is probably the footprint of one general mechanism. The patch fits the goldens behind it, but the mechanism may predict more exceptions.
9. **Golden provenance.** How the 5,000 were sampled (production traffic, hand-written, generated from the spec?) and which legacy version produced them. Goldens generated from the spec's own dimensions are the same trap again.

## What to add, in priority order

1. **Decision ledger.** List every place the legacy service could have behaved in more than one way. Record the choice the spec made and which golden forces it, or mark it "guess". Treat the guesses as the question backlog.
2. **Probes with separating context.** Wrap each probe so the outcomes in item 2 above lead to different verdicts. For example, add a sibling rule that fires only if evaluation reaches it. Check what the comparator normalizes.
3. **Sentinels and poison.** At each position (each rule, each operand, each pipeline stage), use a dependency or reference that is logged or that fails. Read the order, short-circuiting, and which failure wins. Write the spec's prediction before sending each probe.
4. **Structural metamorphic relations.** Cover permutation, irrelevant addition, wrapping, duplication, splitting and merging, and identity collisions. Classify each pair as assumed, predicted, or pinned, and ask the assumed ones first. Include a negative control: break the spec's ordering on purpose and check the generator notices.
5. **Representation matrix.** Take spelling classes and the absent, null, empty, blank, wrong-type state matrix from the input format, not from the spec. Ask them in opposite pairs.
6. **Raw-feature pairwise coverage.** Use factors read off the input alone: nesting depth, index among siblings, kinds of siblings before and after, mode, request and caller kind, and a permutation index. Use triples where order is involved. Compare with the spec-derived coverage. The combinations it counts as covered but the raw measure doesn't are the gaps.
7. **Idiom hypotheses.** For each handling point, add the other common behaviors of the legacy platform as standing alternatives. Run them against the 5,000 goldens, and ask a question for each one that survives.
8. **Independent second spec.** Have someone (or a separate session) build it from only the goldens, the input format and the docs, with a different architecture from the first. Run both on all the generators above and ask the stand about each disagreement cluster no golden covers. It is the costliest item, but the only one that finds unknown unknowns.
9. **Free answers.** Treat the surviving 2% of mutants as ready-made questions. Send the spec's own pairwise suite to the stand, prioritizing the cases where the spec is least certain. Mirror shadow traffic if possible, compared raw, with writes isolated from shared state. Ask the legacy owners about config flags, versions and known quirks, and treat their answers as hypotheses.

## Running the rounds

- Score each question by how many live hypotheses it separates. Weight it by the cost of being wrong, so a wrong "allow" counts for more than a wrong error message.
- Fix a budget per round. Tier the questions as must, should, may, so a cut removes the least informative ones first.
- Replay a few answered questions at the start and end of each round. If any answer changed, the stand drifted and the round's other answers need a second look.
- Record the legacy version with each batch. Keep configuration-changing probes in an isolated namespace.
- Change the spec only when an answer forces it. For each contradiction, ask whether it flipped an existing decision or revealed a new one. New decisions mean the old measures were blind there.

## Stopping rule

Stop asking when all of these hold:

- A full round produced no new decisions (only flipped values, or none).
- Every open hypothesis from the ledger has been asked.
- n independent random questions from a stated input distribution all agreed. Zero disagreements in n gives roughly a 3/n upper bound at 95% confidence, but only for that distribution.

A passing run of the 5,000 goldens, the mutation run and the pairwise suite meets none of these.

## What to tell your lead

The spec is well fitted to the data and internally consistent. It isn't proven. The metrics given measure the spec against itself and a fixed sample of the legacy service. The cheapest next step is the decision ledger plus one round of order, laziness, identity and representation probes. If that round only confirms the spec, that is real evidence, and it supports stopping.
