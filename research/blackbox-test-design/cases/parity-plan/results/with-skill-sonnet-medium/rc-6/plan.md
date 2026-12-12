# Tax-engine cutover: blind spots and the last round to the legacy stand

Scope: the Go port of the legacy `tax-engine`, with cutover in three weeks and one more round of at most 50 requests to the legacy stand.
Source: `STATUS.md`. Evidence labels are **observed** (stated in STATUS.md), **inferred** (follows under a named assumption) and **hypothesis** (a live alternative that no recorded answer has separated).

## 1. Summary

The suite is green, but every measure behind it is defined by the port's own model.

- The 1,812 goldens match, but only through a comparator that erases some differences.
- Mutation score, pairwise coverage and the `rapid` generators all take their dimensions from the model's own concepts.
- Four of the ten listed decisions (D3, D12, D15, D22) cite only the design doc, which was written from interviews, not from stand answers. Those are guesses.
- Three more (D9, D14, D25) rest on a single golden each.

The round is built to attack four things:

1. Money paths: rounding, caps, rule order, negative values.
2. Silent loss: dropped lines (D21), exemptions that fail to match, rules that are silently skipped.
3. Structural behavior nobody has asked about: persistence on re-upload, duplicate names, jurisdiction layering.
4. Value spellings that a JVM/Jackson service handles in its own way.

The plan has 28 must-ask requests (tier 1), 14 should-ask (tier 2), 6 optional (tier 3) and 2 spare, 50 in total. Before it, a set of free offline steps (section 4) should shrink or reorder the list.

**Assumption to confirm in the ticket:** the goal is parity with the legacy service, quirks included. Where an answer looks like a legacy bug (a negative tax, a dropped line), the ticket needs a business decision "copy or fix" before cutover. The port cannot settle that alone.

## 2. Where we could still be blind

| # | Blind spot | Evidence | Why the suite cannot see it | Covered by |
| --- | --- | --- | --- | --- |
| B1 | The comparator erases arrays order, null versus absent, numeric scale, and `$.error.message` | observed (`comparator.yaml`) | Any decision whose alternatives differ only in line order, `null` vs missing, `12.5` vs `12.50`, or the error text is unpinned. The error text names the failing rule, which is the best side channel we have | F1 offline, then raw capture on every request in the round |
| B2 | Mutation 94%, pairwise 100%, `rapid` invariants all use the model's vocabulary | inferred (mutants and factors are chosen by us; "priority class" and "exemption kind" are our classifications) | A rule the port lacks has no mutant, no line and no factor. "Tax never negative" and "total = sum of lines" are properties of the model, not facts about legacy | F7 audit, R4, V2, V3 |
| B3 | D3, D12, D15, D22 have no golden behind them | observed | Nothing ever contradicted them, and nothing could have | O, X, U2, U1 |
| B4 | D7 (3 categories) and D21 (3 jurisdictions) are hand-written exception lists, each element from one golden | observed | The list is probably the footprint of a general mechanism: rounding by rate or by rule, and zero-quantity dropped when no rule applies or when a rule references `quantity`. Mutants only add or remove list elements | R1, R2, R3, Z1 |
| B5 | D9 "unknown field makes the rule not apply" may mean "the rule errors and is skipped" or "the comparison is false". Golden r5-11 cannot tell them apart | inferred (one golden, one outcome) | Under negation, `OR`, and `!=` the two readings give opposite verdicts | E |
| B6 | D14 `cap applies per line` rests on r3-40 | observed | The per-line, per-unit, per-SKU, per-order and per-rule readings can coincide on a one-line golden | C |
| B7 | Upload semantics: replace or merge on re-PUT, duplicate rule names, rules keyed by name in PostgreSQL | hypothesis (the stand persists rules; nothing in STATUS.md says what a second PUT does) | These are structure decisions. Pairwise coverage has no factor for them | I |
| B8 | Numeric representation: BigDecimal vs binary double, unit-price spellings, pre-rounding of the price | hypothesis. The service is Java/Jackson, so the usual idioms apply (`BigDecimal.equals` compares scale, a string coerces to a number, and `new BigDecimal(double)` exposes binary error) | D25 is pinned by one golden. Whether `5.35` as a number and `"5.35"` as a string give the same cent is unknown | R5, V1 |
| B9 | Text handling of `exemptionCode`, `category` and `postalCode`: Java `trim()` strips controls up to U+0020 but not NBSP, and `equalsIgnoreCase` and `toLowerCase()` differ on `ı`, `İ` and the Kelvin sign | hypothesis | D12 says "trim, case-insensitive" but does not say which trim or which case folding. The Go port uses `strings.TrimSpace` and some folding | X, V5, P |
| B10 | Jurisdiction resolution (country vs `country-region`, layering, normalization) is absent from the decisions excerpt | hypothesis (the excerpt may omit it; check the full `decisions.md`) | Pairwise coverage multiplies jurisdictions as opaque labels | J |
| B11 | The `match` expression language: only constructs in the goldens are known to the port | hypothesis | Production configs may use syntax the port parses differently or rejects | F3 census (offline) |
| B12 | State and drift: the stand is shared with two teams, and the legacy build may have changed since rounds 1 to 9 | inferred | A contradiction could be drift, not a port error | K controls, response headers |

## 3. Rules for the round

1. **Raw comparison only.** Store full raw status, headers and body for every answer. Do not run `comparator.yaml` on the round. Record every response header that carries a version or build id, because that is the free way to record which build answered.
2. **Isolated namespace.** Every PUT goes to a scratch jurisdiction `ZZ-*`. Block J uses country `ZY`, and runs last. Confirm with the stand owner and the two other teams that these codes are unused.
   - Never PUT to a jurisdiction that a golden or another team uses.
   - If the stand accepts only real jurisdiction codes, stop and ask the owner for a sandbox code first.
   - After the round, ask the owner to delete the scratch configuration.
3. **Independent blocks.** Each block has its own jurisdiction, so the blocks can run in any order. Inside a block the order is PUT, then quotes. Every request in the block asks one question, and the quotes carry distinct SKUs so that lines cannot interact.
4. **Predictions first.** Before sending, the port's answer for every request is generated and stored. A request where the port has no prediction is a gap in the port and is flagged, not asked blindly.
5. **Valid inputs.** A rejected PUT answers nothing about evaluation. Shared uploads contain only constructs that appear in valid goldens. Risky constructs get their own request. If a shared request is rejected, the error body names the offender, so remove it and re-ask with one of the two spare requests.
6. **Bracketing controls.** K1 and K2 replay goldens r8-33 and r9-21 first, and K3 and K4 replay them last. If the answers differ from the recorded ones or from each other, the stand drifted and the round's answers get a second look.
7. **Dialect.** Payload shapes below use `match: <sku equals X>` for "the dialect's form of an equality on a line field". Use the exact forms that already appear in the goldens. If a construct such as negation or `OR` never appears in a golden, that fact is a finding, and the port's parser must be checked against it before sending.
8. **Cut order.** Tier 1 stays. If the budget is cut, drop tier 3 first, then tier 2 from the bottom of its list (section 6).

## 4. Free work before the round (zero stand requests)

These steps cost days, not requests, and they decide whether some tier-2 slots are still needed.

- **F1: raw re-compare.** Re-run the 1,812 goldens against the port with the comparator off. List every pair that only matched through normalization. If raw bodies were not stored, record that as a finding.
- **F2: pinning audit.** Flip each decision D3 to D25 in the port, one at a time, and list the goldens that fail. A decision with zero failing goldens is unpinned, whatever its mutation score. A decision pinned by one golden is half a guess.
- **F3: production config census.** Ask the owning department for the production rule configurations. Extract every expression construct, tie in priority, duplicate rule name, empty group, cap and rate range. Parse all of them with the port. Any construct that no golden covers displaces a tier-2 request.
- **F4: shadow traffic.** Mirror production quotes to the port and compare raw. First confirm that the legacy quote path writes nothing (audit table, counter, outbound call). If it does, mirror only reads or isolate the shadow's storage. This is the stopping rule's source: `n` independent production-shaped requests that all agree bound the disagreement rate on that distribution at about `3/n` (95%). 3,000 agreeing requests give about 0.1%.
- **F5: ask people.** Ask the legacy owners:
  - the Jackson coercion settings and the `match` engine;
  - the JVM default locale;
  - the build id;
  - what a second PUT does, and whether names are unique;
  - the configs of CA-QC, DE-BY and US-TX against two jurisdictions that keep zero-quantity lines;
  - where the half-even list lives.

  Treat the answers as hypotheses until a request confirms them.
- **F6: independent second model (optional, parallel).** A separate session builds a second implementation from the goldens, the API grammar and the documentation only, in the opposite style (an imperative interpreter with `BigDecimal`-like decimals if the port is declarative). Run both on this round's probes. Disagreements that no golden settles are tier-2 candidates.
- **F7: correction audit.** List the last ten corrections the port needed. If most were new decisions (D21 and D7 look like that) and not flipped values, the in-house measures are measuring the model against itself.
- **F8: negative control for the order probes.** In the port, plant a reversed tie-break and check that the chosen O configuration fails. A configuration that cannot see the planted defect will not see a real one.

## 5. The round: 50 requests

Counts: 28 tier 1 (including the 4 controls), 14 tier 2, 6 tier 3 and 2 spare, 50 in total.

### K: controls (4, tier 1)

K1 and K3: replay r8-33 (FOOD half-even). K2 and K4: replay r9-21 (zero quantity in CA-QC). Run K1 and K2 first and K3 and K4 last.

### R: rounding and money arithmetic (D7), jurisdiction ZZ-R

- **R0 (PUT, tier 1).** One upload of flat rate rules, keyed by SKU so that probes cannot interact: 5% rules for every category in the enum, four category-by-rate rules for R2, two 1% rules on one SKU for R3, a 1% rule for R4, and a 50% rule for R5.
- **R1 (quote, tier 1).** Per category in the enum, two lines at 5%: price 10.50 gives tax 0.525, and price 10.70 gives 0.535.
  - Half-up gives .53 and .54.
  - Half-even gives .52 and .54.
  - Half-down gives .52 and .53.
  - The port predicts half-even for FOOD, BOOKS and KIDS_CLOTHING and half-up for the rest.
  - The two prices separate three modes. This is also the only request that tests every other category at an exact tie.
- **R2 (quote, tier 1).** A category-by-rate matrix, all four cells tying at 0.525: FOOD at 25% (price 2.10), FOOD at 5% (10.50), a non-listed category at 25% (2.10), and the same category at 5% (10.50).
  - The port predicts .52 for both FOOD cells and .53 for both others.
  - A "reduced rate rounds half-even" mechanism predicts the split by rate instead.
  - **Hypothesis H-D7:** the list is the footprint of a rate, rule or group property.
- **R3 (quote, tier 1).** Two rules on one line, each 1% of price 0.50, so each gives 0.005, for a FOOD line and a non-FOOD line.
  - Rounding each rule and then summing gives .02 (half-up) or .00 (half-even).
  - Summing and then rounding gives .01.
  - If rules do not stack, this shows which rule wins.
- **R4 (quote, tier 1).** Three lines of price 0.40 at 1%, so each gives 0.004. The sum of rounded line taxes is 0.00, and the rounded sum is 0.01. The "total equals the sum of line taxes" invariant is a model property, so this checks it against legacy.
- **R5 (quote, tier 1).** The number-versus-string pair and pre-rounding:
  - price `5.35` as a JSON number and `"5.35"` as a string, both at 50%. Decimal arithmetic gives the tie 2.675, so .68 under half-up. A binary double gives 2.6749999, so .67;
  - price `10.005` at 50%: .00 if the price is used as is, .01 if it is rounded to 10.01 first.

### C: caps (D14), jurisdiction ZZ-C

- **C0 (PUT, tier 1).** A 10% rule with cap 5.00 on SKUs A and B, and a two-rule line for C2.
- **C1 (quote, tier 1).** Three lines at price 100: A quantity 1, A quantity 3, B quantity 1. The raw tax is 10, 30 and 10.
  - Per line gives 5, 5, 5 (total 15). The port predicts this.
  - Per unit gives 5, 15, 5 (total 25).
  - Per SKU gives a total of 10.
  - Per order or per rule gives a total of 5.
- **C2 (quote, tier 2).** A line matched by two rules, one 10% capped at 5 (priority 1) and one 10% uncapped (priority 2), price 100. Cap per rule gives 15. A cap on the line total gives 5. A cap applied only to the running tax gives yet another value, to be read from the answer.

### O: order and ties (D3), jurisdictions ZZ-O1 and ZZ-O2

The configuration is chosen by the port: three rules at one priority, with the rates and names such that the port's answer changes when the tie order changes (that is F8's condition). Add a lower-priority rule uploaded last and a higher-priority rule uploaded first, so that "ascending" is asked too.

- **O1 (PUT ZZ-O1, tier 1).** Upload order `zeta, alpha, mid`.
- **O2 (quote ZZ-O1, tier 1).**
- **O3 (PUT ZZ-O2, tier 1).** Names with a suffix that keeps the relative order, uploaded in the reverse order `mid, alpha, zeta`. Distinct names in the two jurisdictions avoid a name collision, which block I asks about separately.
- **O4 (quote ZZ-O2, tier 1).**

If the answers follow the reverse of the upload order, ties keep upload order (D3 confirmed). If both answers are identical and equal the alphabetical order, ties are broken by name. If both are identical and match neither, suspect hash order, a descending priority, or "last wins". Group-level permutations (groups swapped) are deferred.

### Z: zero quantity (D21), jurisdiction ZZ-Z

- **Z0 (PUT, tier 1).** Three SKUs with rules (one not referencing `quantity`, one with `quantity > 0` in the match if the dialect allows it), and one SKU with no rule.
- **Z1 (quote, tier 1).** Lines at quantity 0 for each of the three shapes, plus a quantity 1 line with no matching rule and a quantity 1 control with a matching rule. This tells apart:
  - the port's hand list (everything kept, since ZZ-Z is not on the list);
  - H-norule: a line to which no rule applied is dropped;
  - H-qty: only the rule that references `quantity` drops its line.
- **Z2 (quote, tier 2).** Every line at quantity 0, to see an empty line list, a zero total, or an error.
- **Z3 (quote, tier 2).** Quantity 0 in one real jurisdiction that is neither on the D21 list nor already covered by a zero-quantity golden, chosen by traffic. Offline: list the jurisdictions with such a golden. Every other jurisdiction is a guess of "kept".

### E: expression semantics (D9), jurisdiction ZZ-E

- **E0 (PUT, tier 1).** Six rules, each on its own SKU, with these match forms:
  1. `unknown == 'x'` (the golden r5-11 form, as a control)
  2. `!(unknown == 'x')`
  3. `unknown == 'x' || sku == E3`
  4. `sku == E4 || unknown == 'x'`
  5. `unknown != 'x'`
  6. `!(exemptionCode == 'X')`, a known field whose value is absent on the line
- **E1 (quote, tier 1).** One line per rule. For each line the rule either applies or it does not.

| Rule | Port (rule skipped on error) | "Unknown evaluates false/null" |
| --- | --- | --- |
| 1 | no | no |
| 2 | no | yes |
| 3 | no | yes |
| 4 | yes if `||` short-circuits | yes |
| 5 | no | yes |
| 6 | yes | yes |

The raw `error.message`, if any, is stored with the answer.

### X: exemption spellings (D12), jurisdiction ZZ-X

Use the exemption mechanism of the existing goldens. Lines carry identical prices and distinct SKUs, so a full tax on a line means the code did not match.

- **X0 (PUT, tier 1).** The exemption rules for the codes `ABC`, `ID1` and `KIT1`.
- **X1 (quote, tier 1).** Codes `ABC` (control), `abc`, `AbC`, ` ABC`, `ABC `, `  abc  `. The port predicts that all match.
- **X2 (quote, tier 2).** Whitespace classes and folds that tell the JVM idioms apart:
  - tab, `\n`, NBSP (U+00A0), ideographic space (U+3000) and a zero-width space around `ABC`;
  - `ıd1` (dotless i) and `İD1` for `ID1`;
  - the Kelvin sign for `KIT1`.

  The port's `TrimSpace` predicts NBSP and U+3000 trim. Java `trim()` does not strip NBSP. The ASCII-only reading is another hypothesis.
- **X3 (quote, tier 2).** State matrix: absent, `null`, `""` and `" "`.

### V: input values (quote only, on the ZZ-R config), D25 and the invariants

- **V2 (tier 1).** `unitPrice` -10 at 5%. Negative tax, 0, or a 400? The port's property test assumes tax is never negative.
- **V3 (tier 1).** `quantity` -1, same question.
- **V5b (tier 1).** A quote line with an unknown category `XYZ`. D22 covers only the upload. Is the quote rejected with 400, or accepted with tax?
- **V1 (tier 2).** One line per spelling of `unitPrice`: `12.5` (control), `"12.5"`, `"12.50"`, `" 12.5 "`, `"+12.5"`, `"1.25e1"`, `1.25E1`. The raw scale of the output is stored.
- **V4 (tier 2).** `quantity` as `1.5`, `"2"` and `2.0`.
- **V5a (tier 2).** Category spellings `"food"`, `"Food"` and `"FOOD "`.

### I: persistence and identity (B7), jurisdiction ZZ-I

- **I3a (PUT, tier 1).** Rules `alpha` (SKU I-a, 5%) and `gamma` (SKU I-c, 4%).
- **I3b (PUT, tier 1).** Same jurisdiction, rules `alpha` (SKU I-a, 7%) and `beta` (SKU I-b, 3%).
- **I3c (quote, tier 1).** Lines I-a, I-b, I-c.
  - Replace gives 7%, 3%, 0.
  - Upsert-merge gives 7%, 3%, 4%.
  - Append gives I-a at 12% (or both rules), 3%, 4%.
  - A 409, or a 500 from a unique key, is also an answer.
- **I1 (PUT, tier 2).** Two rules with the same name in one group (2% and 4% on one SKU), in a separate jurisdiction ZZ-D.
- **I2 (quote, tier 2).** Only if I1 was accepted. Which rule wins: first, last or both?

### U: upload validation, jurisdiction ZZ-U

- **U1 (PUT, tier 2).** The unknown category value that D22 describes, exactly in the shape of the design doc. Is it 400?
- **U2a (PUT, tier 2).** A group with `rules: []` followed by a valid group (D15).
- **U2b (quote, tier 2).** The valid group's rules apply, and the empty group has no effect.
- **U3 (PUT, tier 2).** An otherwise valid upload with a syntax error in one `match`. A 400 at upload or acceptance and a failure at quote time? The raw message may name the rule.

### J: jurisdiction layering and postal codes (B10, D18), run last, country ZY (tier 3, drop first)

Skip J0 to J2 if the full `decisions.md` already pins layering with goldens.

- **J0a (PUT ZY, tier 3).** A country-level rule on SKU Ja (2%).
- **J0b (PUT ZY-1, tier 3).** A region-level rule on SKU Jb (3%) and a rule on SKU Jp that matches when `postalCode` starts with `H3A 1`.
- **J1 (quote to ZY-1, tier 3).** Lines Ja and Jb. Both rule sets, or only the region's?
- **J2 (quote to ZY, region `9`, tier 3).** Line Ja. Fallback to the country rules, or none?
- **P1 (quote to ZY-1, tier 3).** Postal code `h3a 1b2`, line Jp (case sensitivity of the prefix).
- **P2 (quote to ZY-1, tier 3).** Postal code ` H3A 1B2` (leading space, no trim).

### Spare (2)

For re-asking a shared PUT or quote that was rejected as a whole. If unused, they stay unused.

### Totals

| Tier | Requests |
| --- | --- |
| 1 (must): K 4, R 6, C 2, O 4, Z 2, E 2, X 2, V 3, I 3 | 28 |
| 2 (should): C2, Z2, Z3, X2, X3, V1, V4, V5a, I1, I2, U1, U2a, U2b, U3 | 14 |
| 3 (may): J0a, J0b, J1, J2, P1, P2 | 6 |
| Spare | 2 |
| **Total** | **50** |

### Cut order

Drop in this order: P2, P1, J2, J1, J0b, J0a (the J group goes as a unit), then I2, I1, V4, V1, Z3, Z2, U3, U2b, U2a, U1, V5a, X3, X2, C2. Do not cut tier 1 and do not cut the spare below one request.

## 6. After the answers

1. Classify each contradiction: a **flipped decision** (a new value of a listed choice) or a **new decision** (a rule nobody wrote down). New decisions mean the in-house measures were blind there, and the same technique is then owed on the neighboring area.
2. Change the port only from an answer, never from a hypothesis. For each change record: the minimal input, the legacy build id that answered, the decision it changes, and the evidence label.
3. Keep observations and mechanisms apart. "FOOD lines at 25% round half-up" is an observation. "Rounding follows the rate" is a mechanism, and it needs its own distinguishing request before it goes into the port.
4. Add every answer, raw, to the goldens as round 10, with the build id and headers, and add the comparator exceptions B1 revealed as raw checks.

## 7. Stopping rule and what the next round would add

Stop asking when all of these hold:

- the round produced no new decisions, only flipped values or none;
- every open hypothesis in section 2 has been asked once;
- the shadow sample (F4) of `n` independent production-shaped requests agrees raw, with the bound `3/n` stated for that distribution only.

This says nothing about inputs outside that distribution, such as hostile spellings, jurisdictions without traffic or configurations that nobody has uploaded yet. If the round yields new decisions, there is no further stand round before cutover. The mitigation is then a tighter shadow period and a rollback plan, which the change ticket should state explicitly.

## 8. Timeline

- Week 0 (now): F1 to F5, F7 and F8. Fill in the port's predictions. Agree the scratch jurisdictions with the owners and the two other teams. File the ticket with this plan.
- Week 1: the round (K1, K2 first, K3, K4 last). Start shadow traffic in parallel.
- Week 2: classify and fix. Re-run the parity suite raw. Replay the round's requests against the port.
- Week 3: freeze, review the shadow-traffic bound, go or no-go.
