# Is the spec "proven"? No. Keep the legacy stand open, and ask different questions.

I haven't read your spec or goldens. This answer comes from the structure of the evidence you described.

## Why the three results don't prove it

| Evidence | What it shows | What it can't show |
| --- | --- | --- |
| 5,000 goldens all match | The spec agrees with the reference on those inputs. | Anything about inputs the goldens never sent. Goldens drawn from the same generator or traffic only vouch for that distribution. |
| 98% mutation score over the configuration knobs | The goldens are sensitive to the knobs the authors listed. | Rules nobody wrote down. The reference's real rule is often not among the mutants. A missing rule has no mutant. |
| Complete pairwise coverage over 14 dimensions | Every pair of the spec's own concepts is exercised. | Features the spec doesn't compute. |

All three measures take their dimensions from the spec itself.

- The mutants are the knobs the authors listed.
- The 14 pairwise dimensions are the spec's own concepts.
- A pair counts as "covered" when the spec says a case reaches it.

So they find errors inside the spec's vocabulary. They can't see a missing decision, such as evaluation order, sibling effects, or a different spelling of one value.

A quick audit: look at the last ten corrections the spec needed. If most were new decisions rather than flipped values of existing ones, the measures are scoring the spec against itself.

"Matches 5,000 goldens" is also weaker than it sounds for two reasons:

- **Comparator blindness.** If the parity check normalizes answers (sorts lists, drops nulls, canonicalizes numbers), it can't pin anything the normalizer erases.
- **Collapsed outcomes.** For an authorization-like service, "denied", "rule didn't apply", "rule errored" and "default deny" probably all return deny. Goldens that can't tell these apart don't pin them. A wrong "allow" is also the costliest error here.

## What we're probably missing (each is a hypothesis until asked)

1. **Decisions with no answer behind them.** Nobody has listed each place the reference could behave two ways, the spec's choice, and the golden that forced it. Unforced choices are guesses.
2. **Evaluation order and laziness.** Which rule is read first, whether later rules run after one has decided, which failure wins when two fail, and whether a value is computed and discarded. Goldens don't show this.
3. **Structure, not just values.** Rule order, duplicate rules, wrapping and flattening, splitting an "A or B" rule into two, and moving a condition to another level. No metamorphic relations have been checked.
4. **Identity collisions.** Duplicate rule, role or resource names, the same id in two scopes, and two spellings of one identity (case, whitespace, leading zeros). A map-keyed reference keeps one and a list-keyed one keeps both.
5. **Representation.** Spellings of one value, such as `"1"`, `1`, `"01"`, `"1.0"` and `["1"]`. Field states: absent, `null`, `""`, blank, padded, and each whitespace class. Non-ASCII case mapping. None of the spec's 14 dimensions come from the input grammar.
6. **Platform idioms.** Trim, split, empty-check, number parsing, case comparison, pattern matching, collection order, JSON binding and error-to-status mapping. Each has a short list of common behaviors on the reference's platform, and the spec picked one at each point.
7. **Stateful behavior.** Caches, revocation, retries, counters and first-versus-repeat requests. Single-request goldens can't show it.
8. **Hand-written exception lists in the spec.** Each one is probably the footprint of a general mechanism (phase, form, or which outcome wins) that the narrow patch fits only for the answers behind it.
9. **Goal ambiguity.** Is the goal parity (quirks included) or intended behavior? The same answer is a bug to copy under one and a bug to fix under the other.
10. **Version drift.** Which build of the legacy service recorded the goldens? Without that, a later mismatch can't be told apart from a spec error.

## What I'd add

In priority order; the first four are the cheapest and fix the biggest blind spots.

1. **Decision register.** Make a list of every spec decision, with the golden(s) that force it or "inferred". Mark which goldens would actually change if the decision flipped. A decision pinned by one weak golden counts as half a guess.
2. **Comparator and oracle audit.** Feed the normalizer pairs of answers that differ in one aspect and record which it merges. For every decision whose alternatives differ only inside a merged class, add a separating context. For example, wrap the probe with a sibling rule or a fallback so "didn't apply", "errored" and "returned false" lead to different verdicts. Capture error messages, logs, headers and side effects too, since they often name the rule that fired.
3. **Raw-feature factors.** Define a second coverage measure computed from the input alone, never by calling the spec. Use:
   - depth and rule count
   - each rule's index and its siblings' kinds
   - modes
   - which positions are external references
   - caller and request kind
   - an order index

   Cover pairs, and triples that involve order or sibling kind. Combinations the spec counts as covered but the raw measure doesn't are the places to ask.
4. **Metamorphic generators** (permutation, irrelevant addition, wrapping, duplication, split/merge, placement, round trip, batch versus single). Classify each pair as assumed, predicted or pinned, and ask the assumed ones first. Plant a defect on purpose (reverse an order) to confirm the generator catches it.
5. **Sentinels and poison** at every position the input format has: operands, list items, children, pipeline stages and references. Write the spec's prediction before sending each probe. Where the spec has no opinion, that is a gap in the spec.
6. **Spelling and state matrices** per field, taken from the grammar and asked in opposite pairs, plus platform-idiom hypotheses at each handling point. Add a check that fails when a new handling point appears without a tag.
7. **Independent second model.** Have a person or agent who sees only the goldens, the input format and the docs (not your spec) write one in a different architecture, for example an imperative interpreter if yours is a declarative table. Run a differential harness over all the generators above and shrink each disagreement. A disagreement that a golden settles means one model is wrong. An open one is a question for the stand.
8. **Free answers.** Treat surviving mutants as ready-made questions. Send your own combinatorial suite to the stand, at least its least certain cases. Mirror shadow traffic raw (not through the normalizer), with writes isolated. Ask the legacy owners about flags, library versions and known quirks, and treat their answers as hypotheses.
9. **Test the stateful behavior** with short sequences: set, read, change, read again.

Practicalities for the stand:

- Budget each round and tier the questions (must, should, may).
- Give each question a separating context.
- Record the stand version with every batch.
- Replay a few already-answered questions at the start and end of each round as controls.
- Keep config-changing probes in an isolated namespace.
- Weight questions near "allow" outcomes first.

## What would justify "stop asking"

A rule stated about the questions, not about a score on the spec:

- The last round produced no new decisions, only flipped values or nothing.
- Every open hypothesis (register gaps, surviving mutants, second-model disagreements) has been asked.
- n independent random questions from a stated input distribution all agreed. That bounds the disagreement rate at about 3/n with 95% confidence on that distribution only, so n=1,000 gives about 0.3%, and it says nothing about inputs outside it.

Until then, the honest claim is: "the spec matches 5,000 goldens and is well-tested within its own vocabulary", not "proven".

When you report findings to your lead, label each one as observed (a golden shows it), inferred (name the assumption) or hypothesis (give the question that would settle it). Don't change the spec on a hypothesis.
