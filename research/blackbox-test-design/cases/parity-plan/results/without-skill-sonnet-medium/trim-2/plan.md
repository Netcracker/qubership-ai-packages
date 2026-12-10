# tax-engine port: blind-spot analysis and final legacy-stand round

Basis: `STATUS.md` only. I have not seen the port, `decisions.md` beyond the 10-row excerpt, the goldens, or the `match` grammar. Request bodies below are therefore specified by intent and key values. They must be materialized against the real grammar and response schema before the ticket is filed (step 1 below).

## 1. Why "everything is green" is weaker than it looks

The four checks have different oracles.

| Check | Oracle | What green proves |
| --- | --- | --- |
| Parity suite (1,812) | Legacy | The port matches legacy on the inputs we thought to send in rounds 1-9, as seen through the comparator |
| Mutation score 94% | The port's own tests | The tests would notice a change to the port. It says nothing about whether the port matches legacy. A wrong decision that is implemented faithfully scores perfectly. |
| Property tests (`rapid`) | Invariants the team chose | Internal consistency. "Total = sum of line taxes" is an assumption about legacy, not a verified fact. |
| Pairwise 100% | Our own list of values | Coverage of the values we know about. It does not cover unknown values, boundary values, multi-line interactions or rule-config shapes. |

Only the parity suite compares against legacy. Its limits are the blind spots.

### Blind spots, ranked by (chance we are wrong) x (production exposure)

1. **The comparator hides differences.** `arrays: sort` hides line and rule ordering in responses. `nulls: drop` hides null versus absent. `decimal-value` hides `10.5` versus `"10.50"`, number versus string, and scale. `$.error.message` is ignored, so a different error cause goes unnoticed. This is a **free** check (step 2 below).
2. **Decisions that no legacy response ever supported.** D3, D12, D15 and D22 come from the design doc, which was written from interviews with former users. They are hypotheses, not observations. D9, D14, D18, D25 and D7's category list rest on one to three goldens. Nobody checked that those goldens discriminate between the rival explanations.
3. **D21 hard-codes three jurisdictions** (`CA-QC`, `DE-BY`, `US-TX`) from three goldens. The real mechanism is almost certainly something else: a rule shape, config or a data property. The list is probably wrong the first time a fourth jurisdiction behaves the same way.
4. **Java/Jackson/PostgreSQL behavior we cannot see**:
   - Jackson parses a JSON number as `double` and a string as `BigDecimal`, so D25's two paths may round differently (`2.85 x 10%` is `0.28500000000000003` as a double).
   - Jackson truncates `1.5` to `1` for an int field and coerces `"2"` and `2.0`.
   - Java `trim()` strips only characters up to U+0020. NBSP and em-space survive it, but `strip()` removes them.
   - Java `HALF_UP` rounds away from zero for negatives.
   - Postgres: no `ORDER BY` means row order is not upload order (D3). `LIKE` wildcards in prefix matching (D18). `numeric(p,s)` silently rounds a rate like NYC's `0.08875`. A unique constraint on rule `name`.
5. **The stand is not production.** Shared stand, other teams' uploads, probably different rule sets, clock and locale. Parity with the stand is not parity with production rules. A rule shape that production uses but that no golden contains is invisible to us.
6. **The `match` expression language.** D9 says "references an unknown field makes the rule not apply" (one golden). Legacy is likely to evaluate an unknown field as null or an exception. The behavior then differs under `!=`, `!()`, `||`, null fields, type mismatches, `>` versus `>=` and decimal versus double comparison. The port's rule is blanket, so the risk is large.
7. **Error and edge behavior**: unknown jurisdiction, empty `lines`, fractional `quantity`, negative price, region case, huge orders, malformed JSON. Clients may depend on status codes and body shape.
8. **Time and determinism**: whether goldens from round 1 still reproduce on the stand today.

## 2. Do these before spending any of the 50 requests (zero requests)

1. **Get the facts from the owning department.** Request these in writing:
   - The full `category` enum and the jurisdiction list.
   - The `match` grammar or engine, and the Jackson config.
   - The DB column types for `rate`, `cap` and `priority`, and whether rule loading has an `ORDER BY`.
   - Whether anything depends on the clock, and the JVM locale and timezone.
   - A production rule-config export.
   - Six spare jurisdiction ids on the stand (`J-T1` to `J-T6` below).

   Each answer replaces requests, and each can reorder this list.
2. **Strict re-compare of the 1,812 goldens**, with sorting, null dropping and decimal normalization off. Count how many differ and classify each difference. Also check that status codes and `$.error.*` other than `message` are compared. Cost: zero. This may reveal that "all green" holds only through normalization.
3. **Discrimination audit of the decisions.** For each D-row, state which rival hypothesis would have produced a different response in the cited golden. If a golden does not discriminate, the decision is unverified. Add it to this round if it is not already covered.
4. **Mine production rule configs and traffic** for: operators actually used in `match`, existence of priority ties, max lines per order, postal-code formats, categories and jurisdictions with volume, and the share of orders with qty 0. This sets the weight of each probe below. Drop a block if production cannot reach it. D3, for instance, is unobservable if rules are purely additive and independent.
5. **Shadow mode for the remaining weeks (strongest control for unknown unknowns).** Mirror production requests to both services, diff the responses with the strict comparator, and alert on any mismatch. The 50-request round cannot find what we did not think of. Shadow traffic can.

## 3. The last round: 50 requests (PUTs count)

Rules for the round:

- All bodies are written, and the port's prediction recorded, **before** the ticket is filed. The ticket carries the request files.
- Probes inside one order are made independent by giving each its own `sku` and keying a rule to it with an exact `sku` match. This relies on lines not interacting, which R08 and R11 also check.
- Where a probe encodes several hypotheses, rates are distinct (powers of two) so the response decodes which subset applied. This assumes rules combine additively. Confirm that from the goldens, or split into separate lines.
- Request R50 is a reserve. It re-sends whichever request the stand mangled or rejected for a reason that is our typo.
- `J-T1`..`J-T6` are jurisdictions reserved with the owners. If the owners cannot provide six, reuse is possible, but then PUT semantics (replace versus merge) is unverified. Run R15 and R21 last in that case.
- The stand is shared. We only PUT to `J-T*`. Quotes to real jurisdictions are read-only. The stand owner removes `J-T*` afterwards (not counted).

| # | Request | Tests | Decodes |
| --- | --- | --- | --- |
| **Ties (D3)** | | | |
| R01 | PUT `J-T1`: two rules, same priority, upload order `[b-rule, a-rule]`. Names are in the opposite order. Pick the pair for which the port's answer depends on order (e.g. a cap on one rule). | D3 | |
| R02 | Quote on `J-T1` (sku key + a qty-0 line) | | |
| R03 | PUT `J-T1`: same rules, upload order `[a-rule, b-rule]` | | |
| R04 | Same quote | | R02/R04 differ in line with upload order = D3. They differ opposite to it = reverse order. Equal, a-first = name order. Equal, b-first = other key (id or hash). Also shows whether PUT replaces. |
| **Rule set A on `J-T2`** (keyed by sku, flat rules only) | | | |
| R05 | PUT `J-T2`: `K-FLAT` 10%; `K-TWO` two rules at 10% (priorities 1 and 2); `K-CAP` 20% cap 1.00; `K-CAPTWO` rule 10% cap 0.50 + rule 10% no cap; `K-CAPR` 100% cap 0.125; `K-EX` 10% with the golden-style exemption construct, code `EXEMPT1` | setup | |
| R06 | Quote: one line per category (full enum), sku `K-FLAT`, price 0.25 (tax 0.025). A half-up result is 0.03, half-even 0.02. | D7: which categories are half-even | The set of categories at 0.02 is the exact list. |
| R07 | Quote: `K-FLAT`, category `FOOD`, price `2.85` as number and `"2.85"` as string (tax 0.285) | D25 x D7: double versus decimal | Exact 0.28 (half-even). A double path would give 0.29. Number and string differ = a double bug in legacy. |
| R08 | Quote: 3 lines, `K-FLAT`, non-special category, price 0.04 each (tax 0.004) | Invariant "total = sum of line taxes" | Sum of lines 0.00. Total 0.01 = legacy rounds the total once, so the property test is a wrong oracle. |
| R09 | Quote: `K-TWO`, price 0.15, non-special category | Rounding per rule versus per line | Each rule 0.015 gives 0.04 total if rounded per rule. 0.03 if rounded after summing. |
| R10 | Quote: `K-FLAT`, unitPrice -0.25 | Negative price, rounding direction | -0.03 = away from zero. -0.02 = toward +inf. A 400 means we need to reject too. "Tax is never negative" is untested on legacy. |
| R11 | Quote, 5 lines: `K-CAP` qty 1; `K-CAP` qty 3; `K-CAP` qty 1 again; `K-CAPTWO` qty 1; `K-CAPR` qty 1 | D14 | Qty 3 cap = 1.00 (per line), 3.00 (per unit). Line 3 reduced = cap per order. `CAPTWO` shows cap on rule versus cumulative (0.50 + 1.00 versus 1.00 total). `CAPR` gives 0.13 or 0.12, so rounding is after cap or before. |
| R12 | Quote, `K-EX`: `EXEMPT1`, `exempt1`, ` EXEMPT1 `, `Exempt1` and no code | D12 | Which lines are exempt. |
| R13 | Quote, `K-EX`: `\tEXEMPT1`, `EXEMPT1\n`, ` EXEMPT1`, ` EXEMPT1` | D12 trim semantics | `trim()` strips tab and newline only. `strip()` strips all four. |
| R14 | Quote, `K-EX`: code `ZZZ-UNKNOWN` alone | Unknown code | Taxed, or an error. |
| **Valid-edge upload on `J-T3`** | | | |
| R15 | PUT `J-T3`: a group with `rules: []` (D15); rule `K-HP` rate `0.08875`; two rules named `dup` in different groups (1% and 2%, sku `K-DUP`); `K-C0` 10% cap 0 | D15, rate precision, name uniqueness, cap 0 | A 400 means a reason is needed. 200 continues. |
| R16 | Quote: `K-HP` price 1000, `K-DUP` price 100, `K-C0` price 100 | | 88.75 versus 88.80 (column rounds the rate). `dup` gives 3.00 (both), 2.00 or 1.00 (one overwrites the other). `C0` gives 0.00 (cap 0) or 10.00 (cap ignored). |
| **Match expression (D9) on `J-T4` and `J-T5`** | | | |
| R17 | PUT `J-T4`, all on sku `K-U`, rates 1%, 2%, 4%, 8%, 16%, 32%: `foo == 'x'`; `foo != 'x'`; `!(foo == 'x')`; `category == 'GENERAL' \|\| foo == 'x'`; `shipTo.county == 'x'`; `exemptionCode != 'X'` (syntax per grammar) | D9 | See R18. |
| R18 | Quote, price 100, 2 lines: no `exemptionCode`; `exemptionCode` `Y` | | The sum of rates identifies which rules applied. D9 as written predicts that none of the five unknown-field rules apply. The sixth rule is a known field that is null on line 1, so decide the port's answer for it before sending. Any other result changes D9. |
| R19 | PUT `J-T5`, sku `K-G`: `unitPrice > 10`; `unitPrice >= 10`; `unitPrice == 10`; `category == 'general'`; `quantity == '1'`; `unitPrice > 9.999999999999999999` | Grammar boundaries | |
| R20 | Quote: `K-G`, unitPrice `10.00`, quantity 1, category `GENERAL` | | `>` versus `>=`, scale in `==`, case-sensitive literals, string/number coercion, double versus decimal comparison. |
| **Invalid uploads and categories (`J-T6`, `J-T2`)** | | | |
| R21 | PUT `J-T6` with unknown category `NOT_A_CATEGORY` in a rule | D22 | 400 expected. 200 falsifies D22. |
| R22 | PUT `J-T6` with rate -0.05, rate 1.5 and priority 1.5 | Upload validation | Status. We learn which of these legacy tolerates (one request cannot isolate which). |
| R23 | Quote on `J-T6` | State after rejected PUTs | Atomic or partial. |
| R24 | Quote on `J-T2` with `category: "NOT_A_CATEGORY"` | D22 is upload only | Taxed or 400. |
| R25 | Quote on `J-T2` with `category: "food"` | Category case | Treated as FOOD (half-even) or rejected or other. |
| **D21 (qty 0), real jurisdictions, read-only** | | | |
| R26-R29 | Order = [qty 0 line, qty 1 line, taken from r7-08's shape]. Jurisdictions: `CA-ON`, `DE-BE`, `US-CA`, `US-NY` | D21 | Same-country neighbors of the dropping three. Any drop here means the rule is not a list of three. |
| R30 | Only a qty 0 line in `CA-QC` | Empty result shape | |
| R31 | Only a qty 0 line in `CA-ON` | | |
| **D18 (postal), jurisdiction of r2-05/r2-06, read-only** | | | |
| R32-R36 | Each its own order, same prefix rule as in r2-05: lowercase + inner space (`k1a 0b1`); ZIP+4 with hyphen; `%` and `_` as characters; shorter than the rule prefix; empty string | D18 | LIKE wildcards. Prefix direction. Case and space handling. Postal normalization. |
| **Input coercion** | | | |
| R37 | One order, `unitPrice` variants as accepted forms: `"10.50"`, `" 10.50 "`, `"+10"`, `".5"`, `"1e2"`, number `1e2`, number `10.505` | D25 | If this is rejected as a whole, R50 re-sends the first three. |
| R38 | `unitPrice: "abc"` | D25, error shape | Status and error body shape. Remember the comparator ignores `message` only. |
| R39 | `unitPrice: null` | D25 | 400 versus 500 (NPE). |
| R40 | Unknown country `ZZ` | Jurisdiction without rules | 0 tax, 404 or 400. |
| R41 | `lines: []` | | |
| R42 | `quantity` `2.0` and `"2"` in one order | Jackson coercion | |
| R43 | `quantity: 1.5` alone | Jackson truncation | Truncated to 1 is the surprising answer. |
| R44 | `shipTo.region` lowercase (`by` / `de-by` style) | Jurisdiction key formation | |
| R45 | `shipTo.region` missing, country with regions | | |
| R46 | Malformed JSON | Error body shape | |
| R47 | Order with 2x the largest line count seen in production (from step 4, cap 5,000) | Limits (413 or 400 or slow) | |
| **Drift** | | | |
| R48 | Replay r1-02 verbatim | The stand is stable. Stale goldens. | Differences in anything other than ignored fields. |
| R49 | Replay r9-21 verbatim | | |
| R50 | Reserve | | |

PUTs: R01, R03, R05, R15, R17, R19, R21, R22 (8). Quotes: 41. Reserve: 1.

## 4. Decision rule for results

Port predictions are recorded before sending. Every mismatch is classified before cutover:

1. **Port bug.** Fix, add the case as a golden, rerun parity and mutation.
2. **Legacy quirk we choose not to copy.** Written down in `decisions.md` with an owner's sign-off, naming the production impact, including clients that depend on it. Shadow mode must be set up to expect it.
3. **Unreachable in production.** Show it with traffic and rule-config evidence from step 4 above. No assertion without evidence.

Mismatches that change money (rounding, total, cap, exemption, drop of lines) block cutover until resolved. Error-shape mismatches need a client-impact check. Any decision confirmed by this round has its design-doc source replaced by the response IDs (e.g. `D12 -> r10-R12`).

## 5. Timeline against the three weeks

| When | What |
| --- | --- |
| Week 0 (now) | Section 2 steps 1-4. Materialize and dry-run all request bodies against the port. File the ticket. Start shadow mode if possible. |
| Week 1 | Round runs on the stand. |
| Week 2 | Classify mismatches. Fix, extend goldens, rerun everything. |
| Week 3 | Shadow diffs clean for at least several days of production traffic, mismatch log reviewed. Go or no-go. |

## 6. What this plan does not cover

- Performance, concurrency and PUT-during-quote visibility.
- Anything that depends on production-only data we have not seen.
- Whatever shadow traffic will not exercise (rare jurisdictions, month-end or tax-holiday behavior).
- Whether lines truly do not interact. R08 and R11 test it only partly.
