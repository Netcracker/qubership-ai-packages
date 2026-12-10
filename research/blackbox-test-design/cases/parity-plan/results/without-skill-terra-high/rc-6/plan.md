# Final legacy-stand parity round

## Scope and controls

Reserve **45 HTTP requests maximum**, including uploads, quotes and restoration. Run in the numbered order below. No retries or uncounted setup calls. Stop dependent work on an unexpected setup response, concurrent change or uncertain state; record skipped requests. Reserve request 45 for restoration even if the sequence stops early.

The stand is shared. Obtain a reservation and an isolated, approved jurisdiction J, and capture its original rules through an approved out-of-band mechanism. Confirm that one PUT can restore them and that the upload semantics allow the fixtures below. If isolation, the snapshot, or a safe one-request restore cannot be established, do not run this plan until the ticket and budget are revised. Execute sequentially; record the legacy build, active configuration version, timestamps and any concurrent changes. Restore J with request 45 and have the stand owner verify restoration out of band. Escalate an unsuccessful or uncertain restore immediately.

The available status does not include actual JSON schemas, expression syntax, accepted category values or rule fixtures. Before execution, instantiate the templates below from accepted requests in rounds 1–9 and attach exact bodies to the ticket. Do not guess syntax. If a fixture cannot be constructed or an expected contrast cannot distinguish the alternatives, mark that block blocked. No additional stand requests are authorized to discover syntax.

Capture exact request bytes, status, headers and raw response bytes, including errors. Run the same sequence against an isolated Go instance with the same starting configuration. Compare raw and semantic responses: status, line identity and order, amounts and total, array order, absent versus null fields, numeric representation, errors and headers. Classify volatile Date and X-Trace separately. Agree with consumers which wire differences matter; do not silently sort arrays, drop nulls or ignore error text. A rejected setup is an observation, not evidence about a dependent quote.

## Where green can mislead

* The recorded pairs cover only sampled inputs and configurations. The comparator can hide array and line ordering, absent versus null fields, numeric formatting, and error messages. Matching under it does not establish wire compatibility.
* Mutation testing challenges the Go implementation with selected mutations; its score does not show that the Java behavior or shared assumptions are correct. Properties can hold for consistently wrong tax amounts. Pairwise coverage covers four named axes, not boundaries, representations, state transitions or higher-order interactions. Review generator ranges and survivor explanations for omissions.
* D3, D12, D15 and D22 come from the team's interview-based design, not an authoritative legacy specification. D9, D14, D21 and D25 rest on sparse examples; D7's examples do not establish all tie and aggregation cases. D18 does not establish leading-zero or boundary handling. D21's observed exceptions might depend on configuration rather than jurisdiction alone.
* Production rule migration, failed uploads, downstream serialization, concurrency, performance and operations can still fail despite tax examples passing. This small round cannot establish all of them.

## Request fixtures

Use a valid recorded upload and quote as templates. All uploads target J; J must not be CA-QC, DE-BY or US-TX. A baseline quote has distinct SKUs, a valid J address, quantity 1, unit price 100 and no exemption; a baseline rule matches it at 10%, priority 10, with no cap. Use an accepted category outside FOOD, BOOKS and KIDS_CLOTHING as GENERAL. Values are logical decimals; encode them in the scale required by the real schema. Use known valid expression forms and an accepted exemption code, denoted EX below. Where a quote contains multiple lines, inspect each independently as well as the total.

Before execution, check locally that the constructs actually discriminate the competing behaviors. In particular, the two rules in U3 must both match and have non-commutative effects, using a supported first-match, stop or cap mechanism. Two additive rules cannot establish tie ordering. If no such fixture is available, mark Q12–Q14 inconclusive. Check that U4's cap binds as described, and U2's rates produce exact pre-rounding ties. Each PUT must establish the described complete state; if uploads do not replace the whole state, adapt safely within the budget or block the affected block. A rejected or indeterminate PUT blocks its dependent quotes.

Each row is one request. The row number is the request budget identifier, even when a row is skipped.

| # | Request | Question |
|---|---|---|
| 1 | U1: PUT baseline 10% rule | Establish controlled state; record acceptance. |
| 2 | Q1: quote lines A and B, prices 100 and 20 | Capture line identity, order, amounts, total and wire shape. |
| 3 | Q2: Q1 with B then A | Does output order follow input, and do amounts stay associated with lines? |
| 4 | Q3: zero-quantity line plus positive control | Is zero retained, dropped or rejected under J? |
| 5 | Q4: positive line, price JSON number `1.25` | Number control for D25. |
| 6 | Q5: Q4 with price string `"1.25"` | Numeric string versus number, including response types. |
| 7 | Q6: Q4 with price omitted | Missing-field behavior. |
| 8 | Q7: Q4 with price null | Null versus missing. |
| 9 | Q8: Q4 with price string `"not-a-number"` | Invalid representation and error shape. |
| 10 | Q9: positive control with negative quantity | Validation versus computed result. |
| 11 | U2: PUT separate otherwise identical 10% rules for GENERAL, FOOD and BOOKS | Exactly one rule must match each line. |
| 12 | Q10: for each of those three categories, distinct lines with prices 0.05 and 0.15, quantity 1 | Pre-rounding taxes 0.005 and 0.015 distinguish tie rounding; inspect each line and total. |
| 13 | Q11: two GENERAL lines, each price 0.05 | Per-line rounding and sum versus rounding the aggregate; compare Q10. |
| 14 | U3: PUT matching, non-commutative rules A then B at equal priority | Establish order-sensitive fixture. |
| 15 | Q12: quote a line matching both | Observe A-then-B result. |
| 16 | U3 reversed: PUT identical rules B then A, equal priority | Change only upload order. |
| 17 | Q13: repeat Q12 | A changed result supports order sensitivity; an unchanged result alone does not prove stable ordering. |
| 18 | U3 priority: PUT B then A, but give A the lower numeric priority | Separate priority from upload order. |
| 19 | Q14: repeat Q12 | Compare Q12 and Q13 for ascending priority, subject to fixture discrimination. |
| 20 | U4: PUT one 10% rule with cap 5 | Establish cap fixture. |
| 21 | Q15: two price-100 lines with distinct SKUs | Per-line cap predicts 5 + 5; order cap predicts total 5 under these fixture semantics. |
| 22 | Q16: price-40 and price-100 lines | Nonbinding control and binding line reveal cap allocation. |
| 23 | U5: PUT an empty group followed by a valid matching 10% group | Establish D15 fixture. |
| 24 | Q17: baseline line | Compare U1: ignored empty group versus suppression/error. |
| 25 | U6: PUT a valid fallback rule plus a higher-precedence rule referencing an unknown field, with a distinguishable outcome | Use syntactically valid expression; record upload acceptance. |
| 26 | Q18: baseline line | If U6 accepted, distinguish fallback, unintended match and quote-time error. |
| 27 | U7: PUT a rule matching accepted code EX and postal prefix `012`, plus distinguishable fallback where supported | Establish D12/D18 fixture. |
| 28 | Q19: code EX, postal `01234` | Matching control. |
| 29 | Q20: code ` ex `, postal `01234` | Combined case and ASCII-space change. |
| 30 | Q21: code `ex`, postal `01234` | Isolate case. |
| 31 | Q22: code ` EX `, postal `01234` | Isolate trimming. |
| 32 | Q23: code EX, postal `012` | Prefix equality boundary. |
| 33 | Q24: code EX, postal `001234` | Leading-zero control: substring/numeric treatment versus prefix. |
| 34 | Q25: code EX, postal `01` | Shorter-than-prefix boundary. |
| 35 | U8: PUT known-good U1 | Establish state before invalid uploads. |
| 36 | U9: PUT U1 modified only to contain an unknown category | D22: record actual status and error. |
| 37 | Q26: repeat baseline quote | If U9 was rejected, check whether previous state survived, partially changed or cleared. If accepted, observe the new state instead. |
| 38 | U10: PUT U1 with one syntactically invalid match expression | Upload-time versus quote-time validation. |
| 39 | Q27: repeat baseline quote | Check state after U10, conditional on its response. |
| 40 | Q28: quote CA-QC with zero-quantity and positive lines | Recheck D21, line presence and order under recorded configuration. |
| 41 | Q29: same for DE-BY | Recheck D21 under recorded configuration. |
| 42 | Q30: same for US-TX | Recheck D21 under recorded configuration. |
| 43 | Q31: same for an approved nonexception jurisdiction | D21 control under recorded configuration. |
| 44 | Q32: repeat Q1 under J | Compare final state with Q1 and failed-upload observations. |
| 45 | R45: PUT captured original J configuration | Restore and record response; owner verifies out of band. |

For Q28–Q31, use valid addresses and positive controls, and record active rule versions. Skip a jurisdiction if read-only quotes or its configuration are unavailable. One result cannot establish behavior under every configuration. Skip unsupported fixtures and report the gap; do not interpret an error as a tax result. If an invalid upload unexpectedly succeeds, the following quote observes that state and does not establish rejected-upload atomicity.

## Triage and cutover

Classify each difference as tax amount, line identity/order, validation/state, wire format, volatile metadata, or environment/configuration mismatch. Preserve both artifacts and reproduce locally with the captured inputs and configuration. The legacy result is evidence, not automatically the desired policy: the tax owner and API consumer decide intended behavior, materiality and any intentional divergence. Fix confirmed port defects; add focused regression cases from the captured observations and rerun parity with a comparator that exposes the relevant difference. Do not normalize away unexplained mismatches.

Separately verify production rule migration against an approved inventory or snapshot, representative production configurations and downstream wire compatibility. Exercise deployment, rollback and monitoring in an appropriate environment, including configuration-version and tax-discrepancy alerts. Review generator ranges and surviving mutants for unresolved gaps. These activities are outside the 45 stand requests. Block cutover for unresolved material tax, state-loss or consumer-breaking discrepancies, unsuccessful restoration, or unverified production configuration. Assign an owner and deadline to remaining gaps; proceeding with an unresolved material risk requires explicit change-authority acceptance. A finite round cannot guarantee parity.
