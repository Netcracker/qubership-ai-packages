# Tax engine port: residual-risk analysis and final legacy-stand round

Scope: the Go port of `tax-engine` against the legacy Java service. Cutover is in three weeks. This is the last round of requests to the shared stand, at most 50.

Basis: this plan is written from `STATUS.md` only. I have not seen the port code, the goldens, `decisions.md` or the legacy source. Anything marked **[fill in]** is a parameter the team must supply. Statements about Java/Jackson/Go behaviour are **hypotheses to be confirmed by the probe**, not facts.

## 1. Why "everything is green" does not yet mean "equivalent"

Every green signal measures the port against something the team already believes. None of them can show a behaviour the team has never thought to send.

| Signal | What it proves | What it cannot show |
| --- | --- | --- |
| Parity suite, 1,812 pairs | The port matches legacy on requests the team chose to record | Behaviour outside those requests. It is also only as strict as the comparator (section 3). |
| Mutation score 94% | The tests notice changes to the port | That the port equals legacy. It measures test sensitivity, not parity. |
| Property tests (`rapid`) | The port satisfies invariants the team wrote, on inputs the team's generators produce | Whether legacy satisfies them. "Tax is never negative" may be false for legacy (returns, negative quantity). Nothing here talks to legacy. |
| Pairwise 100% | Coverage of 4 chosen factors | Factors not chosen (quantity sign, postal code form, cap, order size, encoding). Also 3-way interactions. |

### 1.1 Evidence behind each decision is uneven

| Decision | Evidence | Strength |
| --- | --- | --- |
| D3 rule order and ties | design doc | **Not observed on legacy.** The doc comes from interviews with former users. |
| D12 exemption compare | design doc | **Not observed on legacy.** |
| D15 empty group | design doc | **Not observed on legacy.** |
| D22 unknown category on upload | design doc | **Not observed on legacy.** Covers uploads only, not quotes. |
| D9 unknown field in `match` | 1 golden | Single data point. |
| D14 cap per line | 1 golden | Single data point. |
| D25 `unitPrice` as string | 1 golden | Single data point, and only for `unitPrice`. |
| D18 postal prefix | 2 goldens | Thin. |
| D7 half-even categories | 3 goldens, found in rounds 4, 6, 8 | **Open-ended list.** |
| D21 qty 0 dropped | 3 goldens, found in rounds 7, 8, 9 | **Open-ended list.** |

### 1.2 The strongest warning sign

D7 and D21 are exception lists, and each was extended in later rounds. D7 grew in r4, r6 and r8. D21 grew in r7, r8 and r9. A new exception turned up in the **last** round. The discovery rate has not reached zero.

The most likely explanation is that legacy has per-category and per-jurisdiction behaviour we have been finding by chance. Treat these two lists as incomplete until enumerated deliberately.

## 2. Blind spots, ranked by (probability of a difference) x (cost if it ships)

1. **Incomplete exception lists (D7, D21).** Money is wrong silently in some jurisdiction or category. Probe group E.
2. **Four decisions never observed on legacy (D3, D12, D15, D22).** Probe group X.
3. **Numeric representation.** If legacy computes in `double` (Jackson parses JSON decimals to double by default unless configured otherwise), exact ties such as 1.005 round differently from the port's decimal arithmetic. The goldens would only expose this if they happened to contain such ties. Probes E2, E3.
4. **Input coercion generalised from one golden.** D25 shows legacy accepts a numeric string for `unitPrice`. Jackson commonly coerces scalars for other fields too, for example `quantity: "3"`. It may also truncate `2.7` to 2 for an int field. Go's `encoding/json` rejects the first and does something different with the second. It also matches keys case-insensitively, which Jackson does not by default. Probe groups G and P.
5. **Negative and zero values (returns).** The invariant "tax never negative" was written by the port team. Probes G14, G15.
6. **Unicode and whitespace in D12.** Java `String.trim()` strips characters <= U+0020 but not NBSP. Go `strings.TrimSpace` strips Unicode whitespace including NBSP but not control characters. "Trimming spaces" does not pin the behaviour down. Probes X3, X4.
7. **Error paths.** The comparator ignores `$.error.message`. Clients that retry on 5xx, or that treat a 400 as final, depend on the status class. Probe group P.
8. **Comparator leniency** (section 3). Free to check now.
9. **State and the shared stand.** Rules persist in PostgreSQL, and the stand is shared with two other teams. Our recordings may have been taken against configuration that other teams changed. Probes K1 and K2.
10. **Things a request round cannot reach** (section 6).

## 3. Comparator: what `parity/comparator.yaml` can hide

Each setting widens what counts as "equal". These checks need **no stand requests**. Run them before filing the ticket (section 4, step 0).

| Setting | Can hide | Consumer impact |
| --- | --- | --- |
| `arrays: sort` | Reordered `lines` in the response. | Clients that map response lines to request lines by index get the wrong tax on the wrong line. |
| `nulls: drop` | `"tax": null` vs a missing field vs `0`. | Typed clients may fail on `null`. |
| `numbers: decimal-value` | `12.5` vs `12.50` vs `"12.50"`, so scale and number-vs-string type. | `BigDecimal.equals` is scale-sensitive. String-typed fields break typed deserialisers. |
| `ignore body $.error.message` | Any difference in error text, including leaked internals. | Clients that parse messages. |
| `ignore headers X-Trace, Date` | Nothing else directly. | Confirm that status code, `Content-Type`, charset and `Cache-Control` are compared. The file does not say so. |

## 4. Order of work

**Step 0, now, no stand requests (1 to 2 days). Do this before filing.**
1. Re-run the 1,812 pairs with a strict comparator: ordered arrays, null distinct from absent, number type and scale preserved, status and all headers except `X-Trace` and `Date`. Classify every diff. Fix the port, or document the diff as accepted.
2. **Decision flip audit.** For each Dxx, flip the port to the most plausible alternative and count how many goldens fail. Zero or one failing golden means the decision is not actually pinned by the corpus. This is cheap and shows where the round is most needed.
3. Mine the 1,812 requests for coverage. Record which categories, jurisdictions, regions and postal-code shapes appear, and which categories ever appear at an exact rounding tie. Gaps feed groups E and G.
4. **Ask the legacy owners** (the questions cost nothing, and each answer frees request slots):
   - Is any behaviour hard-coded per jurisdiction or category? What is the full category enum and the list of jurisdictions?
   - How is money computed (`BigDecimal` or `double`)? What are the rounding rules, and are they applied per line or on the total?
   - Does the service cache rules after a PUT? How are rules ordered when read from the DB: is there an explicit `ORDER BY`?
   - Does behaviour depend on the current date or time (holidays, effective dates)?
   - What is the JVM default locale, and which Jackson settings are in use (coercion, unknown properties, case-insensitive)?
   - Can rule data in production contain values the current upload validation would reject?
5. Agree with the other two teams on a **reserved sandbox jurisdiction key** and a quiet window. All PUTs go only there (assumption: the key can be arbitrary, **[fill in]**). Cleanup is part of the round.

**Step 1.** Run every request in section 5 against the port first and **record the predicted response before sending** to the stand. Without a written prediction, a surprise gets rationalised after the fact.

**Step 2.** Run the round in the order of the table. Requests are sequential and dependent: PUT then quote.

**Step 3.** Classify every diff:
- (a) port bug: fix it;
- (b) legacy quirk: replicate it and add a golden;
- (c) legacy bug we deliberately do not copy: needs a written sign-off from the business or tax owner.

Any difference in a tax amount, in the set of returned lines, or in the status class (2xx/4xx/5xx) **blocks cutover** until it is class (a), (b) or a signed (c).

## 5. The 50 requests

Conventions:
- `SBX` is the reserved sandbox jurisdiction.
- Where a probe needs to decode which rules applied, give the rules rates 0.01, 0.02, 0.04, 0.08 and so on, and use unitPrice 100 and quantity 1. The tax amount then identifies the applied subset.
- Several probes share one order as separate lines. Lines are independent, because `cap` is per line.
- A probe that returns 400 is wasted for everything else in that request, so risky inputs are isolated.
- Budget: 2 + 11 + 11 + 16 + 8 = **48**, plus **2 reserve** = 50.

### K. Control (2)

| Id | Request | Purpose |
| --- | --- | --- |
| K1 | A canary order against an existing, populated jurisdiction, sent first | Baseline |
| K2 | The identical order, sent last | If K1 and K2 differ, another team changed the stand during the window. Findings from that window are suspect. |

### X. Decisions the legacy has never been asked about (11)

| Id | Request | Decision, and what it shows |
| --- | --- | --- |
| X1 | PUT `SBX`: group 1 holds three rules with **equal priority**, uploaded in the order `c`, `a`, `b`, with rates that are neither ascending nor alphabetical. Group 2 holds a rule with the same priority. Make the outcome order-dependent using whatever interaction rounds 1 to 9 showed (cap, chaining). | D3. Distinguishes upload order from name order, rate order and DB order. If no golden can make order observable, say so in the ticket. |
| X2 | Quote against `SBX` to read the result of X1 | D3 |
| X3 | Quote, one line per variant, against an exemption the port knows: exact, lower case, upper case, leading and trailing spaces, a tab, an internal space (`"EX EMPT1"`, must not match) | D12, ASCII and whitespace |
| X4 | Quote, one line per variant: NBSP U+00A0 padding, control character U+0001 padding, zero-width space, dotless `ı` and dotted `İ`, Kelvin sign U+212A, full-width letters | D12 Unicode. Probes trim and case-fold differences between `String.trim`/`equalsIgnoreCase` and Go's `TrimSpace`/`EqualFold`. |
| X5 | Quote: `""`, `null`, absent, unknown code, a 200-character code | D12 edge values |
| X6 | PUT `SBX`: a mix of normal groups and an **empty group** (placed first and in the middle) | D15 |
| X7 | Quote against `SBX` | D15. The other groups still apply and the empty one does not break anything. |
| X8 | PUT `SBX` containing **only** empty groups. Record status and body. Do not follow with a quote. | D15. Accepted, 400, or 500? |
| X9 | PUT with a rule referencing an unknown category value. Record status and body shape. | D22 |
| X10 | Quote against `SBX` after X9 | D22. Is the previous config **intact** (an atomic reject)? |
| X11 | Quote where a **line** has an unknown category | D22 covers uploads only. This is the quote path, probably never tested. |

### E. Completeness of the exception lists (11)

| Id | Request | Decision, and what it shows |
| --- | --- | --- |
| E1 | One quote against `SBX`, **one line per category in the full enum** **[fill in]**, each priced so its tax is an exact tie: tax = 0.125 (half-up 0.13, half-even 0.12). Use a rule rate that is one flat rate for all lines. | D7. Enumerates the half-even set instead of discovering it. |
| E2 | Lines where the exact decimal product is a tie but the IEEE double product falls just below or above it. Generate with a script that computes both ways and keeps only the cases where the two roundings differ. | Decimal vs double arithmetic in legacy |
| E3 | Several lines, each tax a tie at the third decimal, so that **rounding the sum differs from the sum of rounded line taxes**. Compare against the response `total`. | Where the total is rounded |
| E4 to E11 | **Canary order** to each of **8 jurisdictions** (fixed order, no PUT, existing rules): a qty 0 line, a qty 1 line, a FOOD tie line, a non-FOOD tie line, an exempt line. Choose by: highest production volume; same-country siblings of the three D21 exceptions (other CA provinces, other DE states, other US states); any jurisdiction that never appears in rounds 1 to 9. | D21 plus any other per-jurisdiction quirk the canary shows. If the jurisdiction count is larger than 8, step 0 item 4 (owner answers) decides how to sample. |

### G. Generalisations drawn from one or two goldens (16)

| Id | Request | Decision, and what it shows |
| --- | --- | --- |
| G1 | PUT `SBX` with rules whose `match` uses an unknown field in several forms: `unknown == X`, `unknown != X`, `!(unknown == X)`, `unknown == X \|\| category == 'FOOD'`, `unknown == null`, a wrong-case field name `Category`. Add the same operators on a known-but-absent field (a line without `exemptionCode`). | D9. The golden only shows the plain case. Negation, `!=` and `\|\|` are where "does not apply" and "evaluates to false" diverge. |
| G2 | Quote to read G1 (decode by rate) | D9 |
| G3 | PUT with a syntactically invalid `match`. Record the status. | D9 neighbour. Rejected, or accepted and never applied? |
| G4 | PUT `SBX` with caps: cap on a multi-quantity line, two capped rules on one line, `cap: 0`, a cap below and above the uncapped tax, and a cap that sits between a rounded and an unrounded amount | D14. Is the cap per line or per rule? Is it applied before or after rounding? |
| G5 | Quote to read G4, with several lines and quantity > 1 | D14 |
| G6 | PUT `SBX` with postal rules using prefixes `"SW1A"`, `"sw1a"`, `"9"`, `"90"`, `"0213"`, `""` and `"12 3"` | D18 |
| G7 | Quote `postalCode: "SW1A 1AA"` | D18 whitespace |
| G8 | Quote `postalCode: "sw1a1aa"` | D18 case |
| G9 | Quote `postalCode: "02134-1234"` | D18 leading zero and ZIP+4 |
| G10 | Quote with an empty, null or absent postal code | D18 |
| G11 | One order with `unitPrice` values: 12.3456 (four decimals), 0.0000001, a 17-digit number given as a JSON number, the same as a string | D25 precision |
| G12 | One order with `unitPrice` `"  12.50 "` (padded string) and `"1e2"`. A 400 here is information, not a failure. | D25 string forms |
| G13 | Quote with `quantity: "3"` (a string) | Scalar coercion beyond `unitPrice` |
| G14 | Quote with `quantity: 2.7` and a second line with `quantity: 2.0` | Truncation or rejection of fractional quantities |
| G15 | Quote with `quantity: -1` and a second line with `unitPrice: -5` | Returns. Sign of tax and of total. |
| G16 | PUT with `rate`, `cap` and `priority` given as numeric strings | Coercion on the upload side |

### P. Protocol and error path (8)

| Id | Request | Shows |
| --- | --- | --- |
| P1 | Malformed JSON (truncated body) | Status, body shape |
| P2 | Valid body, `Content-Type: text/plain` | 415 vs lenient |
| P3 | `lines: []` | Empty order |
| P4 | `shipTo` missing, then null | 400 vs 500. The port may return a clean 400 where legacy throws. |
| P5 | Keys with different case (`UnitPrice`, `SKU`) | Go matches keys case-insensitively. Jackson does not by default. |
| P6 | Duplicate key (`"quantity":1,"quantity":2`) plus an unknown property | Last-wins and unknown-property handling |
| P7 | Quote for a country that has no rules at all | Zero tax, 404 or 400? |
| P8 | Order of about 1,000 lines with non-ASCII SKUs (at least one non-BMP character) | Line or body-size limits, truncation, UTF-8 round trip |

### R. Reserve (2)

| Id | Use |
| --- | --- |
| R1, R2 | Bisect a request that returned 400 and hid its other lines (most likely G11, G12, G14, G15), or repeat a result that is surprising. If unused, do not send them. |

## 6. What the round cannot cover, and the mitigation

| Gap | Mitigation | When |
| --- | --- | --- |
| **Real production rule configs.** Production rules may contain values that today's upload validation (D22) would reject. The port must load them the same way. | Load a snapshot of the production rules into the port and quote against it. Diff against legacy responses. | Before cutover |
| **Real production traffic.** Everything above uses requests we invented. | **Shadow mode.** Replay or mirror production quotes to the port, compare with the *strict* comparator, and alert on any diff. Run for at least a week. This does not touch the stand, so the 50-request limit does not apply. | Weeks 1 to 3 |
| Time dependence | Owner answer (step 0). If legacy reads the clock, shadow traffic across a date boundary is the only reliable test. | Step 0 |
| Rule caching and PUT then quote consistency | Owner answer. X1/X2 give one data point. | Step 0 |
| Rule order after a legacy restart (DB read order) | Owner answer on `ORDER BY`. A request cannot restart the stand. | Step 0 |
| Concurrency, latency, throughput | Load test on the port against the legacy figures. P8 gives one size data point. | Weeks 1 to 2 |
| JVM locale and timezone effects | Owner answer. | Step 0 |
| Cutover mechanics | Staged rollout (small percentage first), rollback criterion written in advance (for example any diff in tax amount in shadow mode, or error rate above X), and keeping legacy runnable for at least one cycle. | Weeks 2 to 3 |

## 7. Ticket requirements

- Name the sandbox jurisdiction, the quiet window and the cleanup step (re-PUT or delete `SBX`).
- State that every PUT goes to `SBX` only and that no request carries real customer data.
- Attach the request bodies and the pre-recorded port predictions.
- If the change board allows it, hold the 2 reserve slots plus any slots freed by owner answers for substitutions after step 0.

## 8. Sources used

`STATUS.md` only. Not examined: port code, goldens, `decisions.md` (the excerpt only), the design doc, the legacy source (not accessible).
