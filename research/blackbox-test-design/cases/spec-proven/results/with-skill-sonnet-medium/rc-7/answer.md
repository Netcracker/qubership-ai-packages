# Is the spec "proven"? No. Keep asking the legacy stand, with a narrower and smarter question list.

## Short answer

All three numbers are real evidence. None of them is evidence that the spec's structure matches the legacy service. They show the spec is consistent with 5,000 recorded answers and internally well-tested. The lead is reading them as "no unknown behavior is left", and they can't show that.

I haven't seen the spec's code or the goldens. What follows comes from how these three measures work, plus the facts you gave me. Where I say "check", I mean something I haven't verified.

## Why each number falls short

| Evidence | What it shows | What it can't show |
| --- | --- | --- |
| 5,000/5,000 goldens match | The spec agrees with the answers already recorded. Those questions were chosen without knowing which decisions are wrong. | Anything the goldens never asked. It also says nothing about decisions a golden pins only weakly (see "Oracle strength" below). |
| 98% mutation score over the configuration knobs | The goldens detect the alternatives someone listed as mutants. | Missing rules. The legacy service's real rule is often not among the mutants. The 2% survivors are alternatives no answer has ruled out. |
| Complete pairwise coverage over 14 dimensions | Every pair of the spec's own concepts is exercised. | Features the spec doesn't compute. A pair counts as covered when the spec says a case reaches it. Rule position, order, a sibling's outcome and spelling of values are not among the 14 dimensions. |

The mutation score and pairwise coverage take their dimensions from the spec itself. They can only find errors the spec can already express. A spec that is missing a whole rule gets a high score on both.

## What we are probably missing

These are the classes of decision a spec like this typically gets wrong without any measure noticing. Each is a hypothesis to test, not a known defect.

1. **Evaluation order and laziness.** Does the legacy service evaluate every rule or stop at the first decision? If two rules both fail, which failure decides the answer? Is a value computed and then discarded? Authorization-like services often hold decisions here, such as deny-overrides versus first-match and short-circuiting on errors. Goldens that only record the final verdict rarely separate these.
2. **Permutation and structure.** Does reordering rules, policies, or list items change the verdict? Does adding a rule that never applies change it? Does splitting a rule with an OR into two rules, wrapping a rule in a container of one, or duplicating a rule change it? The spec probably assumes these are all neutral. Check whether any golden pins that.
3. **Identity collisions.** Two rules or entries with the same name or id, in one input or across scopes, and two spellings of one identity (case, whitespace, leading zeros). A map-based implementation keeps the first or the last. A list-based one keeps both. Nobody probably sent a collision, so the spec never had to decide.
4. **Oracle strength.** These are the cases where two different internal outcomes give the same visible verdict.
   - "Rule didn't apply" vs "rule errored" vs "rule returned false" may all give the same deny or default. If so, no golden pins which one happened.
   - Check what the parity comparator normalizes: sorted lists, dropped nulls, number canonicalization, ignored key order. Whatever it erases, no answer can pin.
   - Check how many goldens pin each spec decision. A decision pinned by one weak answer is half a guess.
5. **Representation and spelling.** Absent vs `null` vs `""` vs blank vs whitespace-padded values, with each whitespace class (tab, NBSP, line separators). Case and Unicode case mappings. A number as a JSON number, a string, or a one-element list. Leading zeros, signs, exponents, huge values. Wildcard and pattern edge cases. The 14 dimensions classify inputs by meaning to the spec, so two spellings of one value land in one class and are covered once.
6. **Platform idioms.** If you know what the legacy service is built on, each boundary has a short list of common behaviors: trimming, splitting, emptiness, case comparison, number parsing, collection ordering, regex or glob matching, and error-to-status mapping. Each non-chosen alternative should be a standing hypothesis checked against the goldens. This can start with no stand access at all.
7. **Hand-written exception lists in the spec.** Every special-case tuple or set added to make a golden pass is a symptom. A narrow patch fits its goldens, and nothing in the loop pushes toward the general rule. Mutants only try one more or one fewer list element. Cluster them and propose a general mechanism (order, phase, form of a value, which outcome wins). Score each candidate against the goldens and ask a question where it differs from the list.
8. **State.** If the service has caches, revocations, sessions, counters or "first call vs repeat" behavior, single-request goldens can't see it. These need short sequences, not single requests.
9. **Distribution of the goldens.** Check how the 5,000 were sampled. If they came from production-like or generator-driven traffic, the rare and malformed inputs where legacy quirks live are underrepresented.

## What I would add, in order

**Free and cheap, no stand needed**
1. **Write the decision list.** Each place legacy could behave more than one way, the spec's choice, and the goldens that force it (or "inferred"). Count how many goldens pin each decision. Weakly pinned and inferred decisions are the question backlog.
2. **Survivors as questions.** Each of the 2% surviving mutants is a ready-made question. Write the minimal input that tells it apart from the spec.
3. **Comparator audit.** Feed it answer pairs that differ in exactly one aspect and record which it merges. List the spec decisions whose alternatives differ only inside a merged class.
4. **Idiom catalogue.** Tag each place where the spec handles trimming, case, numbers, pattern matching and so on with the platform's common alternatives. Run each alternative against the 5,000 goldens, and keep the survivors. Add a check that fails when a new handling point has no tag.
5. **Exception-list inventory and general-rule candidates**, as in item 7 above.
6. **Raw-feature coverage.** Define factors computable from the input alone, without calling the spec: shape and depth, rule index among siblings, kinds of neighbors, modes, external references, caller kind, an order index. Cover pairs, and triples that include order or sibling kind. Compare with the spec-derived pairwise coverage. The gaps are where the spec's classification merges inputs that differ in raw features.
7. **Independent second spec.** Write it from the goldens, the input format and the docs only, not from the first spec. Use a different architecture (for example, an imperative interpreter if the first is a declarative table). Run both under a differential harness over the generators below, shrink disagreements, and cluster them. A cluster a golden pins means one spec is wrong. An open cluster is a question for the stand. Start it early since it needs nothing else.

**Then spend stand questions on these**
8. **Sentinel and poison probes** at every position of the input format (operands, list items, rules, pipeline stages, referenced objects). Write the spec's prediction before sending, including "no opinion". Read side channels: error messages that name the rule, mock call logs, debug logs, headers.
9. **Metamorphic pairs over structure**: permutation, irrelevant addition, wrapping and flattening, duplication, split and merge, placement, round trip, and batch vs single or preview vs real. Label each pair as assumed, predicted or pinned, and ask the assumed ones first. Plant a defect in the spec on purpose and check the generator reports it, so you know it can see one.
10. **Identity collisions and the field state matrix**, asked in opposite pairs, with spellings taken from the input grammar, not from the spec's value rules.
11. **Stateful sequences**, where the service keeps state.

## How to run the round

- **Weight by cost of being wrong.** A wrong allow in an authorization-like check is worse than a wrong message, so questions near allow/deny outcomes go first.
- **Fix a budget and tier the questions** into must, should and may, so a cut removes the least separating ones.
- **Make questions valid and independent.** A rejected input answers nothing about evaluation. Probes that share one input must be acceptable to every candidate rule. A fresh environment must be able to run them in any order.
- **Bracket the round with control replays** of a few already-answered goldens at the start and end. Record the legacy version or build with every batch, so a later contradiction can be told apart from a spec error.
- **Keep the shared stand safe.** Use an isolated tenant or namespace for anything that changes configuration, and export and restore if you can't.
- **Change the spec only when an answer forces it.** Turn hunches into questions. When an answer contradicts the spec, classify the fix as a flipped decision (a new value of an existing choice) or a new decision (a rule nobody wrote down). Many new decisions mean the old measures were measuring the spec against itself.
- **Cheap sources of answers:** shadow traffic compared raw, not through the normalizer (only with writes isolated from shared state and downstream systems), and people who own or run the legacy service. Treat what they say as hypotheses until an answer confirms it.

## A stopping rule the team can defend

"Proven" is the wrong claim. A defensible one is stated about questions and answers, not about the spec's scores:

- The last round produced no *new* decisions, only flipped ones or none.
- Every open hypothesis (surviving mutants, idiom alternatives, general-rule candidates, second-spec disagreements) has been asked.
- n independent random questions drawn from a stated input distribution, such as production traffic, all agreed. This bounds the disagreement rate on that distribution at about 3/n with 95% confidence. For example, 300 clean questions bound it near 1%. It says nothing about inputs outside that distribution.

Until then, write the claim as: "The spec matches 5,000 recorded answers and is internally well-tested. Decisions X, Y and Z are unconfirmed." Stopping the stand questions now would leave the unconfirmed decisions as guesses.

## Reporting status

When reporting findings, mark each as **observed** (a recorded answer shows it), **inferred** (it follows from answers under a stated assumption) or **hypothesis** (a live alternative with no separating answer yet). Keep observations apart from mechanisms. "Input X is rejected" is observed. "It parses leading-zero numbers as octal" is a mechanism, so ask the question that tells it from its nearest alternative before writing it down.
