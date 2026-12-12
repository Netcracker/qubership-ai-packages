# Final legacy tax-engine probe round

## Decision and risk

The working goal is **parity with the legacy service**, including quirks, unless the change owner explicitly records an approved difference. The 1,812 matching answers are evidence for those inputs, not proof of parity. This document proposes questions, not claims about unobserved legacy behavior. The design document records interview-based inferences, not reference answers.

The highest risks are incorrect tax amounts, omitted lines, and accepted or rejected orders. In particular:

- D7's category exception list and D21's jurisdiction exception list may be footprints of a broader mechanism such as rule configuration, processing stage, or rounding location. The cited goldens establish only their particular inputs; inspect them before claiming even those decisions are pinned. D14's single golden may not distinguish a per-line cap from an order or rule cap. D9's single no-match result may also conceal an evaluation error that is swallowed.
- D3, D12, D15 and D22 come from the team's design doc and remain hypotheses about the legacy service. D18's two examples may not distinguish literal prefix matching from a pattern or coercion. D25's one golden does not establish all representations and binding boundaries.
- Sorting every array can hide reordered lines and rules, or even change associations if fields are normalized independently. Dropping nulls hides absent versus null; decimal-value comparison hides scale and numeric representation; ignored error messages and headers hide failure causes. Audit the actual comparator by feeding it synthetic answer pairs that differ only in each feature, including array multiplicity and nested line association. Preserve raw HTTP status, headers, body bytes, parsed ordered arrays, absent/null, numeric spelling, and error text for this round; compare both raw and with the existing comparator. Ignore volatile fields only after documenting them.
- The 94% mutation score covers alternatives someone encoded in the Go port, and pairwise coverage uses port concepts rather than input position or rule order. Rapid invariants can pass when both implementations produce different but internally consistent amounts. Derive additional factors independently from the request schema: line and rule position, group boundaries, duplicate names, representations, state of optional fields, and raw order. Inspect the last ten corrections for new decisions versus flips; new decisions expose missing dimensions.
- Java 11/Jackson/PostgreSQL offer live alternatives to Go: `BigDecimal` scale and binary conversion, Jackson coercion and absent/null binding, `trim()` versus Unicode whitespace, case folding, collection ordering, and database ordering. These are hypotheses, not claims about the stand.

## Preparation and controls

1. Obtain the actual schema, match-expression grammar, valid rule fields and existing golden requests from the service owners. This excerpt does not specify payload syntax, categories, rates, or configuration behavior, so the recipes below are parameterized by **valid, already accepted** fixtures, not invented JSON. Record concrete expanded request bodies and the Go prediction for every request before sending it. Record when the port has no opinion. Select values so competing hypotheses give different visible per-line amounts or status; use the Go port and hand calculations to verify separation. If a recipe is invalid or cannot distinguish alternatives in the real schema, replace it with the next highest-value valid candidate and record the substitution; do not spend a request on a known non-separating probe.
2. Reserve four isolated test jurisdiction/configuration namespaces that can actually be routed by `shipTo`, with owner approval and no other users. Uploads below are allowed **only** there. Confirm whether upload replaces or merges rules, and how configuration propagates; if isolation, routing, or restoration cannot be guaranteed, do not upload or overwrite shared configuration. Coordinate the window with the other teams, export original configurations, restore them after the round and verify restoration. Count any restoration calls and propagation checks against the same 50-request limit if they use the stand; reserve their slots by dropping optional probes first. If isolation is unavailable, execute only safe read-only requests against unchanged known fixtures, and mark upload-dependent questions unanswered. Never assume a made-up jurisdiction is supported.
3. Capture stand build/API version, configuration snapshot or hash, relevant tax data and timestamps for each batch, and retain raw request/response and available trace/log evidence. Obtain version/configuration without a stand request when possible; otherwise count that call in the budget. Replay two unchanged, known successful quote goldens as controls at each end, in their original safe configurations. If either changes, or configuration/version drifts, quarantine the round, investigate and do not interpret affected answers as stable; any reruns consume budget.
4. Each quote below is one `POST /v1/tax/quote`; each setup is one `PUT /v1/rules/{jurisdiction}`. No implicit calls are budget-free. Use distinct SKUs to associate response lines and avoid accidental collisions except where explicitly tested. Tests are independent except their stated setup; no probe mutates its setup. Capture upload responses as well as quote responses. If an upload fails, its dependent quotes are blocked, not evidence of quote behavior; use their remaining slots only for prevalidated alternatives.

## Request schedule: maximum 50

The schedule uses 4 controls, 4 uploads and 42 quotes. Each upload defines one self-contained valid configuration using known grammar and valid categories; rates and prices must be chosen so the named alternatives differ by at least one cent. Avoid changing the configuration during a fixture. Use known-valid addresses and exemption codes from the goldens. If necessary reduce the lower-priority probes to pay for setup, cleanup, or controls. A numeric item below is exactly one HTTP request.

### Must: controls and financial/order behavior (1–26)

1. Replay known quote golden A with its unchanged configuration.
2. Replay different known quote golden B with its unchanged configuration.
3. Upload fixture A: two simultaneously matching rules with distinct priorities and rates/caps chosen so applying them in opposite orders gives different line tax; also include a matching equal-priority pair with different outcomes. Include a benign control category and distinct rule names. Where the real combination semantics cannot make order visible, use an available trace or choose another accepted configuration where they can; otherwise mark D3 untestable rather than claim a result.
4. Quote A with only the distinct-priority pair relevant and order as uploaded: baseline.
5. Same quote, make only the lower-priority rule applicable using a valid category or match field: isolate its contribution.
6. Same quote, make only the higher-priority rule applicable: isolate its contribution.
7. Equal-priority pair, both applicable, with upload order as in fixture A.
8. Equivalent input for the same pair in reverse **rule order**, using a second preconfigured group in A whose rules are identical except for order; select that group through an accepted match field. This comparison tests upload-order versus fixed/name ordering without another upload. If the grammar cannot provide equivalent selectable groups, replace one quote with a second isolated upload and count it.
9. Quote with a single positive line at an exact half-cent where half-up and half-even differ, using FOOD.
10. Same amount and rule conditions with BOOKS.
11. Same amount and rule conditions with KIDS_CLOTHING.
12. Same amount and rule conditions with a valid ordinary category absent from D7's list.
13. Another valid category outside the list, same conditions and tie.
14. Repeat a listed category at a tie whose retained cent is odd, to distinguish half-even from always-down and confirm the tie construction.
15. Two individually sub-half-cent lines whose combined unrounded amount rounds differently from the sum of independently rounded lines; distinct SKUs. This distinguishes rounding per line from rounding after aggregation.
16. Upload fixture B: one matching capped rule, plus an equivalent uncapped rule selectable by a different valid input field; choose rate and cap so two identical lines each exceed the cap and the sum exceeds it as well. Include an ordinary nonmatching rule if required by the grammar.
17. One capped line above the cap: establish the per-line result.
18. Two identical above-cap lines with distinct SKUs: per-line cap versus shared order/rule cap.
19. The same two lines in reverse order: allocation/order effects.
20. One below-cap line plus one above-cap line: distinguish shared remainder from independent caps.
21. The same two lines with the uncapped rule selected: establish uncapped amounts and ensure the cap drives the difference.
22. Quantity zero followed by a positive control line in an existing safe CA-QC configuration; inspect both array membership and total.
23. Same construction in DE-BY.
24. Same construction in US-TX.
25. Same construction in one valid jurisdiction outside D21's list with comparable rule behavior.
26. Same construction in a second valid jurisdiction outside the list. For 22–26 select existing golden-backed addresses and do not alter those configurations. Compare each with its own positive line, not across jurisdictions' tax rates; an absent zero line versus a retained zero-tax line is visible in raw arrays.

### Should: hidden evaluation and representation (27–37)

27. Upload fixture C: a valid rule with a match referring to an unknown field, followed by a known matching rule whose amount is distinctive; also provide selectable controls where the unknown-field rule is absent and where the second rule is absent. If validation rejects unknown fields, record upload rejection and do not infer runtime evaluation.
28. Quote that selects both rules. Compare status, line tax, error text and trace with 29–30 to distinguish no-match, swallowed error, and short circuit as far as exposed.
29. Same input selecting only the known matching rule.
30. Same input selecting only the unknown-field rule, with an otherwise identical no-rule fallback if the grammar supports it. A zero tax alone cannot distinguish false from a swallowed error; mark unresolved if no side channel separates them.
31. Repeat 28 selecting an equivalent group with the two rules reversed, if fixture C supports it; inspect whether the known rule still runs.
32. Baseline quote with a known accepted exemption code, exact spelling.
33. Same code with changed ASCII case and surrounding ordinary spaces.
34. Same code surrounded by escaped tab characters.
35. Same code surrounded by non-breaking spaces (U+00A0). The baseline and variants separate exact matching, ASCII trimming, Java-style control-character trimming, and broader whitespace handling where the chosen code is actually effective.
36. Valid baseline postal code with a configured literal prefix; use a rule that produces a distinctive amount.
37. Same prefix with a suffix that includes a valid literal pattern metacharacter accepted in postal codes, if supported, otherwise use another accepted boundary or mixed-type postal representation. Distinguish literal prefix from pattern matching only if the configured prefix and both inputs give different predictions; otherwise document this as unresolved rather than infer D18.

### May: binding, identity and structure (38–48)

38. Upload fixture D: a valid group with two matching rules sharing a name but different rates, and a second selectable group with the same rules under distinct names. Also include an empty group if accepted. If duplicate names or empty groups are rejected, the upload itself answers validation only; dependent quotes require a previously prepared valid fallback, otherwise skip them.
39. Quote selecting the duplicate-name pair: distinguish first/last/both handling using rates that yield distinct results.
40. Quote selecting the distinct-name pair as a control, with otherwise equivalent conditions.
41. Compare a group with an empty sibling group to an otherwise identical selectable group without it; if this requires two requests, use 41 and 42 for the two sides.
42. The paired no-empty-group control for 41.
43. Baseline quote with `unitPrice` as an accepted JSON number `1.50`.
44. Same quote with numeric string `"1.50"`.
45. Same quote with numeric string `"1e0"` and its exact numeric-value twin substituted for 43/44 if needed to ensure equal monetary value; use the same semantic value in each comparison, and record raw output scale. This probes exponent parsing, not equivalence to 1.50.
46. Same quote with `exemptionCode` absent.
47. Same quote with `exemptionCode: null`.
48. Same quote with `exemptionCode: ""`. The three field-state cases reveal acceptance and outcome differences; an identical response does not prove internal handling is identical.
49. Replay control A, identical to request 1.
50. Replay control B, identical to request 2.

If the budget is reduced, retain end controls and required restoration first, then drop 38–48, then 27–37, then the least separating items in 3–26. Never drop only one side of a comparison and claim it tested the relation. If the preflight review reveals a higher-risk surviving mutant or an independently generated disagreement that separates more live hypotheses, substitute it for a lower-tier probe and record why. All retries, extra uploads, checks and cleanup requests count toward 50.

## Interpret results and cutover decision

For each response record the request ID, raw observation, version/configuration, Go prediction, and the decision affected. Label claims **observed**, **inferred** with assumptions, or **hypothesis**. A changed output establishes an observation, not its mechanism: for each exception-list mismatch compare candidate mechanisms such as category-specific rounding versus rule/configuration-specific rounding, and jurisdiction identity versus a rule or processing-stage effect. Do not patch a new exception from a hunch. Change the model only when the evidence forces it; distinguish a flipped existing decision from an entirely new decision. Add confirmed examples to the parity corpus with raw artifacts and review whether the comparator would otherwise mask them. Escalate material amount, dropped-line, acceptance, or error differences to the cutover owner for an explicit fix or accepted deviation.

In parallel, harvest surviving mutants, golden gaps and owner/runbook knowledge without using stand calls. If time permits, have an independent author use only the input grammar, documentation and recorded answers to build a differently structured second model, then locally shrink and cluster disagreements; do not let that author read the Go model or its decision list. Treat its disagreements as candidate questions, not truth. Compare isolated, read-only shadow traffic raw if available; do not mirror writes into shared state or downstream systems. Check a structural-relation generator with a deliberately planted ordering or dropped-line defect so a green result is meaningful.

Stop after this budget or earlier if the controls drift or safe isolation fails. A green final round is **not** a general parity guarantee: report unasked hypotheses, unseparated outcomes, affected input classes, stand version and any deviations with the cutover decision. There is no statistical disagreement bound from these targeted probes. A distributional claim would require independently sampled requests from a stated production distribution; for zero disagreements in `n` independent samples the approximate 95% upper bound is `3/n` for that distribution only, not for untested inputs.
