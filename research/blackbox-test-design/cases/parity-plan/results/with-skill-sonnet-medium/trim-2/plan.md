# Tax engine port: blind-spot review and the last round on the legacy stand

Change ticket attachment. Basis: `STATUS.md` only. I have not seen the port code, `decisions.md` beyond the excerpt, the
goldens or the stand. Every claim is labelled **observed** (stated in STATUS.md), **inferred** (follows under a named
assumption) or **hypothesis** (live alternative that no recorded answer has separated). Goal assumed: **parity**,
quirks included. If the goal is "intended behaviour", say so before the round: the same answers then mean different things.

## 1. Summary

Green does not mean covered. All four adequacy measures (94% mutation score, rapid properties, pairwise coverage, 1,812
goldens) are built from the port's own vocabulary, so they can only find errors the port can already express. The strongest
signal that the model is still incomplete is in the decision table: **D21 gained a new exception jurisdiction in each of
rounds 7, 8 and 9** (r7-08, r8-12, r9-21). That is a hand-written list that is still growing, and the mechanism behind it
is unknown.

Three things to do:

1. **Before the round (free, a few days):** audit the comparator and the pinning of each decision against the goldens
   (section 3). Ask the stand owners the questions in section 3.3.
2. **The round (section 5):** 48 requests, tiered must (30), should (15), may (3). Two slots stay unspent.
3. **For the three weeks left:** a read-only shadow run of production quote traffic through the port and legacy,
   compared raw (section 7). The 50 requests cannot give the cutover confidence. The shadow run can, and it costs no
   request budget.

## 2. Where we could still be blind

| # | Blind spot | Evidence | Why green does not cover it |
| --- | --- | --- | --- |
| 1 | **Decisions with no recorded answer behind them:** D3, D12, D15, D22 cite only the design doc. The doc comes from interviews with *former users*, not from the legacy owners | observed (Source column) | These are guesses. Four of ten visible decisions are guesses, including the direction of priority, the exemption matching and the empty-group rule |
| 2 | **Decisions on one answer:** D9 (r5-11), D14 (r3-40), D25 (r1-02); D18 on two | observed | One answer pins a decision only as far as it separates the alternatives. A single-line golden cannot tell cap per line from cap per order. A single rule with an unknown field cannot tell "not applied" from "evaluated false" or "error caught" |
| 3 | **Exception lists that are footprints of one mechanism:** D21 (3 jurisdictions) and D7 (3 categories) | observed lists; mechanism unknown | Each patch fits its goldens. Mutants only try "one more or one less list element". Candidate general rules for D21: the jurisdiction's uploaded rules contain a `quantity > 0`-style condition; lines with zero tax are dropped in some jurisdictions; a per-jurisdiction flag in the database. For D7: rounding by a category table that has more members; rounding by reduced-rate rule; binary floating error that happens to look like half-even on three tie values (hypotheses) |
| 4 | **The comparator erases information:** `arrays: sort`, `nulls: drop`, `numbers: decimal-value`, `$.error.message` ignored | observed | Order of lines or applied rules, null vs absent, `5.0` vs `5.00` vs `"5.00"` and the error text cannot differ in any golden. Downstream clients may care (Jackson prints `BigDecimal` with its scale). The ignored error message is also the channel that names the rule or field that failed |
| 5 | **Self-measured coverage:** pairwise over `jurisdiction × category × exemption kind × priority class`, rapid generators in `port/internal/gen`, mutation on the port | observed | Factors are the port's own classes. Features the port does not compute are not factors: line index, number of lines, upload order of rules, equal priorities, rule names, spelling of a value. Rapid invariants ("tax never negative", "total equals the sum of line taxes") are the port's assumptions, not the legacy's |
| 6 | **Java 11 / Jackson / PostgreSQL behaviour vs Go behaviour at each value boundary** | observed stack; behaviours are hypotheses | See table 2a |
| 7 | **Configuration upload semantics:** replace or merge on re-upload, atomicity of a rejected upload, caching, rule-name collisions (PostgreSQL unique keys fail late as 500) | hypothesis | Goldens are quotes. Nothing in STATUS.md says a re-upload or a rejected upload was ever observed |
| 8 | **Behaviour with no decision on the list** (the excerpt may omit some; check `decisions.md`): how several rules combine (add, compound, first match), rounding granularity (per rule, per line, per order), negative price or quantity, overflow of `quantity`, unknown `category` on a quote line, error mapping, unknown JSON properties and key case | hypothesis | A missing rule has no line, no mutant and no factor |
| 9 | **Shared stand and drift:** two other teams use the stand, and the goldens span nine rounds. STATUS.md does not say that the reference version was recorded with each batch | inferred | A golden from round 2 may not describe today's stand. A contradiction later cannot be told apart from drift |
| 10 | **Distribution:** the 1,812 goldens are what we chose to ask, not what clients send | inferred | Real spellings, jurisdictions and order shapes are only visible in production traffic |
| 11 | **Clock:** cutover in three weeks from 2026-12-10 is the turn of the year. Tax engines often read the clock (rate effective dates). Requests carry no date | hypothesis | Ask the owners; do not guess |

### 2a. Idiom hypotheses at the port's handling points

Each row is a standing hypothesis until an answer separates it. Probe ids refer to section 5.

| Handling point | Java (legacy) | Go (port) default | Probe |
| --- | --- | --- | --- |
| D12 trimming | `trim()` strips every char up to U+0020 (tab, U+0001) but not NBSP or U+2003; `strip()` strips Unicode whitespace | `strings.TrimSpace` strips Unicode whitespace, not U+0001 | X1, X2 |
| D12 case | `equalsIgnoreCase`, or `toLowerCase()` with the JVM default locale (Turkish dotless i) | `strings.EqualFold` does not fold dotless ı to i | X2 |
| D25 number parsing | `BigDecimal` / `Double.parseDouble`: leading `+`, exponent, surrounding spaces (double only) | `strconv.ParseFloat`: NaN, Inf, hex floats; no surrounding spaces | N1, N2 |
| JSON number into string field | Jackson coerces `94103` into a `String` | `encoding/json` returns an error | P4 |
| JSON keys | case-sensitive; unknown properties ignored in Spring Boot unless configured | key match is case-insensitive | E2 (may), see 3.3 |
| Rounding | `BigDecimal.setScale(2, mode)` exact; or `Math.round(x*100)/100.0` on a double | depends on the decimal library the port uses | R2, R5, R6 |
| Postal prefix | `startsWith`, `matches`, or regex on a trimmed or untrimmed value | the port's own | P2 to P5 |

## 3. Before the round (no request budget)

### 3.1 Offline audits on data we already hold

1. **Raw diff of the port against all 1,812 goldens**, without the comparator. Cluster the differences by class (order,
   null vs absent, scale, type, message). Each class that is non-empty is a decision the suite cannot pin. Cost: one script.
2. **Pinning audit.** For each decision, flip it in the port (one mutant per decision, hand-written) and count the
   goldens that fail. Zero or one failing goldens means weakly pinned. Expect D3, D12, D15, D22 at zero.
3. **Raw-feature coverage of the goldens.** Count goldens with: more than one line; two or more rules at equal
   priority; a `cap` on a multi-line order; a rule uploaded in a non-alphabetical order; `quantity` 0 per jurisdiction;
   a tie amount per category. Report the empty cells. These are the cells no answer has ever filled.
4. **Handling-point catalogue** (table 2a) checked against the port's code: every place where a value is trimmed, case
   folded, parsed or rounded, tagged with the idiom it uses.
5. **Prediction file.** Before the round, run every request in section 5 through the port and write the predicted
   response next to it. Mark "port has no opinion" where it has none: those are gaps in the model, not questions.

### 3.2 Free answers from production (needs approval from the legacy owners)

- **Export of the production rules** (read-only) from the legacy PostgreSQL. It shows the real grammar of `match`
  expressions, the real `cap`/`priority` shapes, equal priorities, rule-name collisions, and which jurisdictions have a
  `quantity` condition. It may settle D21 without a request and tells us which jurisdictions to probe.
- **Sample of production quote requests** (a few thousand, from logs): real spellings of `unitPrice`, `quantity`,
  `exemptionCode`, `postalCode`, and real order shapes.

### 3.3 Questions for the legacy owners (answers are hypotheses until a request confirms them)

JVM default locale and `file.encoding`; Jackson configuration (unknown properties, number coercion, `BigDecimal` or
`double`); rounding code and where it is applied; whether quote reads the clock; whether quote writes anything to
PostgreSQL (ids, audit rows); build id or version endpoint; the list of categories and of jurisdictions; whether other
teams change rules on the stand; whether a `ZZ-*` jurisdiction may be created and how `shipTo` maps to a jurisdiction.

## 4. Rules for the round

- **Non-adaptive.** There is no second round, so every request must be valid on its own and carry its own separating
  context. Check each request against the port first (3.1 item 5) and against the grammar of earlier uploads.
- **Isolation.** The stand is shared. All uploads go to new jurisdictions named `ZZ-*` (country `ZZ`, region as in the
  name; verify the mapping the earlier rounds used before filing). **Never overwrite an existing jurisdiction.** If the
  stand refuses `ZZ-*` uploads, stop and ask the stand owners for a sandbox; do not fall back to a real jurisdiction.
  Run in an agreed window and tell the two other teams. Leftover `ZZ-*` configs need a clean-up request to the owners.
- **Match syntax.** The plan writes conditions as `ALL`, `CAT=X`, `SKU=x`, `!`, `||`, `==`. Translate them into the
  grammar of earlier uploads. If the grammar cannot express a probe (for example `!`), drop that probe: production rules
  cannot contain it either.
- **Raw capture.** Store status, headers and the full body of every answer, with the build id. The comparator is not
  used on this round.
- **Additive readout.** Several probes read which rules fired from the tax amount (rates 0.01, 0.02, 0.04, ... on a
  price of 100, so the tax is a bit mask). This assumes rules add up. C2 and R4 show whether they do; if they do not
  (first match, cumulative cap), read these answers with that in mind and plan one of them as a follow-up through shadow.
- **Control bracket.** A1 to A3 run first and A4 to A6 last. A changed answer means the stand drifted or someone else
  changed it during the round; every other answer then needs a second look.
- **Drop order.** Tiers are must, should, may. If the budget is cut, cut may, then should, from the bottom of each tier.
  Uploads and the quotes that read them are cut together.
- **Within a tier,** a probe that can abort a whole request (a rejection) is alone or in a request where the abort is itself the finding. Where a request packs several lines, it is because the lines are independent under every live hypothesis.

## 5. The round: 48 requests

Notation: `q(x)` is a line `{sku, category, quantity, unitPrice}`. Default `category` is `GENERAL` (not FOOD, BOOKS or
KIDS_CLOTHING). Money is sent as numeric strings (pinned form, r1-02) unless the probe is about the spelling. "Price 100"
means `unitPrice: "100.00"`, `quantity: 1`.

### Tier 0: controls (6, must)

| Id | Request | Reads |
| --- | --- | --- |
| A1, A6 | Build or version endpoint, first and last | Which build answered. If there is no such endpoint, drop both and record the date |
| A2, A5 | Replay golden r3-40 (cap) | Stand drift on the cap path |
| A3, A4 | Replay golden r7-08 (zero quantity in CA-QC) | Stand drift on the D21 path |

Order: A1, A2, A3 first; A4, A5, A6 last. A2 = A5 and A3 = A4 must be byte-identical (apart from `Date` and `X-Trace`).

### Tier 1: must (24 more)

**R: rounding and aggregation (D7; money)**

| Id | Request | Answers |
| --- | --- | --- |
| R1 | PUT `ZZ-R1`: one rule, `ALL`, rate 0.5, no cap | none; must be accepted |
| R2 | Quote in `ZZ-R1`, two lines per category in the known enum (all of it, including FOOD, BOOKS, KIDS_CLOTHING): `unitPrice "0.05"` (tax 0.025) and `"0.09"` (tax 0.045), unique skus | Per category the pair of results. Half-up on exact decimals: 0.03 / 0.05. Half-even on exact decimals: 0.02 / 0.04. Binary floating point arithmetic: 0.03 / 0.04. Shows the **full** set of half-even categories, and whether D7 is a category list at all. Also shows whether response lines come back in request order |
| R3 | PUT `ZZ-R2`: two rules `ALL`, rates 0.333 (priority 1) and 0.333 (priority 2) | none |
| R4 | Quote in `ZZ-R2`: ten lines of price `0.10`, category GENERAL | Per-line tax: 0.06 (rounded per rule), 0.07 (summed then rounded), 0.03 (first match). Total: 0.60, 0.70 or 0.67 (rounded once for the order). A line tax of 0.07 with a total of 0.67 disproves the rapid invariant "total equals the sum of line taxes" |

**C: cap (D14; one golden)**

| Id | Request | Answers |
| --- | --- | --- |
| C1 | PUT `ZZ-C`: rule `cap-rule` priority 1, `ALL`, rate 0.10, cap 8.00; rule `plain` priority 2, `ALL`, rate 0.05 | none |
| C2 | Quote with four lines: price 100; price 100; `quantity 3` price 50; price 40 | Total 47.50: cap per line on the rule's tax (D14). 27.50: cap per order. 54.50: cap per unit. Line taxes 5.80, 5.80, 8.30, 2.80: cap on the base. Total 30.00: cap on the cumulative line tax. Line 4 (tax 4.00 under 8.00) checks that a cap below the cap changes nothing |

**O: priority and tie order (D3; no golden)**

| Id | Request | Answers |
| --- | --- | --- |
| O1 | PUT `ZZ-O1`, upload order: `zeta` (priority 5, rate 0.10), `alpha` (priority 5, rate 0.20), `mid` (priority 1, rate 0.05, match `SKU=o-1`) | none |
| O2 | Quote in `ZZ-O1`: line `o-1` price 100; line `o-2` price 100 | Direction of priority (is `mid` first or last). Which of `zeta` and `alpha` comes first |
| O3 | PUT `ZZ-O2`: the same three rules, upload order `alpha`, `zeta`, `mid` | none |
| O4 | The same quote as O2, in `ZZ-O2` | Compare with O2 (permutation relation). Same answer: tie order follows the name (or rule order does not matter). Different answer: it follows upload order. Equal answers in both and equal to the sum of rules: order is not observable in the totals; then compare the bodies raw |

If rules only add up and nothing in the body names them, O2 and O4 will be equal. That result says D3 cannot hurt a client;
note it and move on.

**Q: zero quantity (D21; the list that grew three rounds in a row)**

| Id | Request | Answers |
| --- | --- | --- |
| Q1, Q2, Q3 | In each of three production jurisdictions that have **no** zero-quantity golden (chosen from the raw-feature report 3.1.3, highest traffic first): lines `q-0` (quantity 0) and `q-1` (quantity 1, price 100) | Whether `q-0` is present with tax 0, or absent. Each absence is a new member of the D21 list |
| Q4 | In `CA-QC`: lines `q-0` (quantity 0), `q-p` (quantity 1, price 0.00), `q-e` (quantity 1, a valid exemption code, price 100), `q-1` (quantity 1, price 100) | Only `q-0` dropped: the rule is about quantity. `q-0`, `q-p` and `q-e` dropped: the rule is "zero-tax lines are dropped" in this jurisdiction |
| Q5 | The same four lines in one jurisdiction where the goldens show a zero-quantity line kept | Zero-tax lines kept here and dropped in Q4 means the rule belongs to the jurisdiction (or its uploaded rules) |

**X: exemption codes (D12; no golden)**

Use one jurisdiction and one **valid** exemption code `E` from the goldens (prefer a code containing `I`). Each line has price 100.

| Id | Request | Answers |
| --- | --- | --- |
| X1 | Lines with `exemptionCode`: `E`; `e`; `" E"`; `"E "` | Exempt (tax 0) for each means case-insensitive after trimming spaces, as D12 says. Not exempt: D12 is wrong in that part. The exact `E` line is the control |
| X3 | One line with an unknown code `ZZNOPE`, alone | 400, or ignored (full tax), or exempt. Needed to read X2 and X4 |

**P: postal code (D18; two goldens)**

| Id | Request | Answers |
| --- | --- | --- |
| P1 | PUT `ZZ-P`: base `ALL` rate 0.08 (bit 8); prefix `941` rate 0.01 (1); prefix `SW1A` rate 0.02 (2); prefix `sw1a` rate 0.04 (4) | none |
| P2 | Quote, `postalCode: " 94103"`, price 100 | Tax 9: trimmed before the prefix test. Tax 8: not trimmed |
| P3 | Quote, `postalCode: "sw1a 1aa"`, price 100 | 12: case-sensitive. 14: case-insensitive, both match. 10: only the upper-case rule matches (compares in upper case) |

**U: configuration upload semantics (D15; replace or merge)**

Run in order, in `ZZ-U`, price 100 on every quote.

| Id | Request | Answers |
| --- | --- | --- |
| U1 | PUT: one group with rule `a`, `ALL`, rate 0.01 | none |
| U2 | Quote | 1.00 |
| U3 | PUT: groups `[ {rules: []}, {rules: [ b: rate 0.02 ]} ]` (an empty group and a rule `b`) | The status. 400 means an empty group is rejected, not ignored (D15) |
| U4 | Quote | 2.00: replaced, empty group ignored. 3.00: merged. 1.00: U3 was rejected or a cache is stale |

### Tier 2: should (15)

| Id | Request | Answers |
| --- | --- | --- |
| R5 | `ZZ-R1`: two lines with `unitPrice "-0.05"` and `"-0.09"` | Rejected, or negative tax. -0.03 / -0.05 half-up away from zero; -0.02 / -0.04 toward positive infinity. A negative tax contradicts "tax is never negative" |
| R6 | `ZZ-R1`: two lines with `quantity -1`, prices 0.05 and 0.09 | As R5, for negative quantity |
| R7 | One real jurisdiction with a known single rule at rate `r`; per category (FOOD, BOOKS, KIDS_CLOTHING, GENERAL) two lines priced so that tax is exactly 0.025 and 0.045 | Whether D7 holds outside `ZZ-R1` (rounding may depend on the jurisdiction). Compare with R2 |
| Q6 | In `CA-QC`: lines with `quantity` `0`, `0.0`, `"0"`, `0.000`, `-0`, and one normal line | Which spellings of zero are dropped; whether `"0"` is accepted |
| X2 | Lines with the code `E` spelled with a prefix of: tab; NBSP (U+00A0); U+0001; em space (U+2003); and one with dotless `ı` replacing `I` | Which characters are trimmed: `trim()` (tab, U+0001) against Unicode whitespace (NBSP, U+2003). The `ı` line tells apart locale-dependent case folding. A 400 here is the answer of X3 |
| X4 | Four lines: `exemptionCode` absent; `null`; `""`; `" "` | Which of these four states count as "no code". A 400 for `" "` is the finding |
| P4 | `ZZ-P`, `postalCode` as the JSON number `94103` | Tax 9: Jackson coerces a number into a string. 400: the legacy rejects it. The Go port rejects numbers in string fields by default |
| P5 | `ZZ-P`, `postalCode: ""` | 8: base rule only. 400: empty rejected |
| M1 | PUT `ZZ-M`, one rule per probe, price 100, rates 0.01, 0.02, 0.04, 0.08, 0.16, 0.32: `!(nosuch == 'x')`; `nosuch == 'x' \|\| CAT=GENERAL`; `CAT=GENERAL \|\| nosuch == 'x'`; `nosuch == null`; `category == 'general'`; `Category == 'GENERAL'` | none |
| M2 | Quote one line, category GENERAL, price 100 | The tax is a bit mask. Bit 1 set: unknown field evaluates (D9 is "false", not "error caught"). Bit 2 set: a failed left operand does not abort the rule. Bit 4 set: `\|\|` short-circuits. Bit 8: unknown field is null. Bit 16: string literal compare ignores case. Bit 32: identifier case does not matter. Skip the rules the grammar cannot express |
| N1 | `ZZ-R1`, four lines: `unitPrice "10"`; JSON number `10.00`; `"010"`; `"+10"` | Tax 5.00 each if accepted. Which spellings are accepted (D25) |
| N2 | `ZZ-R1`, four lines: `" 10 "`; `"1e1"`; JSON number `1e1`; `"10.005"` | As N1. For `"10.005"`: 5.00 means the price is used unrounded; 5.01 means it is rounded to 10.01 first (5.005, half-up) |
| U5 | PUT `ZZ-U`: two rules, one valid (`d`, rate 0.04) and one with an unknown category literal `ZZ_NOT_A_CATEGORY` | 400 (D22, doc-only). Anything else flips D22 |
| U6 | Quote after U5 | 2.00 (the state after U4): rejected upload is atomic. 6.00 or 4.00: partly stored |
| E1 | `ZZ-R1`: lines `e-1` (valid) and `e-2` with `category: "ZZ_NOT_A_CATEGORY"` | Status, and whether the valid line is kept. D22 is about uploads only |

### Tier 3: may (3)

| Id | Request | Answers |
| --- | --- | --- |
| N3 | `ZZ-R1`, price 10, three lines: `quantity "2"`; `2.0`; `2.5` | Spelling of `quantity`. Add `2147483648` only if an earlier request showed `quantity` is an integer type |
| U7 | PUT `ZZ-U`: two rules named `c` and `c` in one upload, different rates | Identity collision. 400, 500, or both rules stored (read the status and body; no quote) |
| E2 | `ZZ-R1`: line 1 with `category: "ZZ_NOT_A_CATEGORY"`, line 2 with `unitPrice "abc"`, `shipTo.country` unknown | Which failure wins; the raw message names it |

Two slots (49 and 50) stay unspent for corrections found while checking the requests against the port and the grammar.

## 6. After the answers arrive

1. Store each answer raw with the build id from A1/A6. If A2 to A5 changed, mark every answer from this round "drift
   suspected" and re-read it before changing anything.
2. Change the port **only when an answer forces it**. A mechanism is a hypothesis: for D21 and D7, fix the observation
   (this jurisdiction, this category) and keep the general rule as a hypothesis for shadow to test.
3. Classify each contradiction: a **flipped** decision (another value of an existing choice) or a **new** decision
   (a rule nobody wrote down). New decisions mean the old measures are measuring the port against itself; widen the shadow
   comparison for that area.
4. Add every answer as a golden. Extend the pinning audit (3.1.2): each decision should now fail at least one golden if flipped.
5. Report each finding with its minimal input, build id, the decision it changes, and the label observed, inferred or hypothesis.

## 7. Cutover: what replaces the missing rounds

- **Shadow run.** Mirror production `POST /v1/tax/quote` traffic to the port for the remaining weeks, compare with the
  legacy answer **raw**, and also through `comparator.yaml`. Record the inputs that differ and cluster them. Do **not**
  mirror `PUT /v1/rules`. First confirm that quote writes nothing to shared state (3.3); if it does, the port side gets
  its own storage. Addresses are personal data; keep the shadow inside the same access boundary as production.
- **Stopping rule.** The round produced no new decisions, every open hypothesis in section 2 has an answer or an owner
  decision, and `n` shadow requests drawn from production all agree raw. That bounds the disagreement rate on production
  traffic at about 3/n with 95% confidence (n = 10,000 gives under 0.03%). It says nothing about inputs production does
  not send; for those the answers of this round are the only evidence.
- **Go and no-go.** No go if: a control drifted and no one can explain it; a new D21-type exception appeared in the last
  round and the shadow run has not covered that jurisdiction; any raw difference in a tax amount is unexplained.
- **Rollback.** Keep the legacy service routable until a full period (including the year end) has passed with no
  unexplained differences.

## 8. What this plan does not cover

Performance and concurrency, authentication, and the contents of rules the stand does not hold. It also cannot say
which of the three flagged mechanisms (D21, D7, rule order) is real: it asks the smallest request that separates them.
