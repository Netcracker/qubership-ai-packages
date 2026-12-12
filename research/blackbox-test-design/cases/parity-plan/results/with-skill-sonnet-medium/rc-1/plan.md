# tax-engine port: where we are blind, and the last round of legacy requests

Change ticket attachment. Basis: `STATUS.md` only. I have not seen the goldens, `decisions.md` in full, the
`match` grammar, the response schema or the port code. Payloads below are therefore specified by what varies and what
each answer separates. Concrete JSON is filled in from the parity fixtures before the round (step 0.4).

Assumed goal: **parity** (the port reproduces legacy, quirks included). If the team wants "intended behavior" for some
decisions (D15, D22 are candidates), say so in the ticket; the probes stay the same but the verdicts change.

## 1. Summary

The green suite is real evidence, but every measure in it takes its dimensions from our own model:

| Measure | Why it can't see what we're afraid of |
| --- | --- |
| 1,812 parity pairs | Written by us, in our vocabulary (our jurisdictions, categories, rule shapes). The comparator also erases information (see 2.2). |
| Mutation score 94% | Mutants are alternatives we listed. A legacy rule we never thought of has no mutant. |
| Pairwise coverage 100% | Factors are `jurisdiction × category × exemption kind × priority class`, all computed by the model. Rule order, line position, spelling of values and rule expression shape are not factors. |
| Property tests | Invariants are true in the model ("tax never negative", "total = sum of line taxes"). If legacy has refunds or a separately rounded total, the generator never goes there. |

Strongest signal, from `STATUS.md` itself: **both exception lists are still growing.**

- D7 (half-even categories) got a new member in rounds 4, 6 and 8.
- D21 (zero-quantity jurisdictions) got a new member in rounds 7, 8 and 9.

The six goldens behind D7 and D21 were all *new members of a list*, not flipped values. A list that gets a member every one
or two rounds almost certainly has more members, or is a footprint of one mechanism (a rule about *when* or *what
form*) that we have been patching by name. Round 10 would very probably have added a fourth jurisdiction.

## 2. Where we could be blind, ranked

Labels: **observed** = a recorded answer shows it; **inferred** = follows from `STATUS.md` under a stated
assumption; **hypothesis** = a live alternative no answer has separated.

### 2.1 Decisions by what pins them

| Id | Pinned by | Strength | Live alternatives (all hypotheses) |
| --- | --- | --- | --- |
| D21 | 3 goldens, one per round | list still growing | by jurisdiction code (more members); by the jurisdiction's configured rules; by region-level jurisdictions in general; by "line tax or base is zero" rather than quantity zero; by line fields besides quantity |
| D7 | 3 goldens, one per round | list still growing | more categories; mode depends on jurisdiction or rule, not category; rounding per rule vs per line vs on total; legacy using `double`, not decimals (ties then fall differently) |
| D3 | design doc (interviews) | **guess** | upload order; sort by name; reverse; DB row order (can change after re-upload); group order first |
| D12 | design doc (interviews) | **guess** | exact match; ASCII fold only; `toLowerCase()` with default locale; `trim()` (strips up to U+0020) vs `strip()` (Unicode); NBSP not trimmed |
| D15 | design doc | **guess** | ignored; 400; accepted but breaks quote; replace vs merge on PUT is also undecided |
| D22 | design doc | **guess**, and incomplete | The decision covers *uploads* only. What a *quote* does with an unknown or differently-cased category is not in the list. |
| D14 | 1 golden (r3-40) | weak | per line (model); per unit; per order; per rule vs across rules; cap on tax vs cap on base |
| D9 | 1 golden (r5-11) | weak | "unknown field" may really be "any evaluation error is swallowed"; `!=`/`!` over an unknown field; short-circuit `||` |
| D18 | 2 goldens | weak | prefix; also case-insensitive?; whitespace in `H2X 1Y4`; glob or regex; empty prefix |
| D25 | 1 golden, round 1 | weak, oldest | other numeric spellings; `double` parsing; whitespace, `+`, leading zeros, exponent |

### 2.2 The comparator hides things (offline, zero requests)

`parity/comparator.yaml` normalizes, so these differences cannot appear in a green run:

- `arrays: sort`: **order of line items and of any rule/tax breakdown in the response is unpinned.** A consumer that reads lines by index breaks silently.
- `nulls: drop`: `"x": null` and a missing `x` are the same. Jackson-based legacy and Go `encoding/json` differ here by default.
- `numbers: decimal-value`: `10`, `10.0`, `10.00` and (depending on the implementation) `"10.00"` are the same. The consumers' view of scale and of JSON number vs string is unpinned.
- `ignore $.error.message`: the message usually names the rule or field that fired. We pin only the status, not the *reason*. Two different failures with the same status look identical.

### 2.3 The platform is a source of standing hypotheses (JVM, Spring Boot, Jackson, PostgreSQL)

| Handling point in the port | Idiom alternative to treat as a hypothesis |
| --- | --- |
| `exemptionCode` trim and compare (D12) | `trim()` vs `strip()`; `equalsIgnoreCase` vs locale `toLowerCase()` |
| `unitPrice` as number or string (D25) | Jackson into `BigDecimal` vs `double`; whitespace, `+`, `.5`, `1e1` accepted or 400 |
| ties in rounding (D7) | `BigDecimal` with `HALF_UP`/`HALF_EVEN` vs `double` multiplication |
| equal-priority order (D3) | `List.sort` is stable; a `HashMap`/`Set` or a DB read without `ORDER BY` is not |
| rule `name` | map keyed by name keeps first or last; list keeps both; DB unique constraint gives a late 500 |
| unknown JSON properties, `null` vs absent | `FAIL_ON_UNKNOWN_PROPERTIES` setting; `""` for a string field is accepted |
| expression engine | The expression language is unknown to us (a Spring Boot service often embeds SpEL; **that is a guess**). In SpEL, an unknown property throws, and the legacy might be catching every exception. |

### 2.4 Things the stand and our process can hide

- **The stand's rules are not production's rules.** Our 1,812 pairs cover the rule shapes *we* uploaded. Production uploads (from tenants, from the other department) may use expression forms we never sent. This is the largest single risk and costs no stand requests to check (step 0.2).
- **Version drift.** Round 1 answers are months old. Nothing in `STATUS.md` records which legacy build answered which round.
- **Shared stand.** Two other teams run tests on it. Their uploads may change rules between our requests.
- **Statefulness.** `PUT /v1/rules/{jurisdiction}` writes to PostgreSQL. Replace vs merge, re-upload, atomic rejection and row order are state questions that single-request goldens cannot ask.

## 3. Free work first (before and beside the round; no stand requests)

0.1 **Re-compare the 1,812 pairs raw** (strict comparator: ordered arrays, null ≠ absent, scale and JSON type kept, `error.message` kept). Every difference is either a finding or a documented, accepted difference. Fixes go in before the round, and the probe list shrinks accordingly.

0.2 **Replay production.** Take production quote requests from logs (sanitized) and their recorded responses; run them through the port offline and compare raw. Also export the production rule sets and (a) check the port accepts every `match` expression, (b) list the expression shapes, operators and field names that occur. Any shape absent from our goldens becomes a Must probe (step 4). Quotes can be mirrored to the port in shadow mode if they have no side effects (confirm with the legacy owners). Rule uploads are **not** mirrored.

0.3 **Ask the legacy owners** (answers are hypotheses until confirmed by a probe): the expression engine and version; Jackson settings; whether money uses `BigDecimal`; whether `quantity`/`unitPrice` may be negative; whether jurisdiction codes are free-form (do they allow sandbox jurisdictions?); the build version endpoint; whether rule combination is additive, compounding or first-match.

0.4 **Run the port on every probe in section 5 first** and write down its prediction. A probe is kept only if the port's answer differs between the hypotheses it claims to separate. If the port has "no opinion" (crashes, defaults silently), that is a gap in the port; record it as a finding.

0.5 **Start an independent second model now.** One engineer (or a separate agent session) who reads only the 1,812 answers, the request/response schema and the rules documentation, not our code or `decisions.md`, writes a second implementation in a different style (an imperative interpreter with explicit evaluation order, if ours is declarative). Run both on generators for rule permutations, rule shapes, field states and value spellings. Each disagreement not pinned by a golden is a candidate to replace a Should probe below. Budget: about 3 days; it must finish before the round is sent.

0.6 **Make the rounds' generators independent of the model.** Add raw-input factors to the pairwise run: line index among siblings, number of lines, rule order index (a permutation of the uploaded rules), group order, spelling class of numbers and strings. Report which combinations the model counted as covered but the raw measure did not.

## 4. Round 10: 50 requests

Rules for the round:

- **Isolated namespace.** All `PUT`s go to sandbox jurisdictions (`ZT-*` or whatever the owners allow, step 0.3). Never touch a jurisdiction the other teams or our goldens use. If there is no sandbox, the plan drops every `PUT` probe (G2, G3, G4) except where a copy of a real jurisdiction can be exported and restored, and the round shrinks to groups G1 and G4 quotes; then raise this on the ticket.
- **Each probe is a valid input** for the legacy, except where the invalid input *is* the question. Probes that share a request (lines in one quote, rules in one upload) only share it when every candidate behavior accepts the input. If a shared request returns 400, bisect it using the bottom of the Should tier.
- **Control replays**: K1, K2 at the start; K1, K2 again at the end. Pick two answered requests in jurisdictions we do not touch: K1 with rounding in a half-even category, K2 with a quantity-0 line. Record the legacy build id with every answer (from the version endpoint, or from response headers if no endpoint exists). If the controls change, the stand drifted; recheck the round.
- **Sequence**: probes marked `→` need the `PUT` before them. Each sandbox jurisdiction is used for one config only, except where the replace/merge probe (T7) says otherwise.
- **Order of execution** is by tier. If the round is cut, cut from the bottom of the list.

Counting: 4 controls + 34 Must + 12 Should = **50**. The "May" tier is not sent; it is listed as accepted risk in section 6. May tier: T13/T14 (re-`PUT` the T1 config unchanged, then quote: tie order after a PostgreSQL row update), a postal-code-absent quote, and a check of the `lines` order in the response.

Additivity assumption: the bit-encoded probes below (E1, E3) decode which rules fired from the line tax. They assume rule taxes **add**. If `decisions.md` says rules compound or stop at the first match, replace each with one rule per quote and keep only the Must rows (the count will then exceed 50; cut Should first).

### G1. D21: what really makes a zero-quantity line vanish (6 Must + 2 Should)

Hypothesis table: (a) list of jurisdiction codes, longer than three; (b) property of the configured rules; (c) region-level jurisdictions in general; (d) zero tax or zero base, not zero quantity.

| # | Tier | Request | Model predicts | Separates |
| --- | --- | --- | --- | --- |
| Z1 → Z2 | Must | `PUT` a sandbox jurisdiction with a **copy of the `US-TX` rule set**; quote `[qty 0 line, qty 1 line]` shipped there (shipTo mapped to the sandbox code; if the mapping from `shipTo` to jurisdiction is not by code, state that finding) | kept (not on list) | (a) vs (b): if dropped, it is the rules, not the code. If kept, it is the code. |
| Z3, Z4, Z5 | Must | The same `[qty 0, qty 1]` quote in three real sibling jurisdictions not in D21: a Canadian one (e.g. `CA-ON`), a German one (e.g. `DE-NW`), a US one (e.g. `US-CA`); use whichever exist on the stand | kept | (a) vs (c): any drop makes the list a rule |
| Z6 | Must | In `US-TX`: lines `qty 0`, `qty 1 price 0`, `qty 1 fully exempt`, `qty 0 exempt`, `qty 1 normal` (anchor) | only the two `qty 0` lines dropped | (d): drop due to zero tax rather than zero quantity |
| Z7 | Should | The same five-line quote in a jurisdiction that *keeps* zero-quantity lines | all kept | contrast for Z6 |
| Z8 | Should | In `US-TX`: every line has `qty 0` | the `lines` list is empty and the total is 0 | what an all-dropped order looks like (400? empty list? null?) |

### G2. D7/D25: rounding, and what arithmetic legacy uses (5 Must + 2 Should)

Setup: sandbox `ZT-R1` with one always-matching rule, rate `0.05`. A line of `unitPrice 2.50`, `qty 1` has tax exactly `0.125`: half-up gives `0.13`, half-even gives `0.12`.

| # | Tier | Request | Separates |
| --- | --- | --- | --- |
| R1 → R2 | Must | One line per category (use the full category list; ask the owners if the stand accepts categories we have never seen), each `2.50 × 1`. **Add** one `FOOD` line with `unitPrice 2.90` (tax 0.145: `0.14` with decimals, `0.15` with `double`: 2.9 × 0.05 evaluates to 0.14500000000000002) | The category list (new half-even members), and **decimal vs double** arithmetic |
| R3 | Must | One quote, two lines of one non-half-even category, each `2.50 × 1` | total = sum of rounded lines (`0.26`) vs rounded sum (`0.25`) vs unrounded; the "total = sum of line taxes" invariant |
| R6 → R7 | Must | Sandbox `ZT-R3` with **two** rules on one line, each yielding 0.125 on `2.50`; one `FOOD` line and one non-`FOOD` line | rounding per rule (`0.24` / `0.26`) vs per line after summing (`0.25`) |
| R4 → R5 | Should | Repeat R2 in a second sandbox jurisdiction with the same rule | the half-even set depends on the jurisdiction or the rule, not the category |

### G3. D3 / D14 / D15: rule order, caps, empty groups, identity (10 Must + 2 Should)

All probes in this group need an **order-visible** construct from the combiner in `decisions.md` (compounding base, first-match, or a cap on the running amount). Check in step 0.4 that the port's answer differs between the two upload orders; otherwise choose another construct.

| # | Tier | Request | Separates |
| --- | --- | --- | --- |
| T1 → T2 | Must | `PUT` two equal-priority rules, **uploaded in non-alphabetical order** `[zeta, alpha]`; quote | tie-break by upload order / name / reverse |
| T3 → T4 | Must | `PUT` the same rules in the other order `[alpha, zeta]`; quote | the answer flips with upload order → upload order (or reverse); no flip → name or hash |
| T5 → T6 | Must | Rule 1: rate 0.10 with `cap 1.00`; rule 2: rate 0.02, no cap. Lines: `100 × 1`; `100 × 3`; `5 × 1` | cap per line (1.00 / 1.00 / 0.50) vs per unit vs per order vs across rules; cap on tax vs cap on base; golden r3-40 probably only shows one line |
| T7 → T8 | Must | **Into the T5 jurisdiction**: `PUT` a different rule set with new rule names containing an **empty rule group**; quote | D15 (accepted and ignored, or 400); **replace vs merge** (old cap rule gone or still there); a rejected upload leaves the old rules (atomic) |
| T9 → T10 | Must | `PUT` two rules with the **same name** and different rates (in one group); quote | duplicate identity: 400, first wins, last wins, or both |
| T11 → T12 | Should | Two groups, each with a rule at equal priority; group order `[g2, g1]`; quote | whether group order breaks a priority tie across groups |

### G4. Expressions, spellings, categories, exemptions (13 Must + 6 Should)

**E1 → E2 (Must): unknown field.** One sandbox upload, five or six rules, each with a distinct rate (0.01, 0.02, 0.04, 0.08, 0.16, 0.32) so the line tax of a `100 × 1` line decodes which rules fired. Write them in the grammar of the goldens (notation here is SpEL-like):

| Rate | `match` | Applies under "any unknown field → rule skipped" (model) | Applies under "error → false" |
| --- | --- | --- | --- |
| 0.01 | `bogus == 'x'` | no | no |
| 0.02 | `bogus != 'x'` | no | **yes** |
| 0.04 | `!(bogus == 'x')` | no | **yes** |
| 0.08 | `category == '<line category>' \|\| bogus == 'x'` | no | **yes** (short-circuit) |
| 0.16 | `bogus == 'x' \|\| category == '<line category>'` | no | **yes** |
| 0.32 | `Category == '<line category>'` (wrong field case) | no | yes only if field names are case-insensitive |

Model predicts tax `0.00`. Every other decoded value is a distinct mechanism: laziness of `||`, treatment of negation, field-name case.

**E3 → E4 (Must): other evaluation errors** (same decoding; separate upload so an error that fails the whole quote can't hide E2): `quantity > 'abc'` (0.01), `exemptionCode.startsWith('X')` with `exemptionCode` absent (0.02), `exemptionCode != 'X'` with `exemptionCode` absent (0.04), `unitPrice / 0 > 1` (0.08). The question is whether D9 is really "any evaluation exception means the rule does not apply", or only unknown names; also whether an error aborts the quote (500).

| # | Tier | Request | Separates |
| --- | --- | --- | --- |
| E5 | Should | `PUT` a rule with a **syntax error** in `match` | rejected at upload (400) vs accepted and skipped at quote |
| E6 → E7 | Must | One upload with several rules, each matching a **different prefix form** of the same postal code; quote with `postalCode "h2x 1y4"`. Rules: `H2X` (case), `h2x` (exact), `h2x 1` (with space), `h2x1` (no space), `2x` (substring, must not apply), `h2*` (glob), `` (empty prefix) | D18: prefix only, or case-insensitive, whitespace-tolerant, glob, regex; empty prefix |
| E8 | Should | Quote with `postalCode ""` against the `` (empty prefix) rule | blank postal code |
| X1 | Must | One quote, one line per `exemptionCode` spelling of a valid code `E`: `E`, `e`, ` E`, `E `, `\tE`, `E\n`, `E` + NBSP (U+00A0); and if the code has an `i`/`k`/`s`, a Turkish dotless/dotted form (`İ`, `ı`) or `ſ` | D12: ASCII vs Unicode trim, `equalsIgnoreCase` vs locale lowercasing |
| X2 | Must | One quote, lines with `exemptionCode` absent, `null`, `""`, `" "` | which of these count as "no code", which become 400 (if 400 the lines hide each other: bisect from the Should tier) |
| C1 | Must | `PUT` a rule referencing an unknown category value (`FODO`) | D22: 400 or accepted |
| C2 | Must | Quote with a line of unknown category `FODO` | **new decision**: 400, tax 0, or default rule |
| C3 | Should | Quote with `food` (lowercase) and ` FOOD` | category case/trim; if `food` is accepted, is it half-even? |
| N1 | Must | One quote, valid-looking `unitPrice` spellings: `"10.00"`, `"010.00"`, `"+10.00"`, `".5"`, `10.005` (number, 3 decimals), `1e1` (number) | D25: other spellings accepted, scale >2, rounding of 3-decimal prices |
| N2 | Must | One quote, string-only odd spellings: `" 10.00"`, `"10.00 "`, `"1e1"`, `"1,5"`, `"10."` | likely a 400 for some; each separately only through bisect |
| N3 | Must | `unitPrice 9007199254740993` (above 2^53) and `12345678901234567.89` | `double` vs `BigDecimal` binding |
| N4 | Should | `quantity -1` (also `unitPrice` positive) | model's invariant "tax never negative" vs refunds |
| N5 | Should | `unitPrice -5` | same |
| J1 | Should | Unknown extra property on the order and on a line (e.g. `"taxable": false`) | `FAIL_ON_UNKNOWN_PROPERTIES` |

### Drop order (cut from the bottom of each list; keep in this sequence)

1. Controls (K1, K2, ×2) and all Must rows.
2. Should: Z7, Z8, R4/R5, T11/T12, E5, E8, C3, N4, N5, J1.
3. Bisect budget (use the bottom Should slots) when a shared request returns 400.

## 5. How to read the answers

For each answer that contradicts the port: is it a **flipped value** of an existing decision, or a **new decision**?
New decisions are the sign that the old measures were blind there. Record: the minimal input, the legacy build,
the mechanism (separately from the observation), and the label observed / inferred / hypothesis. A single answer
does not decide a mechanism if two remain (for example `"08"` rejected: octal reading or a pattern). If a mechanism
is not settled by Round 10, list both and leave the port on the cheaper one.

Do **not** change the port on a hunch. Change a decision only when an answer forces it, and then run the
second model (step 0.5) and the strict comparator (step 0.1) again.

## 6. Residual risk accepted after the round, and the cutover gate

The 50 requests cannot cover: other jurisdictions' combinations of rules we never uploaded; long expressions (deep
nesting, long lists); concurrency and cache behavior under load; time-dependent rules; very large orders; performance.
A random sample of 50 identical-distribution requests that all agree bounds the disagreement rate at about 6% (95%),
on that distribution only; that is not a statement about production.

Stopping rule for asking the legacy: the last round produced no *new* decisions (only flipped values or nothing), and
every open hypothesis in section 2.1 has either an answer or an entry here.

Cutover gate:

- [ ] Step 0.1 (strict comparator over 1,812 pairs) has no unexplained difference.
- [ ] Step 0.2 (production replay) shows no raw difference, or each difference is accepted by the owner of the consumer.
- [ ] Round 10 answers are recorded with the legacy build id, controls unchanged at start and end.
- [ ] Every Must probe has an answer, and every contradicted decision is fixed from the answer and has a golden.
- [ ] Shadow run (port next to legacy on mirrored read-only quotes, compared raw) has run for at least a week before cutover, with a rollback plan to the legacy service.

## 7. Timeline (cutover in three weeks)

| When | What |
| --- | --- |
| Days 1 to 3 | File this ticket. Steps 0.1 to 0.6. Fill in the payloads and port predictions. Fix what 0.1 and 0.2 find. |
| Days 3 to 8 | The ticket is approved (about a week); owners' answers (0.3); sandbox confirmed. Final probe list reviewed against the second model's disagreements. |
| Days 8 to 10 | Run the round. Controls first and last. |
| Days 10 to 17 | Fix from answers; rerun the suites; shadow run. |
| Day 21 | Cutover only if the gate passes. If not, move the date: the shadow run is the better evidence than the date. |
