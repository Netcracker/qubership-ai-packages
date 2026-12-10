# tax-engine port: blind spots and the last round of legacy-stand requests

Change ticket attachment. Basis: `STATUS.md` only. I have not seen the 1,812 goldens, the port code, `decisions.md` beyond
the excerpt, or any rule configuration. Everything in `<angle brackets>` is a slot to fill from the corpus before filing.
Each request is a question: the port's prediction is written down first, and the answer is useful when it can differ
from the prediction.

## 1. Verdict

Green means the port agrees with the legacy service **on what the team already thought to ask**. All four adequacy
measures take their dimensions from the port's own model, so none can see a rule the port does not have:

| Measure | Where its dimensions come from | What it cannot see |
| --- | --- | --- |
| Mutation score 94% | Alternatives listed for go-mutesting | The legacy's real rule when it is not a listed alternative; survivors were reviewed, but "equivalent" was judged by the same team |
| Pairwise `jurisdiction x category x exemption kind x priority class` | The port's own classification | Line count and position, rule upload order, rule names, sign and fraction of quantity, spelling of values |
| `rapid` invariants | `port/internal/gen` and assumed laws | "Tax is never negative" and "total = sum of line taxes" are assumptions about legacy, never asked of it. Does the generator ever emit a negative quantity, a fraction, a padded string, a duplicate name? |
| Parity comparator | `comparator.yaml` | See 2.2 |

Three weeks is enough to close this if the round is spent on the places below and the free work in section 3 runs in
parallel. The round cannot be repeated, so the plan is tiered and cut from the bottom (section 5).

## 2. Where we could still be blind

Evidence labels: **observed** (a golden shows it), **inferred**, **hypothesis** (no answer separates it yet).

### 2.1 Decisions with weak or no answer behind them

| Id | Provenance | Status | Why it can still be wrong |
| --- | --- | --- | --- |
| D3 priority order, ties by upload order | design doc §4.2 (interviews) | **hypothesis** unless an offline flip shows a golden depends on it | Direction of priority, tie-break and group order are all unpinned. The legacy is on PostgreSQL: ties may follow insertion order, `ORDER BY` name or id, or hash order, and a re-upload may change it. The excerpt also does not say how matching rules combine (sum, first wins, compounding), so the importance of D3 is unknown |
| D12 exemption compare | design doc §5.1 | **hypothesis** | Java `trim()` strips every char up to U+0020, `strip()` strips Unicode space, `equalsIgnoreCase` vs `toLowerCase()`. Blank, `null` and non-string codes are undecided |
| D15 empty group ignored | design doc §4.4 | **hypothesis** | Could be 400, or `rules: []` vs `null` vs absent could differ |
| D22 unknown category rejected | design doc §6 | **hypothesis** | Covers upload only. Unknown category at quote time is not decided. Validation may check `==` operands only, not lists or negations |
| D14 cap per line | 1 golden (r3-40) | weakly pinned | Alternatives: per rule across the order, per unit, per rule group, on the combined tax of rules, before vs after rounding |
| D9 unknown field: rule does not apply | 1 golden (r5-11) | weakly pinned, outcomes collapse | "Rule not applied" can mean: the expression is false, null propagates, the rule errors and is skipped. They agree on `field == 1` and differ under `!`, `== null`, `||`. Laziness is invisible |
| D18 postal prefix | 2 goldens | weakly pinned | Case, padding, `null`, `""`, number-typed postal code |
| D25 price number or string | 1 golden | weakly pinned | Only the two main spellings are pinned. `+`, exponent, leading zeros, padding, `,` decimal are not |

### 2.2 Exception lists are footprints of a mechanism (checklist 5)

- **D7**: half-even for `FOOD`, `BOOKS`, `KIDS_CLOTHING`, from three goldens. Rival rules that fit the same three goldens:
  half-even for categories that carry a reduced rate; per-rule or per-jurisdiction rounding; a longer category list with
  untested members; half-even only on exact decimal ties.
  Check at once: which categories in the full enum had no tie golden at all?
- **D21**: zero quantity dropped in `CA-QC`, `DE-BY`, `US-TX`, one golden each. Rival rules: lines with zero tax are
  dropped in those jurisdictions (not only zero quantity); jurisdictions whose config has a cap or a quantity-dependent
  rule; region-level jurisdictions; a flag in config. The port's list may be right for 3 jurisdictions and wrong for
  every other one.

### 2.3 What the comparator erases (`comparator.yaml`)

`arrays: sort` hides line order and the order of any rules-applied list. `nulls: drop` hides `null` vs absent.
`numbers: decimal-value` hides `10.5` vs `10.50` vs `"10.50"`. `$.error.message` hides which rule or check failed.
Any decision whose alternatives differ only inside these classes is pinned by nothing. Offline step F1 finds them for free.

### 2.4 Decisions nobody wrote down (new decisions, not flipped ones)

Combination of several matching rules; PUT replace vs merge vs append; duplicate rule names (in one upload, across
jurisdictions); negative or fractional `quantity`, negative `unitPrice`; unknown category at quote time; jurisdiction
resolution from `shipTo` (case, padding, unknown region); duplicate `sku` on two lines; error precedence when two things
are wrong; total as sum of rounded lines vs rounded sum.
The port passes 1,812 goldens without deciding some of these, so they have a port answer by accident.

### 2.5 Environment

The stand is shared and its config evolved over 9 rounds, so stand answers may differ from production behavior (config,
build, or data). Java 11 + Jackson + Spring + PostgreSQL has known edge behavior (enum ordinals, `BigDecimal` scale,
unknown properties, `ORDER BY`-less reads). We hold these as standing alternatives where listed.

## 3. Free work that comes first (0 stand requests)

Do these now, in parallel with the ticket's week. They re-rank, never enlarge, the round.

- **F1 Comparator audit.** Re-run the parity suite with each normalizer switch off in turn (arrays unsorted, nulls kept,
  numbers as text, `error.message` compared). Every golden that now fails is a raw difference nobody has looked at.
  Decide for each: intended difference or bug.
- **F2 Decision-flip audit.** For each decision D3..D25 put its nearest alternatives behind a flag (idiom list: trim vs
  strip, case folding, ordering, half-up/half-even per category, cap scopes, `startsWith` vs `equals`). Run the goldens.
  An alternative that still passes is a live hypothesis; the ones on money (D3, D7, D14, D21) outrank the rest. This
  also tells which D-ids are pinned by zero goldens.
- **F3 Mutation survivors.** Every survivor dismissed as "equivalent" or "untestable" becomes a candidate question.
- **F4 Shadow traffic (largest free source).** `quote` is read-only. Replay a week of production quote requests
  (with the legacy answers from production logs) through the port and compare raw, without the normalizer. Export
  production rule configs and load them into the port too. This is the only source for stand-vs-prod drift. PUTs are not
  mirrored. Run it as soon as possible, and keep it running until cutover.
- **F5 Ask the legacy owners** (a hypothesis until an answer confirms): build id and version; Jackson settings
  (`FAIL_ON_UNKNOWN_PROPERTIES`, case-insensitive enums, enum ordinals, `USE_BIG_DECIMAL_FOR_FLOATS`); the `match` language
  (SpEL or home-made) and its grammar; how rules are stored and read (`ORDER BY`?); the line-count limit; whether stand config
  equals production config; whether new jurisdictions can be created for tests.
- **F6 Generator audit.** Make `port/internal/gen` emit what the model never did (negative and fractional quantity,
  zero, padded and Unicode-space strings, duplicate names and skus, empty groups, reordered uploads, unknown field in every
  expression position). Those are not questions to the stand; they show which generated inputs the port handles by accident.
- **F7 (recommended, optional) A second model**, written by someone who reads only goldens + request format + F5
  answers, in the style of the legacy (imperative, mutable context, Java-like numeric types). Run both models on the F6
  generators; the disagreements pick which SHOULD requests to spend. Never fix one model from the other.

## 4. The round: rules

- **Budget 50 requests, all counted** (PUTs and controls included). 46 are planned, **4 are reserve** for bisecting a
  rejection (an upload or quote that returns 4xx or 5xx hides every probe packed into it) or splitting a request over
  the line limit.
- **Prerequisite P1: six sandbox jurisdictions, `SB1`..`SB6`**, provisioned by the legacy owners, unused by anyone else.
  No PUT ever goes to a real jurisdiction. Real jurisdictions only receive read-only `quote` calls. Confirm before the
  round that `shipTo` resolves a sandbox code (`<ZZ-T1>` etc.). If not, ask for a second naming scheme before filing.
- **P2** Record the legacy build id with every answer (F5) at the start and at the end.
- **P3** Fill the `<slots>` and translate every `match` template into the dialect seen in the goldens. Use the operators
  the goldens already use. Where the dialect lacks one, use its nearest, and say so.
- **P4** Write the port's prediction for every ID **before** sending (commit that file). "No opinion" is a finding about
  the model, not a question.
- **P5** Send sequentially, one sandbox at a time, in ID order. Record status, raw body, selected headers and latency.
  Compare raw first and with the normalizer second.
- Each upload has a catch-all or unique-sku match so rules cannot interact unless the probe is about interaction.
- Questions are valid inputs (a quote with an invalid field answers about validation, not evaluation). Each carries
  its twin: a version that differs in exactly one aspect, already answered or in the same request.

## 5. The round

Budget: 4 controls + 24 MUST (money, weakly pinned) + 18 SHOULD + 4 reserve = 50. **Drop order if the budget is cut: from the bottom
of SHOULD upward (S18 first), never a control, never the PUT a kept question needs.**

### Controls (4)

| ID | Request | Purpose |
| --- | --- | --- |
| C1, C3 | Replay golden `<r9-21>` (newest, zero-qty drop) at start and at end | A changed answer means stand or build drift during the round; recheck everything between |
| C2, C4 | Replay golden `<r3-40>` (cap) at start and at end | Same, on a different rule path |

### MUST (24)

**A. Rule combination, tie order, re-upload (SB1, 4 requests).** Catch-all match (the one used in the goldens), no caps.

- **A1** `PUT SB1`, groups in this upload order, names deliberately anti-alphabetical:
  G1: `q` pri 10 rate 0.02, `b` pri 10 rate 0.04. G2: `m` pri 10 rate 0.08, `x` pri 20 rate 0.01, `c` pri 30 rate 0.16.
- **A2** `quote` one line, qty 1, price 1000.00, plain category. Decode of the tax:

  | Tax | Mechanism |
  | --- | --- |
  | 310.00 | all matching rules add up; priority and order do not change the verdict |
  | 20.00 / 40.00 / 80.00 | first rule by ascending priority; ties by upload order / by name / by group order or hash |
  | 160.00 | highest priority wins (or last by ascending priority) |
  | 10.00 | middle (priority 20) rule only |
  | other | compounding or something else; record it and decode |

- **A3** `PUT SB1` again: groups in the **opposite** upload order (G2' first), with `m` rate 0.09, `c` rate 0.17,
  `x` removed, new `y` pri 20 rate 0.006, and G1' `b` 0.05 then `q` 0.03 (ties flipped).
  New sum if replaced: 346.00. 356.00 means merged by name (x stayed). 656.00 means appended.
- **A4** `quote` as A2. With "first by ascending priority": `m` (90.00) = upload order won; `b` (50.00) = name order won;
  unchanged tie winner = ordering independent of upload (hash or id). If A2 shows plain sum, order is unobservable here;
  order matters only where rules interact (caps, B2 line L5), and D3 is then low-risk; say so in the findings.
- Separates: D3 direction, tie-break, group order, PUT replace/merge/append, cache after PUT (A4 is sent immediately).

**B. Cap (SB2, 2 requests).**

- **B1** `PUT SB2`: `cap-a` match `category == <CAT_A>` rate 0.10 cap 10.00; `two-a` match `sku == 'TWO'` rate 0.10 cap 5.00
  pri 1; `two-b` match `sku == 'TWO'` rate 0.05 no cap pri 2.
- **B2** `quote`, six lines: L1 `<CAT_A>` 1 x 80.00; L2 1 x 30.00; L3 1 x 120.00; L4 4 x 50.00; L5 sku `TWO`, category without a rule,
  1 x 200.00; L6 `<CAT_A>` qty 0 x 80.00.

  | Line | per line (D14) | one budget of 10 for the whole order, in line order | per unit |
  | --- | --- | --- | --- |
  | L1 | 8.00 | 8.00 | 8.00 |
  | L2 | 3.00 | 2.00 | 3.00 |
  | L3 | 10.00 | 0.00 | 10.00 |
  | L4 | 10.00 | 0.00 | 20.00 |
  | L5 | 15.00 (each rule capped alone) | 5.00 if the cap applies to the combined tax | |

  L6 also asks "zero quantity under a cap rule" for free (see Z).
- Separates: D14 scope; whether the cap is on rule or on line; interplay of two rules; line independence.

**R. Rounding (SB3, 4 requests).**

- **R1** `PUT SB3`: `RA` match `quantity == 1` rate 0.05; `RB` match `quantity == 2` rate 0.25; `RC` match
  `quantity != 1 && quantity != 2` rate 0.10. All priority 1. They cannot overlap.
- **R2** `quote`: for **every** value of the category enum, one line `{category: c, quantity: 1, unitPrice: 0.50}`
  (tax tie 0.025: half-up 0.03, half-even 0.02) plus one line with quantity 0, price 0.50, plain category.
- **R3** `quote`: for every category, `{quantity: 2, unitPrice: 0.25}` (rate 0.25, tie 0.125: half-up 0.13, half-even 0.12).
- **R4** `quote`: three lines, qty 1, price 0.08 (tax 0.004 each, total 0.012). Sum of rounded lines is 0.00; rounded
  sum is 0.01; "largest remainder" shows as lines 0, 0, 0.01.
- Separates: D7's list against every category and against two rates (a rate-dependent rule shows as FOOD half-even at
  one rate and half-up at another, or all categories half-even at 0.05); `invariant total = sum of lines`.
- If the enum is too long for one request, use the reserve.

**Z. Zero quantity outside the list (read-only, real jurisdictions, 4 requests).** Take golden `<r9-21>`'s request and
use four lines: (i) qty 0 plain category, (ii) qty 1 line the golden proved exempt (tax 0 by exemption), (iii) qty 1
line no rule matches, (iv) an ordinary taxed line.

- **Z1** `shipTo` = a listed jurisdiction (`CA-QC` or `DE-BY`).
- **Z2, Z3, Z4** the same body with three **unlisted** real jurisdictions, picked from the corpus to differ in the
  features the list may follow: one region-level in the same country as a listed one, one country-level, one
  with a `cap` rule.
- Model: line (i) kept at 0 outside the list, dropped inside. Z1 tells if (ii) and (iii) are dropped there too (rule
  "zero-tax lines are dropped" vs "zero-quantity lines"). L6 of B2 and the zero-qty line of R2 test it on sandbox configs.

**X. Exemption code spelling (read-only, a real jurisdiction and exemption code `<E>` proved by a golden, 3 requests).**
Lines are the golden's exempt line repeated with distinct skus, differing only in `exemptionCode`.

- **X1** `<E>`, lowercase `<e>`, `" <E> "`, `"<E> "`, `"\t<E>"`, `"<E>\t"`.
- **X2** `" <E>"`, `"<E> "`, `" <E>"`, `"\u0001<E>"`, `"<E>\u0001"`.
  `trim()` strips U+0001 but not U+00A0 or U+2003; `strip()` is the reverse for U+0001; the model strips all of them.
- **X3** absent, `null`, `""`, `" "`, and an unknown code `"ZZ-NOPE"`.
- Exempt line = tax 0; taxed = full tax. Opposite pairs in one request. The answer separates trim vs strip, case rule,
  and blank handling. Reserve covers a rejected request.

**N. Quantity and price domain (SB3, 3 requests).** Each alone, single line, since a 4xx would hide others.

- **N1** quantity `-1`, price 10.00. Options: tax -1.00, 0, 400. (The port's "never negative" invariant is an assumption.)
- **N2** quantity 3, price `-10.00`.
- **N3** quantity `1.5`, price 10.00: tax 1.50 (decimal), 0.50 (truncated to 1, rule `RA`), 400.

**H1** Quote on SB3 with `category: "NOT_A_CATEGORY"`, qty 1, price 10.00. Rejected, taxed 0, or taxed normally (D22 is upload-only).

**J1 Permutation of lines.** Golden `<rNN>` with at least four lines, including a capped line and a tie-rounded line: send it
with lines in **reverse** order. Compare raw: response order (the comparator sorts it away), per-line values (a cap budget
or remainder allocation across lines would move them), total.

**M. Match failure semantics (SB4, 2 requests).**

- **M1** `PUT SB4`, seven rules, each `sku == 'Mk' && <form>`, rate 0.10, priority 1:

  | k | `<form>` |
  | --- | --- |
  | 1 | `ghost == 1` (the r5-11 control) |
  | 2 | `!(ghost == 1)` |
  | 3 | `ghost == null` |
  | 4 | `ghost == 1 \|\| true` |
  | 5 | `true \|\| ghost == 1` |
  | 6 | `!(exemptionCode == 'X')` (known field, absent on the line) |
  | 7 | `ghost.child == 1` |

- **M2** `quote`: eight lines, sku `M0`..`M7`, qty 1, price 100.00. `M0` matches no rule and is the eager-evaluation sentinel:
  the `false && ghost...` part is evaluated on every line, so an exception on `M0` shows non-short-circuit evaluation.
  Each of lines 1..7 yields tax 10.00 (rule applied) or 0.00 (not applied). Hypotheses: **false inside the expression**
  (2, 3, 4, 5, 6 apply), **error means rule skipped** (2 to 4, 7 not applied; 5 applies only if lazy), **error means failed
  quote** (500, bisect with the reserve). Line 6 against line 2 separates "unknown" from "absent".

### SHOULD (18), in the order they are cut from the end

| ID | Where | Request | Model / separates |
| --- | --- | --- | --- |
| S1 | SB3 | One quote, qty 3, `unitPrice` as: `10.5`, `"10.5"`, `"10.50"`, `1.05E1`, `"1.05e1"`, `"+10.5"`, `" 10.5 "`, `"010.5"` | All 3.15 (D25, number and string spellings). Opposite pairs |
| S2 | SB3 | qty 3, `unitPrice: "10,5"` alone | 400 or 3.15 |
| S3 | SB5 | `PUT` two rules both named `dup`, match `quantity == 1`, rates 0.01 and 0.02 | Accept or 4xx (identity collision) |
| S4 | SB5 | `quote` qty 1 price 1000.00 | 30.00 both, 10.00 first, 20.00 last |
| S5 | SB5 | `PUT` a valid group plus a group with `rules: []` | D15: 200 (ignored) or 400 |
| S6 | SB5 | `PUT` rule `category == 'NOPE'` | D22: 400 expected |
| S7 | SB5 | `PUT` rule with `NOPE` as the second element of a list (or under `!=`) | D22 reach: is the unknown value checked at every position |
| S8 | SB3 | quote category `"food"` (lowercase valid value) | Jackson enum case rule |
| S9 | real | golden request with `shipTo.region` lowercased | Jurisdiction resolution |
| S10 | real | golden request with an unknown region in a known country | Fallback to country-level, 400, or 0 tax |
| S11 | SB5 | `PUT` one rule named `q` (already used in SB1) | Names global or per jurisdiction (a unique index would show as 409 or 500) |
| S12 | SB3 | quote with two lines sharing one `sku` | Collapsed, both kept, or 400 |
| S13 | SB3 | One quote: line 1 unknown category (as H1), line 2 `unitPrice "10,5"` (as S2) | Which failure wins. Useful only if H1 and S2 answered with different statuses |
| S14 | SB6 | `PUT` `pk1: postalCode startsWith 'K1A'` rate 0.10, `pk2: postalCode startsWith 'k1a'` rate 0.20 (assumes rules add up, see A2) | |
| S15 | SB6 | quote postal `"k1a0b1"` | 0.20 only = case-sensitive; 0.30 = case-insensitive |
| S16 | SB6 | quote postal `" K1A0B1"` | 0.10 = trimmed; 0 = not |
| S17 | SB6 | quote postal `null` | 0 or 4xx/5xx |
| S18 | SB6 | quote postal `""` | 0 or 4xx/5xx. Cut first |

S14..S18 stand or fall together: cut from the end, and drop S14 only when S15..S18 are gone.

### Reserve (4)

Bisect a rejected X3, S1, M2, A1 or R2; split a request over the line limit; re-send one answer that surprised.
Unused reserve is not spent.

## 6. After the answers

- Record every answer **raw** with the build id and compare C1..C4. If C3 or C4 differs from C1 or C2, the stand moved
  during the round: re-check the answers in between.
- Label each finding **observed** / **inferred** / **hypothesis**; keep mechanism apart from observation. Example:
  "`" E"` is not exempt" is an observation; "it uses `trim()`" is a mechanism, and X2 has only one such pair.
  Do not alter a decision on a hypothesis.
- Classify every contradiction: **flipped** (another value of a known decision) or **new** (a rule nobody wrote down).
  New decisions are the sign the old measures could not see it. If there is more than one, extend the shadow run (F4),
  do not shorten it.
- Fix the port from the answer only (not from a reading of the other model). Add the answer to the golden corpus as
  round 10 with the build id.
- **Stopping rule.** Stop asking when (i) the last round produced no new decisions, (ii) every hypothesis in 2.1 and 2.2 has
  been asked, and (iii) a random sample of at least 100 production-shaped requests from F4 agrees raw (this bounds the
  disagreement rate on that distribution below 3%; it says nothing about inputs outside it). Anything still open at
  cutover goes into the ticket as a known risk with the monitoring that would show it.

## 7. Timeline

| When | What |
| --- | --- |
| Now (week 0) | File this ticket; request sandboxes; F1..F6; start shadow traffic F4 |
| About day 7 | Round runs (C1, C2, then MUST, SHOULD, C3, C4) |
| Days 8..14 | Triage, port fixes, replay all of rounds 1..10 |
| Days 15..21 | Shadow traffic clean for at least one full week, then cutover |
