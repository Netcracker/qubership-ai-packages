# Final legacy comparison before tax-engine cutover

## What green does and does not establish

The 1,812 goldens establish agreement on recorded inputs and state, under the current comparator. The mutation score measures sensitivity to mutations of the Go port, not whether its inferred rules match Java. Invariants can hold in both implementations while both give different tax; pairwise coverage of four axes misses numeric boundaries, order, representations, state, and higher-order interactions. The interview-based design is a hypothesis, and single examples do not establish D9, D14 or D25; three examples do not establish the full exception lists in D7 or D21.

The comparator sorts all arrays, drops nulls, equates numeric values, and ignores error messages. It can hide line order, absent versus null, number versus string and decimal formatting, and error contract differences. Capture raw status, headers, and response bytes, then compare parsed JSON with array order, presence, types, and numeric value separately. Review error messages and nonvolatile headers; ignore only agreed nondeterministic fields such as trace and date. Never silently update goldens merely because normalized comparisons pass.

## Coordination and controls

Reserve a stand-owner-approved window and a dedicated test jurisdiction **J**, outside CA-QC, DE-BY and US-TX, with a known routable address. Obtain its exact original rules and a verified way to restore them. Do not overwrite configuration used by the other teams. Confirm the actual JSON envelope, expression syntax, valid category values, jurisdictions and response schema from recorded requests or the stand owner; translate the logical fixtures below into that syntax and attach the actual payloads before execution. The status file does not supply a wire grammar, so none is invented here. If isolation or faithful restoration cannot be arranged, do not perform PUTs: escalate and run only approved read-only quotes, recording the omitted probes.

The budget is **50 HTTP attempts**, including PUTs, failed requests, and restoration. No automatic retries. Reserve one attempt for restoration even if a setup or probe fails; stop dependent probes if setup fails. Timeouts and 5xx responses are inconclusive. Record stand build, timestamp, configuration snapshot, exact request bytes, sequence, status, headers and raw response for every attempt. Replay the identical sequence on an isolated Go instance initialized to equivalent state. Check restoration via an agreed out-of-band administrative process, without uncounted HTTP calls; alert the stand owner if it fails.

All quotes use distinct SKUs, a valid J address, and a known ordinary taxable category **T**, unless specified. The baseline is one T line with quantity 1 and price 1.00. Rates are fractions, so 0.10 means 10%. Configurations replace J's entire rule list, with one group unless specified. Results are questions to learn from legacy, not assumed answers. If the API cannot express a fixture, record the limitation rather than silently changing the experiment.

## Request manifest: 50 maximum

**1 — PUT A.** Two always-matching rules: A rate 0.10 priority 1, B rate 0.20 priority 2, neither capped.

**2–12 — POST under A**, one request per row:

| # | Input change from baseline | Question |
|---|---|---|
| 2 | none | baseline and rule-combination control |
| 3 | two distinct SKUs, prices 1.00 and 2.00 | line mapping, order and total |
| 4 | same lines as 3 in reverse order | whether output order follows input |
| 5 | quantity 0 | D21 outside the named exceptions |
| 6 | one zero-quantity and one ordinary line | dropping and mapping in a mixed order |
| 7 | quantity -1 | validation versus negative tax |
| 8 | price 0 | zero boundary |
| 9 | price -0.01 | negative-price validation |
| 10 | price JSON number 1.25 | numeric control for D25 |
| 11 | price JSON string `"1.25"` | numeric-string coercion |
| 12 | price JSON string `" 1.25 "` | whitespace in numeric strings |

**13 — PUT B:** A and B as above, both priority 1, uploaded A then B. **14 — POST** baseline. **15 — PUT C:** same as B, uploaded B then A. **16 — POST** baseline. Compare 2, 14 and 16. If the rules commute or only one applies, they cannot reveal order; use a stand-owner-confirmed noncommuting pair if the grammar supports one, documenting the exact replacement beforehand. Otherwise D3 remains unresolved.

**17 — PUT D:** one always-true rule, rate 0.10, priority 1, cap 0.15. This makes cap and rounding probes interpretable without interaction between rates.

**18–44 — POST under D**, one request per row. All other fields are baseline. The cap is above the rounding examples.

| # | Input | Question |
|---|---|---|
| 18 | T, price 0.04 | below half-cent: raw tax 0.004 |
| 19 | T, price 0.05 | half-cent with even lower cent: 0.005 |
| 20 | T, price 0.06 | above half-cent: 0.006 |
| 21 | T, price 0.15 | half-cent with odd lower cent: 0.015 |
| 22–23 | FOOD, prices 0.05 and 0.15 respectively | D7 even and odd ties |
| 24–25 | BOOKS, prices 0.05 and 0.15 respectively | D7 even and odd ties |
| 26–27 | KIDS_CLOTHING, prices 0.05 and 0.15 respectively | D7 even and odd ties |
| 28 | two T lines, price 0.05 each | per-line versus aggregate rounding |
| 29 | T, price 1.49 | just below cap before rounding |
| 30 | T, price 1.50 | at cap |
| 31 | T, price 1.51 | above cap before rounding |
| 32 | two T lines, price 1.50 each | D14 per-line versus order cap |
| 33 | T, quantity 2, price 1.00 | cap per line versus per unit |
| 34 | known valid exemption code E | exact-code validation control |
| 35 | E with ASCII case changed and surrounding spaces | normalization at API boundary |
| 36 | exemptionCode omitted | omission control |
| 37 | exemptionCode null | null versus omission |
| 38 | exemptionCode empty string | empty versus omission |
| 39 | postalCode `"01234"` | leading-zero address control |
| 40 | postalCode `"012345"` | longer address control |
| 41 | postalCode `"0123"` | shorter address control |
| 42 | price JSON number 1.23456789 | precision before rounding |
| 43 | price JSON string `"1e2"` | exponent string coercion |
| 44 | price JSON number 1e2 | exponent number coercion |

D is unconditional, so 34–35 and 39–41 only probe validation and serialization; they cannot settle D12's exemption matching or D18's prefix matching. If the owner confirms predicate syntax, replace D with documented noninterfering rules that preserve the unconditional 0.10 capped behavior for 18–33 and 42–44, while giving 34–35 an E-sensitive rule and 39–41 a `01234` prefix-sensitive rule. Use distinct categories if necessary to prevent interference, and identify each rule by an observable tax difference. Otherwise explicitly leave D12 and D18 unresolved. Likewise, the chosen cap values may round to the same output around the boundary; inspect raw returned fields and do not claim a distinction where none is observable.

**45 — PUT invalid D:** submit D with exactly one category value unknown, all other fields valid. Capture status and body for D22. Use the actual accepted category-value location; if none is supported, mark the probe untestable rather than inventing syntax.

**46 — POST** the same quote as 30. Compare with 30 to see whether the invalid upload left the previous configuration active. A successful invalid upload is a mismatch candidate; either outcome requires restoration.

**47–49 — POST** one zero-quantity line respectively to CA-QC, DE-BY and US-TX, using owner-approved existing configuration, valid recorded addresses and category. Capture line presence and tax. These jurisdictions are read-only and independent of D. The differing configurations and four observed jurisdictions cannot prove D21's exception list exhaustive.

**50 — PUT restore:** restore J from the exact saved original configuration. If the protocol cannot faithfully restore it, do not start. Verify restoration out of band. If probes stop early, use the reserved final attempt for restoration immediately; 50 is a ceiling.

## Review and cutover gate

Classify each raw difference as contract-impacting, agreed harmless representation, nondeterministic, or unresolved. Compare individual SKUs and totals. A difference is not automatically a Go defect: verify equivalent state, versions and inputs, then have the tax owner decide whether to match legacy or approve an intentional change. Preserve the raw evidence, add accepted observations as regression fixtures and focused tests, and rerun parity with the stricter comparison.

Record unknown-field expressions (D9), empty groups (D15), full D12/D18 matching, other D21 jurisdictions, upload atomicity beyond the one rejected example, inherited real configurations, concurrency, large orders and operational behavior as residual risks unless independently established. Exercise real configuration migration, production-like load and rollback locally without more stand calls.

Before cutover, tax and release owners must review every mismatch and unresolved high-impact behavior, verify restoration, and approve compatibility decisions and rollback triggers. An unexecuted or inconclusive probe is not a pass. Hold and escalate if a material discrepancy has no owner-approved resolution or restoration cannot be verified.

