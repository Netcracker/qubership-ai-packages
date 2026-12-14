# tax-engine port: blind-spot analysis and final legacy-stand round (≤ 50 requests)

Written 2026-12-10 from `STATUS.md` only. I have not seen the goldens, `decisions.md`, the generators or the design doc.
Items marked **[fill in]** need a choice from someone who has them.

## 1. Bottom line

"Everything is green" tells us the port agrees with the legacy service on the 1,812 inputs we already sent. It tells us
little about inputs we haven't sent, for four reasons:

1. **The decisions were fitted to the goldens, then checked against the same goldens.** Parity is a training score, not a held-out score.
2. **The exception lists are still growing, so they are probably incomplete.**
   - D7 gained one category per round (r4 `FOOD`, r6 `BOOKS`, r8 `KIDS_CLOTHING`).
   - D21 gained one jurisdiction per round (r7 `CA-QC`, r8 `DE-BY`, r9 `US-TX`).
   - A list that grows by one each round hasn't converged. The real rule is probably an attribute (a rule class, a rate class, a config trait) that those items share. Other items with the same attribute are still wrong in the port.
3. **Four of our own safety nets share the team's model of the legacy service.**
   - Pairwise coverage is 100% of the dimensions we chose, not of the dimensions the legacy cares about.
   - Property tests check invariants we believe. "Total = sum of line taxes" and "tax is never negative" may be false in the legacy.
   - Mutation score (94%) measures how well the tests pin the port's code. It can't detect behaviour the port lacks.
   - Design-doc decisions (D3, D12, D15, D22) come from interviews, not from the legacy service.
4. **We can't make a second legacy round after this one.** Anything we find and fix in the last three weeks can only be checked against the responses from this round. So the round must be pre-registered (§5), and the ticket should ask for a small contingent follow-up (§6).

## 2. Where we could be blind, ranked by expected damage

| # | Blind spot | Why we think it exists | Cost if wrong |
| --- | --- | --- | --- |
| 1 | **D21 membership** (zero-quantity lines dropped) | 3 jurisdictions from 3 goldens, one per round. The cause is unknown. | Missing or extra lines in responses for every jurisdiction we guessed wrong. |
| 2 | **D7 membership** (half-even categories) and what it really keys on | 3 categories from 3 goldens, one per round. It may key on the rule, not the category. | Off-by-a-cent on ties, systematically, for an unlisted category. |
| 3 | **Where rounding happens** | Per unit, per line, per rule or on the total? Does the total round the unrounded sum or sum the rounded lines? Is a tie on a negative amount rounded away from zero? None of the decisions says. | Cent drift on multi-line orders. This is the likeliest place for the "total = Σ lines" property to be false. |
| 4 | **Numeric parsing** (D25) | Jackson parses to `BigDecimal` or `double` depending on the DTO. The port has an exact-decimal parser. 1 golden covers this. | Cent errors on prices with ≥ 3 decimals or ≥ 16 digits. Accepting or rejecting strings like `"1e2"`, `" 12.50"`, `"12,50"`. |
| 5 | **Jackson leniency vs Go strictness** | Jackson's defaults coerce `"2"` to int and `2.5` to int (truncating), and accept a number where a string is expected. Go's `encoding/json` rejects all three. | Clients that work today get 400 from the port. |
| 6 | **Rule-combination edge cases** (D3, D14) | D3 is design-doc only. D14 has one golden. We don't know whether "upload order" means the order in the latest payload or DB insertion order after an in-place update. We don't know how `cap` interacts with quantity, several rules or rounding. `cap: 0` may mean "no cap". | Wrong tax whenever two rules tie or a cap bites. |
| 7 | **`match` evaluation on null, absent or mistyped fields** (D9) | 1 golden, for an unknown field only. A null `exemptionCode` is far more common in real traffic. A syntax error may be caught at upload or at quote. | Rules wrongly apply or wrongly skip on most lines. |
| 8 | **Exemption and postal-code string handling** (D12, D18) | D12 is design-doc only. Java `trim()` strips characters ≤ U+0020. Go `TrimSpace` strips Unicode whitespace, including NBSP, but not control characters. Java `equalsIgnoreCase` and Go `EqualFold` differ on some non-ASCII letters. D18 has 2 goldens and says nothing about ZIP+4, case, spaces or short codes. | Exemptions silently not honoured, or honoured wrongly. |
| 9 | **Upload validation beyond D22** | Nothing tests missing `priority`, `rate` > 1 or < 0, duplicate rule names, or `food` vs `FOOD`. D15 and D22 are design-doc only. | Valid configs rejected after cutover, or invalid ones accepted. |
| 10 | **The comparator hides things clients may see** | `arrays: sort` hides line order. `nulls: drop` hides null vs absent. `decimal-value` hides `0.1` vs `0.10` and maybe string vs number. `$.error.message` is ignored. | Clients that index by position, parse error text or use strict types break. |
| 11 | **The stand is shared** | Other teams upload rules to it. Some of rounds 1 to 9 may have recorded their configs, or a legacy build that has since changed. | Goldens that don't describe the legacy service as it is. |
| 12 | **State, caching and migration** | Does PUT replace or merge? Does a quote right after a PUT see stale rules? Rule order in prod PostgreSQL must be carried into the port, or D3 breaks for configs that already exist. | Wrong tax that depends on history, not on the request. |
| 13 | **Time** | Cutover is about 2026-12-31 or 2027-01-01. If the legacy service has effective dates, a tax year or the clock in its logic, none of the goldens would show it. Requests can't test that. | Wrong rates from day one. Ask the legacy owners. |
| 14 | **Outside correctness** | Latency, limits (max lines, body size), concurrency, DB failure modes. | Not tested by any of this. Needs its own plan. |

## 3. Zero-request work, done before the round

These cost no stand requests. Items 1 to 3 shape which requests we send.

1. **Strict re-compare.** Rerun the 1,812 goldens with `arrays: keep`, `nulls: keep`, `numbers: string` and status code and `Content-Type` compared. Count and classify the diffs. Every diff is a decision for the business, not a bug fix by default.
2. **Decision sensitivity.** Flip each of D3, D7, D9, D12, D14, D15, D18, D21, D22 and D25 in the port, one at a time, and count the goldens that fail. 0 failing, or only the motivating goldens, means the decision is unproven. Use the result to adjust the request counts in §4.
3. **Find what D21 and D7 share.**
   - Diff the uploaded rule configs for `CA-QC`, `DE-BY` and `US-TX` against the other jurisdictions.
   - Do the same for `FOOD`, `BOOKS` and `KIDS_CLOTHING` against the other categories, looking at rate class, rule name, group, priority and cap.
   - Whatever they share names the real rule and picks the §4 B-group jurisdictions.
4. **Real traffic and real configs, if we can get them.**
   - Ask the legacy owners for an export of production rule uploads, with their stored order.
   - Replay them into the port to check they are accepted (D9, D15, D22) and that tie order survives migration.
   - Mine prod logs for the shape of real requests: coerced types, odd postal codes, exemption-code spellings, zero quantities, the jurisdictions and categories actually used. Drop any D-group request that nobody sends.
5. **Shadow run.** If prod traffic can be mirrored, run the port in shadow for at least a week before cutover and diff its responses against the legacy ones with the strict comparator. It is the best protection against anything this plan misses, and it doesn't touch the stand.
6. **Ask the legacy owners** whether the service uses dates or the clock anywhere (item 13 in §2). Ask for the DTO field types (`BigDecimal` or `double`) and the `trim()` and `equalsIgnoreCase` calls, as a cheap pre-check of items 4, 5 and 8.

## 4. The last round: 50 requests

**Principles.** Each request is built to tell two or more hypotheses apart, not to add another typical case.
Where one bad value would make the whole order fail with 400, it gets its own request. Otherwise several probes share one order.
Every PUT counts against the 50.

**Assumptions to check.** Quotes use `shipTo` as country plus region to select the jurisdiction. We can make a scratch jurisdiction (below called `ZZ-PLAN`) for our own uploads. If we can't, we need an arrangement with the other two teams before any PUT. We never PUT to a real jurisdiction.

| Group | Req | What we send | What it tells us |
| --- | --- | --- | --- |
| **A. Drift check (2)** | A1 | Replay one r1 golden request unchanged. | Compare the raw response with the stored one. |
| | A2 | Replay `r9-21` unchanged. | If either differs, the stand or its data has changed since the goldens were recorded. Stop and re-investigate before reading any later result. |
| **B. D21 zero quantity (8)** | B1–B6 | In 6 jurisdictions **not** in {`CA-QC`, `DE-BY`, `US-TX`}, send one order with a qty 0 line and a qty 1 line. **[fill in]** pick them using §3 item 3: some that share the traits of the three known ones, some in the same countries (other CA provinces, other DE states, other US states), and some that don't. | Is the line kept or dropped? Whether the exception list is bigger than three. |
| | B7 | `US-TX`: an order whose lines are all qty 0. | What the response is when every line is dropped: `[]`, 400 or total 0. |
| | B8 | A jurisdiction that keeps zero lines: the same order. | Whether the port's output has the same shape when nothing is dropped. |
| **C. Rounding (6)** | C1 | In `ZZ-PLAN` with one flat 10% catch-all rule: one line per category seen in the goldens, each `unitPrice 0.25`, qty 1 (tax 0.025, a tie with an even digit before it). | Half-up gives 0.03, half-even gives 0.02. Shows the full half-even set under one identical rule, so category is separated from rule. |
| | C2 | The same order in a second jurisdiction whose existing rules differ, if one is available. | Whether half-even follows category or follows the rule. |
| | C3 | One line: qty 3, `unitPrice 0.15`, rate 10%. | Per-line rounding gives 0.045 → 0.04 (even) or 0.05. Per-unit gives 0.015 → 0.02, ×3 = 0.06. Which one is it? |
| | C4 | Two rules of 15% matching `unitPrice 0.10`. | Each rule is rounded and then summed, or the sum is rounded. |
| | C5 | Three lines whose tax is 0.004 each. | Total = 0.01 (round the sum) or 0.00 (sum the rounded lines). This challenges the property test directly. |
| | C6 | One line with a negative `unitPrice` that ties, e.g. -0.25. | Rejected, or rounded away from zero or toward +∞. |
| **D. Parsing and coercion (8)** | D1 | One order of valid numeric lines: `unitPrice` as JSON numbers `19.995`, `1e2`, `12345678901234567.89`, `0.1`. | Exact decimal or `double`. |
| | D2 | `unitPrice: "1e2"` (string). | Are exponent strings accepted? |
| | D3 | `unitPrice: " 12.50"` (string with a leading space). | Whitespace trimming. |
| | D4 | `unitPrice: "12,50"`. | Locale commas. |
| | D5 | `postalCode` as a JSON number, e.g. `2115`. | Jackson accepts it. |
| | D6 | `quantity: "2"`. | String coerced to int. |
| | D7 | `quantity: 2.5`. | Truncated to 2, rejected, or kept. |
| | D8 | `quantity: -1`. | Is a negative quantity a refund or a 400? |

D5–D7 are droppable if §3 item 4 shows no client sends them. Move the freed requests to the reserve.

| Group | Req | What we send | What it tells us |
| --- | --- | --- | --- |
| **E. Rule semantics and upload (17)** | E1 | PUT to `ZZ-PLAN`: rules **B** then **A** with equal priority, built so the order changes the result in the port; a rule with a `cap` and one with `cap: 0`; rules matching on `exemptionCode` (null and absent cases) and on an unknown field; a prefix rule on `postalCode` for D18; **and an empty rule group** (D15). | Whether D15 is accepted. If this PUT is rejected, send the reduced PUT from the reserve. |
| | E2 | Quote hitting the tie pair. | D3 against the first upload order. |
| | E3 | PUT v2: the same rule names in the reverse order. | |
| | E4 | The same quote, right after E3. | Order from the latest payload or from DB insertion order. Also shows cache staleness and PUT replace vs merge. |
| | E5 | One order with lines for per-line, per-unit and per-order cap hypotheses (a qty 5 line, a qty 1 line) and the `cap: 0` rule. | The meaning of `cap`, and `cap: 0`. |
| | E6 | One order with lines: `exemptionCode` absent against an `==` rule and against a `!=` rule, a rule on an unknown field, and a field name in the wrong case. | D9 for null and absent; the `!=` case is the dangerous one. |
| | E7 | Exemption variants of one valid code: ` ex1 `, `EX1`, `eX1`, `ex1\t`. | D12 for ASCII. |
| | E8 | `EX1` + U+00A0 (NBSP), U+0001 + `EX1`, one code with `K` (Kelvin sign U+212A), one with `ı` (dotless i). | Java `trim()` vs Go `TrimSpace`; `equalsIgnoreCase` vs `EqualFold`. |
| | E9 | `postalCode: "12345-6789"` against prefix rule `1234`. | D18 and ZIP+4. |
| | E10 | `postalCode: "k1a 0b1"` against prefix rule `K1A`. | Case-insensitive or not; whether spaces are stripped. |
| | E11 | `postalCode: ""` (empty). | Whether it matches an empty prefix. |
| | E12 | `postalCode` shorter than the prefix, e.g. `"12"` against `1234`. | A prefix check applied in the wrong direction. |
| | E13 | PUT with a syntax error in a `match` expression. | Rejected at upload (400) or accepted and failing at quote. |
| | E14 | PUT with `rate: 1.5`. | Is the rate bounded? |
| | E15 | PUT with `rate: -0.1`. | |
| | E16 | PUT with a rule missing `priority`. | Default value, or 400. |
| | E17 | PUT with a `category` value in lower case (`food`). | D22: is the match case-sensitive, and is lowercase "unknown"? |
| **F. Contract surface (5)** | F1 | Malformed JSON body. | Status code and `error.code` (error text is ignored by the comparator). |
| | F2 | `lines: []`. | Empty order. |
| | F3 | `shipTo` with a country and region that have no rules. | 0 tax, 404 or 400. |
| | F4 | `Content-Type: text/plain` with a valid body. | 415 or lenient parse. |
| | F5 | A line without `unitPrice`, and then one with `unitPrice: null` if it is a 400 (otherwise pack). | Required-field behaviour. |
| **Reserve (4)** | R1–R4 | Spend inside the round on whatever the first results show: bisecting a 400 that hid a probe, re-sending E1 reduced, or adding the next jurisdiction to B. | Unspent requests are not used. |

Total: 2 + 8 + 6 + 8 + 17 + 5 = 46, plus 4 reserve = 50.

Left out for budget, as the first candidates if the §3 work frees requests: duplicate rule names, duplicate JSON keys, very large orders (they also load a shared stand), Unicode `sku`.

## 5. How to run it

1. **Predict first.** Before any request goes out, run each one against the port and commit the request and the port's response (and for the multi-hypothesis requests, the response that each alternative would give). Predictions are written down, so we can't bend them after the fact.
2. **Send in the order A, then B to F.** Stop at A if the drift check fails.
3. **Isolate and clean up.** PUT only to `ZZ-PLAN`. Delete or neutralise it after the round. Tell the other two teams the window.
4. **Record everything.** Raw status, headers and body, with a timestamp. Compare the raw response, then with the current comparator, then with the strict one from §3.
5. **Add every response to the golden set** (as round 10), with the hypothesis it settled.

## 6. After the round: what a result means

- **All 46 + reserve match the port's predictions.** Residual risk is the unseen rest of §2 (items 12 to 14). Go to cutover with the shadow run and a rollback switch.
- **A mismatch.** Classify it:
  - *Port bug*: fix it, add the response as a golden and add a test.
  - *Legacy quirk we choose not to copy*: write it in `decisions.md` with a named owner who signs it off.
  - *Unexplained*: stop and ask the legacy owners before cutover.
- **A mismatch on money (rounding, cap, tie order, dropped lines) is a cutover blocker.** A mismatch on error shape only blocks cutover if a client depends on it.
- **No further stand round.** The fixes can be checked only against round-10 responses. So the ticket should ask now for a contingent second round of at most 10 requests, usable only if round 10 finds a port bug, to confirm the fix. Without it, a fix goes out unverified.

## 7. Open items before filing

- [ ] Pick the 6 jurisdictions for B1 to B6, and the second jurisdiction for C2 (§3 item 3).
- [ ] Confirm `ZZ-PLAN` can be created, or agree another way with the two other teams.
- [ ] Confirm the jurisdiction code is built as country plus region from `shipTo`.
- [ ] Write the exact `match` syntax and rule bodies for E1 from the port's tests (I have not seen the grammar).
- [ ] Ask the legacy owners the §3 item 6 questions.
- [ ] Decide whether the ticket can allow requests chosen during the round (the 4 reserve requests, E1 reduced).
