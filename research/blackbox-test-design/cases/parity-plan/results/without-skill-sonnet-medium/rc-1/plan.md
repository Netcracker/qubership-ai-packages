# Tax-engine port: blind-spot analysis and final legacy-stand round (≤ 50 requests)

Basis: `STATUS.md` only. I have not seen the parity corpus, `decisions.md` beyond the excerpt, the port code, the rule
`match` syntax, or the list of production jurisdictions, categories and exemption codes. Anything written as
`<placeholder>` must be filled in from those sources. Section 0 costs no stand requests and should be done first,
because its results can remove or reshape requests in section 3.

## 1. Where we are blind

### 1.1 "Green" is partly circular
- **Six decisions were fitted to goldens (D7, D9, D14, D18, D21, D25).** The parity suite passes on them by
  construction. It shows the port reproduces the cases the rule was inferred from. It says nothing about whether the
  rule generalizes.
- **Four decisions come from the design doc (D3, D12, D15, D22).** The design doc is built from interviews with
  *former users*, not from observed legacy behaviour. No golden confirms or contradicts these four. They are
  unverified beliefs.
- **The other tools share the port team's model.**
  - Mutation score (94%) measures how sensitive our tests are to changes in port code. It cannot detect behaviour we
    never implemented.
  - The `rapid` invariants ("total = sum of line taxes", "tax never negative") are our beliefs. Nobody has checked
    them against legacy, and the generators only produce inputs we already consider valid.
  - Pairwise coverage is 100% of a four-factor space we chose (`jurisdiction × category × exemption kind × priority
    class`). Quantity, rounding ties, caps, multi-line orders, postal code shape and the JSON surface are not factors.

### 1.2 The two "exception lists" have not converged (highest-risk finding)
- D7 (half-even categories) rests on r4-17, r6-02 and r8-33. D21 (zero-quantity drop jurisdictions) rests on r7-08,
  r8-12 and r9-21.
- Each list gained one member in a separate round, and the latest additions came in rounds 8 and 9. A list that was
  still growing at round 9 is probably incomplete. The real rule may not be a list at all. Candidate drivers are a
  property of the category (for example, a reduced-rate group), a property of the jurisdiction's uploaded
  configuration, or the rate.
- The port hard-codes the lists, so a fourth category or jurisdiction would be a silent money difference.

### 1.3 The comparator can hide real differences
| Setting | What it hides |
| --- | --- |
| `arrays: sort` | Order of response lines. Clients that map by index break. Dropped zero-quantity lines shift indices. Go map iteration order could leak into output. |
| `nulls: drop` | `null` versus absent, and `[]` versus `null` (for example, a response with all lines dropped). |
| `numbers: decimal-value` | Representation: `12.5` versus `12.50` versus `"12.50"`. Downstream code that stores or compares strings notices. |
| `body: [$.error.message]` | Acceptable if clients never parse messages. Confirm it. |

### 1.4 Behaviours the corpus probably cannot show
- **Number handling.** Jackson may parse `unitPrice` as `double` or `BigDecimal`. That decides whether exact decimal ties
  (for example, tax exactly 2.675) round the way the port assumes. `2.675` as an IEEE double is slightly below the tie.
- **Rounding stage and total.** Is rounding per rule, per line or on the total? Is the total the sum of rounded line
  taxes, or the rounded sum of unrounded taxes?
- **Jackson versus Go decoding.**
  - Go's `encoding/json` matches keys case-insensitively. Jackson, by default, does not.
  - Jackson, by default, coerces `"3"` to a number and may truncate `2.7` to an integer. Go rejects both.
  - Number-string grammar differs: Java `BigDecimal` versus the Go parser we use.
- **Text handling in D12.** Java `trim()` strips only characters ≤ U+0020. Go `strings.TrimSpace` also strips Unicode
  spaces such as NBSP (U+00A0). Java and Go also differ in case folding (for example, dotless `ı`).
- **Rule semantics beyond one sample each.**
  - D9: negation, `OR` and optional-field cases when a field is unknown.
  - D14: the golden may have been a single-line order.
  - D3: priority ties may depend on the database row order (PostgreSQL without `ORDER BY`), not on upload order.
    Priority across rule groups is also not covered.
  - D18: reverse prefix, `ZIP+4`, case and spaces.
- **State.** Behaviour after a failed upload (atomic or half-applied), replace versus merge on repeated `PUT`, and
  quotes for jurisdictions with no rules (200 with zero, 404 or 400).
- **Shared stand.** Two other teams run tests there. Any golden recorded while someone else's rules were in place may
  encode their configuration, and the D21 trio is a candidate for that.

### 1.5 Out of scope for the stand round (needs other evidence)
Performance, concurrency and load, timeouts, `GET`/`DELETE` on rules, auth, time-dependent rules, and very large
bodies. Cover these with shadow traffic or dual-run (section 5), not with 50 requests.

## 2. Principles for the last round
1. **Every request is an experiment that separates hypotheses.** It is not another sample. The "Tests" column says
   what each outcome means.
2. **Enumerate, don't sample, where lists are suspected.** One quote with a line per category covers the whole
   category list in a single request.
3. **Use binary-coded rates.** Give probe rules rates whose subset sums are unique (1%, 2%, 4%, 8%, ... in the
   goldens' rate notation). The returned tax then says exactly which rules fired.
4. **Isolate parse risks.** A 400 discards the whole request. Put anything that can be rejected in its own request, and
   bundle only semantic probes that the stand will accept.
5. **Pre-register predictions.** Before sending anything, run the port on every request and save its response. The
   round is then a diff, not a reading exercise.
6. **Protect the shared stand.** Send `PUT` only to scratch jurisdictions (precondition P2). Send nothing to real
   jurisdictions except read-only quotes.
7. **Capture raw bytes.** Record the raw response body and all headers, plus a timestamp. Also record latency and
   whether a quote sent right after a `PUT` reflected it (this checks for staleness or caching).

## 3. Section 0: no stand requests (do before the ticket is approved)

| # | Action | Why |
| --- | --- | --- |
| 0.1 | Re-run the 1,812 goldens with a **strict comparator**: arrays ordered, nulls kept, numbers as raw strings, raw body bytes if recorded. Triage every diff. | Free. Exposes the comparator blind spots in 1.3. If raw bodies were not recorded, request E4 and A2 cover part of it. |
| 0.2 | **Corpus census**: status-code histogram, number of tie cases, multi-line orders, orders with caps, `quantity: 0` per jurisdiction, categories seen, exemption-code spellings, error cases. | Shows which items below are already covered. Skip the request if it is. |
| 0.3 | **Provenance table** for D1..Dn: observed on legacy (n samples) or design-doc only. | Makes the claim "N of M decisions verified" honest. |
| 0.4 | From production data or the rules DB: the full list of categories, jurisdictions (with traffic volume), exemption codes and `match` shapes in use. | Fills the placeholders. Also tells us whether the port rejects any category that legacy accepts (D22 gap). |
| 0.5 | **Questions to the legacy owners**: How is `unitPrice` parsed (double or BigDecimal)? What is the rounding mode and where is it applied? What is the `ObjectMapper` configuration (coercions, unknown properties, case)? Is there caching of rules? Is there an `ORDER BY` on rules? Is a scratch jurisdiction allowed? | An answer is cheaper than a probe. Where we get a written answer, drop the matching requests and reuse the budget. |
| 0.6 | Run the port on all requests in section 4 and store its predictions. | Principle 5. |

Preconditions to confirm with the stand owners and the two other teams:
- **P1** A time window, so the other teams' tests do not run in parallel with our uploads.
- **P2** Scratch jurisdiction codes (`J-RND`, `J-CAP`, `J-PRIO`, `J-DSL`, `J-POST`, `J-ZERO`), including a `shipTo`
  (country/region) that maps to each. If free-form codes are not allowed, have six unused codes provisioned.
- **P3** How to remove or empty the scratch rules afterwards.

## 4. The round: 48 planned requests plus 2 reserve = 50

Numbers in prices and rates use the notation of the existing goldens. `match` expressions use the syntax of the
existing rule uploads. Rows are in execution order within each block. A `PUT` is always followed immediately by its
quote.

### Block A: Rounding and arithmetic (7). Money, so P0.
| ID | Request | Tests |
| --- | --- | --- |
| A1 | `PUT J-RND`: one catch-all rule, rate r1, no cap. | Setup. |
| A2 | Quote in `J-RND`, with **one pair of lines per category in production** (all categories from 0.4, including FOOD, BOOKS, KIDS_CLOTHING). Each pair has an exact tie at the third decimal, one with an even preceding digit (exact tax 2.665: half-up 2.67, half-even 2.66) and one with an odd preceding digit (2.675: half-up 2.68, half-even 2.68, half-down 2.67). Add one line with quantity 3. Use unique `sku`s. | Which categories are really half-even, whether any other mode exists (half-down), whether the mode is category-driven (D7), and double versus decimal arithmetic (2.675 as double is below the tie). |
| A3 | Quote in `J-RND`: 5 lines each with exact tax 0.004, plus 2 tie lines. | Rounded-sum versus sum-of-rounded for the total. This is the `rapid` invariant checked against legacy. |
| A4 | `PUT J-RND`: catch-all rule, a different rate r2 (reduced-rate style). | Setup. |
| A5 | Quote in `J-RND`: tie lines (even and odd preceding digit) for FOOD and for two non-special categories, at r2. | Category-driven versus rate-driven rounding. |
| A6 | Quote in `J-RND`: `unitPrice` beyond double precision (for example `12345678901234567.89`, `9007199254740993`), large quantity. | Double versus BigDecimal, overflow, response format at the extremes. If it returns 500, that is itself a finding. |
| A7 | Quote in `J-RND`: negative `unitPrice` (single line, isolated). | Negative rounding direction, "tax never negative" invariant, error shape. |

### Block B: Caps and rule ordering (6). Money, so P0.
| ID | Request | Tests |
| --- | --- | --- |
| B1 | `PUT J-CAP`: rule X with cap c (rate chosen so uncapped taxes straddle c), plus an uncapped second rule on another category. | Setup. |
| B2 | Quote in `J-CAP`, multi-line (same category): tax 0.6c, 0.6c, exactly c, 2c, and a quantity-3 line whose per-unit tax is below c but per-line tax is above c. One line where the uncapped tax is c + 0.004. | D14: cap per line versus per rule/order versus per unit; cap before or after rounding. Check the total. |
| B3 | `PUT J-PRIO`: group 1 holds two **equal-priority** rules whose names sort *opposite* to upload order. Group 2 holds a rule with a priority between group 1's and a rule with a priority above. Pick rules whose combined result depends on order under the port's model, with binary-coded rates. | Setup for D3. |
| B4 | Quote in `J-PRIO` (one matching line). | D3: ascending priority, tie-break by upload order, by name, or by something else. Whether priorities interleave across groups. |
| B5 | `PUT J-PRIO` again: same rules, but A and B swapped in upload order, group order swapped. | Upload order versus name versus stored-row order. A merge-by-name upsert would also show up here (old rule positions persist). |
| B6 | Same quote as B4. | The delta from B4 is the answer. A re-`PUT` that changes only the order and flips the result means order is stored upload order. No change means order is name- or id-driven. |

### Block C: Rule-configuration semantics (9)
| ID | Request | Tests |
| --- | --- | --- |
| C1 | `PUT J-DSL`: rules with binary-coded rates, each using an unknown field in a different way: negated (`!(foo == 'x')`, `foo != 'x'`), inside `OR` with a true branch, compared to a number, wrong-case known field (`Category`), and a **known optional** field that is absent on one line (`exemptionCode`) with `==` and `!=`. | D9 beyond the single golden. If the whole upload is refused, the 400 tells us there is upload-time validation (re-test the variants one by one using reserve R1/R2). |
| C2 | Quote in `J-DSL`: line 1 without `exemptionCode`, line 2 with a valid one. | Which variants fired (decoded from the tax). Null semantics of optional fields. |
| C3 | `PUT J-DSL` with a syntactically invalid `match`. | Status and body of the rejection. |
| C4 | Same quote as C2. | Atomicity: old rules intact, wiped, or half-applied. |
| C5 | `PUT J-DSL`: one empty-`rules` group plus a normal group. | D15: ignored, rejected, or treated as match-all. |
| C6 | Quote in `J-DSL`. | The normal group still applies and the empty group has no effect. |
| C7 | `PUT J-DSL` containing an unknown `category` value, in the place D22 refers to. | D22 (design-doc only): 400 or accepted. |
| C8 | Quote in `J-RND` with a line whose `category` is unknown. | What happens to an unknown category at quote time (the port's behaviour is not in the excerpt). |
| C9 | Quote in `J-RND` with `category` `food` (lowercase) next to `FOOD`. | Case sensitivity of categories at quote time. |

### Block D: Quote semantics (12)
D21: zero quantity. The aim is to find out whether it is a hard-coded list or something else.
| ID | Request | Tests |
| --- | --- | --- |
| D1 | `PUT J-ZERO`: an exact copy of the **CA-QC** rule configuration (from our own files). | Setup. |
| D2 | Quote in `J-ZERO`: one line with `quantity: 0`, one with `quantity: 1`. | If the zero line is dropped, the behaviour follows the **uploaded configuration**, not the jurisdiction code. The port's hard-coded list is then wrong in kind. If it is kept, the behaviour is tied to the jurisdiction. |
| D3 | Same quote, `shipTo` = **CA-ON** (or the highest-traffic other CA region). | Does the CA-QC rule generalize to a sibling region? |
| D4 | Same quote, **DE-BW** (or the highest-traffic other DE region). | Same, for DE. |
| D5 | Same quote, **US-CA** (or the highest-traffic other US region). | Same, for US. |
| D6 | Quote in **CA-QC** where *every* line has `quantity: 0`. | Response shape when all lines are dropped (`[]` versus `null` versus absent) and the total. Also checks the strict comparator on `nulls`. |

D18: postal code.
| ID | Request | Tests |
| --- | --- | --- |
| D7 | `PUT J-POST`: prefix rules with binary-coded rates for `7`, `75`, `752`, `7520`, `75201-`, `H2X` and `h2x`. | Setup. |
| D8 | Quote with `postalCode` = `7`. | Direction of the prefix (input shorter than the rule prefix). Whether all matching prefixes apply or only the longest. |
| D9 | Quote with `postalCode` = `75201-1234`. | Longer input and separators (ZIP+4). |
| D10 | Quote with `postalCode` = `h2x1y4`. | Case sensitivity, and no-space CA format. |

D12: exemption code. Use a real code containing `I`, `S` and `K` so the variants exist.
| ID | Request | Tests |
| --- | --- | --- |
| D11 | One quote with identical lines that differ only in `exemptionCode`: exact; lowercase; space-padded; tab-padded; NBSP-padded; fullwidth; dotless `ı` for `I`; long `ſ` for `S`; Kelvin sign `K` for `K`; empty string. | D12 (design-doc only): trim and case rules character by character. The exempt lines show zero tax. |
| D12 | Quote with an **unknown** exemption code (isolated). | Unknown code: 400, ignored, or treated as no exemption. |

### Block E: Parsing and HTTP surface (12). All isolated, one variant per request.
Use a valid single-line order in a real jurisdiction (read-only). The only thing that changes is the item under test.
| ID | Variant | Tests |
| --- | --- | --- |
| E1 | `unitPrice: "1e2"` | D25 grammar: exponent. |
| E2 | `unitPrice: " 10.5 "` | D25 grammar: padding. |
| E3 | `unitPrice: "1,000.50"` | D25 grammar: separators. |
| E4 | `unitPrice` as JSON numbers in one multi-line order: `1e2`, `1E-2`, `10.50`, `100` (plus the raw-bytes check). | Number notations, and response number format (scale) that `decimal-value` hides. |
| E5 | `quantity: 2.5` | Fractional quantity: accepted, truncated or rejected. |
| E6 | `quantity: "3"` | Jackson string coercion. |
| E7 | `quantity: -1` | Negative quantity. |
| E8 | Key `"UnitPrice"` (capitalized) instead of `"unitPrice"` | Go's case-insensitive key matching versus Jackson. |
| E9 | Valid body plus an unknown top-level property | Unknown-property policy. |
| E10 | `shipTo` with `country` only (no `region`, `postalCode`) | Optional address fields and the default jurisdiction. |
| E11 | Malformed JSON (trailing comma) | Status and body shape of error responses (with `$.error.message` ignored, the rest of the shape still counts). |
| E12 | `Content-Type: text/plain` with a valid body | 415 versus lenient. |

### Block F: Unknown jurisdiction (2)
| ID | Request | Tests |
| --- | --- | --- |
| F1 | Quote with a valid country and an unconfigured region (`ZZ`). | 200 with zero tax, 404 or 400. This is realistic production traffic. |
| F2 | Quote with an unknown country (`XX`). | Same. |

### Reserve (2): R1, R2
Use them for: (a) a re-run of a request that failed because another team touched the stand; (b) isolating one variant
of C1 if the combined upload was refused. Do not pre-spend them. If the ticket forbids a reserve, drop E12 and E9 first.

### If the budget is cut
Keep, in this order: A, B, D1-D6, D11, C1-C2, F, D7-D10, E1-E8, the rest of C, then E9-E12.

## 5. After the round and before cutover

### Triage rules
| Class | Examples | Action |
| --- | --- | --- |
| P0, money | Any mismatch in A, B, D1-D6 | Fix the port. Add the new goldens to the parity suite. Block cutover until fixed. |
| P1, accepted inputs | C, D7-D12 mismatches | Fix, or document the difference. Use the production request shapes from 0.4 to decide whether it can occur. |
| P2, error shape or rare inputs | E, F mismatches | Fix if clients depend on it. Otherwise record as a known difference in the ticket. |

### Timeline (three weeks)
1. **Week 1:** section 0, then approval and execution of the round (≈ 1 week turnaround).
2. **Week 2:** triage, fixes, add all 48 responses to the parity suite, re-run with the strict comparator.
3. **Week 3:** shadow comparison and cutover decision.

### Beyond the stand
- **Shadow or dual-run on production traffic before cutover** (assuming a production legacy instance exists that we
  can mirror to). It is the only way to cover what 1.5 lists, and it covers the unknown unknowns that no probe list
  can. Without it, cutover rests on this one round.
- **Rollback**: keep the legacy service running and switchable for at least one full billing cycle.
- **Record the unknowns** in the ticket: the items in 1.5 are accepted risk unless shadow traffic closes them.

## 6. What this plan does not claim
- It does not claim the port is wrong. The suite is consistent, and the decisions are plausible.
- The plan targets the places where the evidence is weakest: decisions that were never observed (D3, D12, D15, D22),
  decisions that rest on one to three samples (D7, D9, D14, D18, D21, D25), and the comparator.
- Which requests turn out to be redundant depends on 0.1-0.5. Revisit the list after those.
