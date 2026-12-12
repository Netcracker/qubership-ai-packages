# Tax engine cutover · final legacy stand round

**Decision requested.** Run one round of up to **50 HTTP requests** against the shared legacy stand. Use legacy parity as the cutover baseline, including observable quirks. Record any intentional differences with the tax and API owners’ approval. The port team will review the answers and make the cutover recommendation before the three-week deadline.

## What the green results leave open

The 1,812 matches establish agreement on the recorded inputs under the current comparator. Array sorting hides output order. Dropping nulls merges explicit null and omission. Decimal-value comparison hides scale and numeric spelling and may hide a number/string distinction, depending on the implementation. Ignoring `$.error.message`, `X-Trace` and `Date` removes evidence that can help distinguish failure paths and runs.

| Green signal | What it can miss | Independent source for this round |
| --- | --- | --- |
| 94% mutation score, survivors reviewed | Alternatives absent from the port, such as filtering a line while assembling the response or resolving rule names at upload | HTTP schema, storage and serialization boundaries, prior mismatches and minimized surviving mutants |
| `rapid` invariants | Two engines can preserve a sum while rounding at different stages, dropping different lines, or applying different rules | Decimal arithmetic, tax rules, raw orders with a known taxable base and positive-quantity zero-tax controls |
| 100% pairwise coverage | Existing factors omit rule/group/line position, neighboring items, duplicated names, JSON token form, and upload/read state. Inspect how `exemption kind` and `priority class` are assigned | Literal fields and tokens from the API schema, expression grammar and captured requests |

### Decisions and evidence to challenge

The golden IDs below are evidence cited in [STATUS.md](STATUS.md). Retrieve their original inputs and answers to see which outcomes they actually distinguish. The design-doc rows come from interviews and have no cited legacy answer in the status. Treat them as inferred until a discriminating replay is found. The alternatives in the last column are hypotheses.

| Decision | Evidence and limit | Live alternatives to check |
| --- | --- | --- |
| D3 · ascending priority, upload order breaks ties | Design §4.2 | Sort within a group only, group order first, name/storage order, reverse order, or multiple contributing rules |
| D7 · half-up except half-even for `FOOD`, `BOOKS`, `KIDS_CLOTHING` | r4-17, r6-02, r8-33 support specific cases | Category table vs a common rule path or jurisdiction profile behind the three cases. Per-unit, per-line or end-of-quote rounding, or a decimal/binary intermediate that changes ties |
| D9 · unknown field makes a rule inapplicable | r5-11 reports one context | Upload rejection, runtime failure, rule-local abort, or a false or null operand. Operand and rule order can determine what is evaluated |
| D12 · trim and compare exemption codes case-insensitively | Design §5.1 | ASCII-space trim, Java `trim()`, Java `strip()`, Go Unicode trimming, or a binding/default path for absent, null and blank. Case handling may differ outside ASCII |
| D14 · cap per line | r3-40 reports one context | Per-unit, per-order, or shared rule/group cap. Equal amounts can conceal whose line consumed a shared cap |
| D15 · empty group ignored | Design §4.4 | Reject, truncate traversal, alter precedence, or evaluate and discard |
| D18 · postal code string prefix | r2-05 and r2-06 pin their spellings | Exact match, string prefix after coercion or normalization, or a pattern matcher with different anchoring |
| D21 · zero quantity kept with zero tax except in `CA-QC`, `DE-BY`, `US-TX` | r7-08, r8-12, r9-21 support the cited cases | Jurisdiction list vs a shared rule/profile. Early rejection, skipped calculation, or filtering after tax calculation. A broader filter may suppress positive-quantity zero-tax lines |
| D22 · unknown upload category rejected with 400 | Design §6 | Binding vs business validation, accept and ignore, partial commit, or reject with prior rules preserved |
| D25 · unit price as JSON number or numeric string | r1-02 supports its observed representation | Jackson coercion plus `BigDecimal` scale, floating conversion, or a lexical validator. Equivalent decimal values can take different paths |

Cluster the D7 and D21 exception lists before choosing payloads. For each listed category or jurisdiction, annotate its golden with rule/group, rule match/exemption path, line position, currency/profile if known, and which stage the answer observes. Replay the candidate general rules against those answers offline. Use a crossed case where surviving alternatives disagree. If a hypothesized distinction has no visible output, retain it as unresolved unless a trace can distinguish it.

## Prepare without spending stand requests

1. Recover the raw goldens, published request schema and valid expression examples. Use the existing 1,812 requests, the port-generated property cases, the reviewed mutation survivors, owners’ known quirks and any already-captured shadow pairs. Minimize unpinned high-impact survivor cases locally. Review recent port corrections and mark each as a changed choice or a newly discovered decision. Reuse captured shadow data only, with write effects isolated on any existing shadow path.
2. Count coverage from the raw requests independently of Go. Include token type and spelling, field presence, group and rule count, raw priority and ties, position, permutation, neighboring item kind, name reuse, physical lines and quantity, and request/configuration sequence. Look for missing pairs and triples involving order or neighbors, such as zero quantity × index × adjacent line kind or tie × group placement × upload order. Rank candidates by how many still-live alternatives each distinguishes, weighted toward wrong money, silent line loss and unintended rule changes. Replace a lower-value slot only with a candidate of equal or lower request cost and keep its controls.
3. Audit the comparator offline with synthetic response pairs that differ in exactly one aspect. Try line permutations, omission vs explicit null vs an empty array, `1` vs `1.00` vs `1e0` and `1` vs `"1.00"`, distinct error messages/statuses and header changes. Record the pairs it merges. As negative controls, deliberately reverse two distinguishable output lines and drop one marked line. Verify the raw check and permutation check report the planted differences. Verify a one-cent change is detected.
4. Prepare an exact manifest from known-good captures, with route, body, headers, fixture revision, predecessor and the Go prediction for each slot. The addresses, rule grammar and actual fixture bodies are absent from the status excerpt. Bind the symbolic fixture names below using the approved stand setup and validate payloads locally against the schema and Go. Predeclare the expected distinguishing result under each live hypothesis, including any case Go leaves unspecified. Use recognizable line markers and different, noncolliding amounts for winner, fallback and stacking outcomes. For each multi-line quote, verify the inputs are valid for the decision being probed and that the result allows each line to be identified. Keep potentially rejected tokens in individual requests where their rejection would mask other readings.
5. In parallel, have a teammate build a small independent model for the high-impact clusters using only the raw goldens, the format and the API/domain documentation. Keep the Go code, its decisions and its reports out of that work. Choose a different structure from the port, such as a staged interpreter that makes binding, rule traversal, decimal calculation and output filtering explicit. Compare the models locally over the raw factors above, shrink disagreements, and promote the highest-cost unpinned disagreement into a replaceable slot. The listed probes can run if the independent model is still in progress.

## Stand controls and comparison

Use owner-approved, disposable routing for every PUT. Reserve `R` for money and representation, `O` for order, `P` for expression order, and `K` for replacement and name collisions. Map these fixture labels to actual jurisdiction routes. Confirm that quote addresses route to the intended fixture and that writes cannot populate or evict other teams’ rules or caches. Use the real D21 jurisdiction semantics via independently scoped copies or approved read-only routes with known stable configurations. If a write fixture cannot be isolated, run only its probes that have suitable, already-installed read-only fixtures and log the remaining questions.

Run serially within each upload/quote sequence and confirm the served config revision using existing owner-provided metadata or logs. Use a known propagation window if needed and capture which revision actually served the quote where available. Arrange owner-managed disposal of the fixtures or budget any cleanup HTTP calls before starting. Count **every** stand request, including timed-out attempts, retries, version or config checks, setup and cleanup. Use build/deployment information available out of band and charge any necessary API requests to the discretionary slots or replace lower-priority probes. Move reserved setup/version calls to where they are needed and run any counted cleanup before the closing controls. If an upload fails unexpectedly, record its phase and skip its dependent quotes unless the quote is explicitly a read-after-rejection. A dependent slot spent on a retry still counts. Avoid overwriting any shared configuration.

For each slot, retain the exact request and raw response, HTTP status, headers, line count and order, field presence, money tokens and values, error code and text, legacy build ID, configuration revision, timestamp and trace ID. Capture available validation/rule traces and relevant existing state observations. Record the Go build and run the same sequence with isolated equivalent fixtures. Compare raw and through the existing comparator. Align per-line amounts by stable markers where possible and also compare ordered positions. Treat volatile header values as diagnostic and use the client contract to triage stable wire differences. When raw outputs coincide and traces are unavailable, report the unresolved alternatives.

## Request ledger

Each numbered slot is one request. **Q** is `POST /v1/tax/quote` and **U** is `PUT /v1/rules/{jurisdiction}`. All quantities are positive unless specified. Use the stand’s documented encodings for currency, rates and expressions. Proposed amounts below assume a two-decimal currency and a correctly configured 10% route. Check the manifest against those assumptions. The fixture alternatives are designed to make specific outputs differ, and the legacy answer decides which behavior is observed.

| Slots | Calls | Scope |
| --- | ---: | --- |
| 01–02, 49–50 | 4 | Opening and closing control replays |
| 03–09 | 7 | Rounding and caps |
| 10–22 | 13 | Rule/group order and evaluation |
| 23–28 | 6 | Zero quantity and response shape |
| 29–40 | 12 | Wire and binding boundaries |
| 41–46 | 6 | Validation, state and duplicate names |
| 47–48 | 2 | Discretionary follow-up or operational requests |
| **Total** | **50** | |

### Opening and closing controls

| Slot | Request and readout |
| --- | --- |
| 01 | **Q** · Replay r3-40, or a captured cap/ordinary-quote control with a confirmed current fixture revision. Check amounts and raw line shape. |
| 02 | **Q** · Replay r7-08, or a captured zero-quantity control with a confirmed current fixture revision. Check raw line count, ordered markers and total. |
| 49 | **Q** · Replay the exact request from 01 against the same fixture. |
| 50 | **Q** · Replay the exact request from 02 against the same fixture. |

Check the opening answers against the captured build/config and raw answers where available. Pause affected probes on unexplained opening drift. An unexplained opening-to-closing change in stable output or served build/config invalidates the affected comparisons until the drift is understood. Preserve closing controls when cutting optional probes.

### Money and aggregation

| Slot | Request and readout |
| --- | --- |
| 03 | **U R** · Install 10% rules for the three D7 categories and one documented ordinary category. Use distinct SKU selectors for two valid rule paths, both with the same effective rate. Pick the second path from the D7 provenance audit, or use an equivalent rate in a different rule group. Add a separately selected 10% rule capped at 0.60, and known-valid exemption and postal match branches for 29–40. Ensure the branches are independently selectable. |
| 04 | **Q R** · At quantity 1 on the first path, send unit prices `10.05` and `10.15` for each category, plus a nearby non-tie control if the fixture supports it in the same quote. Raw taxes are 1.005 and 1.015. At the lower tie, half-up yields 1.01 and half-even 1.00. At the upper tie both yield 1.02. Compare per-line tokens and amounts. |
| 05 | **Q R** · Repeat the lower tie for a listed and the ordinary category on the second path. Cross these two categories with their 04 results. A path-dependent result at a fixed category challenges the category-only explanation. If the only surviving path hypothesis is jurisdiction/profile, use a known equivalent second route if already available and comparable. |
| 06 | **Q R** · With the ordinary, uncapped rule, quote one line of quantity 2 at `5.05`. A single rounding of raw tax gives 1.01. Per-unit rounding would produce 1.02 under half-up or 1.00 under half-even. |
| 07 | **Q R** · Split 06 into two marked lines of quantity 1 at `5.05`, matched by the same rule. Compare both line taxes and the total. A whole-quote rounding gives 1.01 and a sum of half-up line taxes gives 1.02. Check the split preserves the taxable base. |
| 08 | **Q R** · Uncapped twin for 09. Use one line of quantity 2 at `4.00` and another of quantity 1 at `8.00`. Each has raw tax 0.80. |
| 09 | **Q R** · Select the capped rule for the same two bases. A 0.60 cap per line gives `[0.60, 0.60]` and total 1.20. A per-unit cap gives `[0.80, 0.60]` and total 1.40. A shared 0.60 order or rule cap instead limits the combined tax to 0.60 in this fixture. Read both line identities and amounts to detect allocation. |

### Rule structure, reachability and errors

| Slot | Request and readout |
| --- | --- |
| 10 | **U O** · Install SKU-selectable pairs of simultaneously matching rules with distinct names and tax amounts. Provide separate cases for unequal priorities uploaded high-number first, a tie within a group, a tie across groups, and unequal priorities across groups with the higher-number priority in the first group. A case matches only its intended rules. Pick rates whose individual and combined outcomes differ, for example 5% and 11% on 100.00. |
| 11 | **Q O** · Quote a marked line for each case from 10. Read winner vs combination, lower-vs-higher priority, and ordered response. |
| 12 | **U O** · Reverse the tied rules within their group and the tied groups in their independent case. Preserve names, rates, priority values and relative order of the unequal-priority controls. |
| 13 | **Q O** · Repeat 11 byte-for-byte. D3 predicts tie precedence follows the reversal and unequal-priority precedence stays fixed. Compare raw results for each pair. |
| 14 | **U O** · Insert an empty group before a contributing group in 12, with all other content and order held fixed. |
| 15 | **Q O** · Repeat 13 after the empty-group upload. Check rejection at 14, or unchanged amounts and order vs skipped or reordered rules at 15. |
| 16 | **U P** · Install a diagnostic rule with expression `G OR U`, where `G` tests a known field (for example, SKU equals `A`) and `U` is an unknown-field predicate adapted from r5-11. Give it a distinct known-good fallback rule. Add a separate earlier valid rule reached only by a marked SKU `EARLY` and give it a third distinct amount. If predicate tracing is available, use the trace of the known predicate as a sentinel for evaluation. Use grammar from the captures. |
| 17 | **Q P** · SKU `A`, so `G` is true and a short-circuit evaluator skips `U`. Read diagnostic amount, fallback, error and rule trace. |
| 18 | **Q P** · SKU `B`, so `G` is false and reaching `U` can change the outcome. Read no-match/fallback vs request error and trace for evaluated-and-discarded. |
| 19 | **U P** · Replace 16 on the same disposable route, changing only the operand order to `U OR G`. Record whether either upload rejects before evaluation. |
| 20 | **Q P** · Replay 17 verbatim on the new revision. A false operand can still let `G` win. A rule-local abort can fall back, and an uncaught failure can fail the quote. |
| 21 | **Q P** · Replay 18 verbatim on the new revision. Compare with 18 for order-dependent errors or fallback. |
| 22 | **Q P** · Use SKU `EARLY` with a false guard on the 19 revision. The distinctive amount confirms whether the earlier rule wins. Trace evidence of a later rule, predicate or swallowed error distinguishes eager traversal from stopping at the earlier rule when the amounts agree. |

### Zero quantity, position and response presence

Use the same ordered line shape in 23–26 with a known-valid address per route. Use `A, Z, E, B`, where `A` and `B` have distinguishable nonzero taxes, `Z` has quantity 0 and would otherwise match a taxable rule, and `E` has positive quantity with a known zero-tax result through exemption or a nonmatching rule. Match the relevant rule profiles where possible. Compare whether `Z` and `E` appear, their positions and tax tokens, and what contributes to the total. A matched profile across listed and unlisted jurisdictions lets the jurisdiction-only and profile-based hypotheses differ.

| Slot | Request and readout |
| --- | --- |
| 23 | **Q** · Mixed shape on `CA-QC`. |
| 24 | **Q** · Mixed shape on `DE-BY`. |
| 25 | **Q** · Mixed shape on `US-TX`. |
| 26 | **Q** · Mixed shape on a comparable unlisted jurisdiction from the captures. |
| 27 | **Q** · Repeat 23 with `Z, A, E, B`. Check whether moving the zero-quantity line changes line membership, order or money. |
| 28 | **Q** · Keep only the same `Z` on 23’s route. Read success/error, total, and empty array vs null vs absent lines. |

### Input representation

Use the same taxable base and route within each comparison. For exemption variants, anchor 29 to a recognized captured code that actually changes tax. For postal variants choose one approved route that accepts the two address spellings, with distinguishable tax for the `012` prefix, `123` prefix and fallback. If the ingress refuses one spelling, record the visible refusal and leave the masked match behavior open.

| Slot | Request and readout |
| --- | --- |
| 29 | **Q R** · Compare a known working exemption code to case-only, ASCII-space-padded and tab-padded variants on equivalent marked lines, if valid string spellings can be packed safely. Use the corresponding known taxable line as a fallback control. |
| 30 | **Q R** · Same exemption case with `exemptionCode` omitted. |
| 31 | **Q R** · Same case with explicit JSON `null`. |
| 32 | **Q R** · Same case with `""`. Compare 30–32 for defaulting, rejection, or a change in tax or response shape. |
| 33 | **Q R** · Compare a blank (ASCII spaces only) and a code padded with U+2003 EM SPACE against the applicable baselines. If either can abort the quote, use only the Unicode-padded variant here and use 47 for the blank if it still matters. |
| 34 | **Q R** · Numeric `unitPrice` token `10.05` as the taxable tie baseline. |
| 35 | **Q R** · Replace only that token with the JSON string `"10.050"`. |
| 36 | **Q R** · Replace it with the JSON string `"1.005e1"`. |
| 37 | **Q R** · Replace it with the JSON number `1.005e1`. Compare 34–37 for acceptance, tax and any stable lexical differences in the response. |
| 38 | **Q R** · Postal code `"01234"`, with prefix `012` and a suffix to distinguish exact matching from prefix matching. |
| 39 | **Q R** · Postal code `"1234"` on the same route, otherwise identical. Read which prefix applies when the leading zero disappears. |
| 40 | **Q R** · Replace the 39 postal token with numeric `1234`. Read rejection, matching the `123` branch, or accepting with fallback. |

Mark unqueried spelling classes in the handoff, including unsupported JSON carriers, larger magnitudes and signs, other Unicode whitespace and locale-specific case folding, any documented regex characters, and omitted/null postal or price fields when the contract allows those states. Use schema or recorded evidence to narrow their relevance.

### Upload validation and configuration state

| Slot | Request and readout |
| --- | --- |
| 41 | **U K** · Install two rules with distinct names and nonoverlapping matches, one valid category-constrained rule and one earlier valid rule with a recognizable rate. Provide a distinct fallback where supported. The rules live in the same group so 45 varies only identity. |
| 42 | **Q K** · Quote two marked lines, one for each rule. Record the baseline amounts and served revision, warming the same path used in 44 and 46. |
| 43 | **U K** · Attempt full replacement. Change the earlier rule to a known-valid different rate as a partial-write sentinel. Substitute only the category token of the later rule with an unknown category in the syntactic position covered by D22. Read status, error code/text, validation phase and revision metadata. |
| 44 | **Q K** · Repeat 42 after the attempted replacement, even if 43 rejected. Distinguish prior config, accepted-and-skipped rule, partial commit, and stale cached state with the amounts and served revision. If revision evidence is missing, report prior-state responses and possible staleness separately in the finding. |
| 45 | **U K** · From the complete 41 payload, change the later rule’s name to exactly the earlier rule’s name. Keep their independent matches and distinct rates. Read rejection vs acceptance and any identity diagnostic. |
| 46 | **Q K** · Repeat 42. Both matches with their original amounts support keeping both in the quote path. Only one surviving amount supports first/last retention. Use 45 status and served revision to distinguish duplicate rejection with prior state from successful retention of both. |
| 47–48 | **Up to two requests** · First fund required operational calls or cleanly repeat a high-impact contradiction with its control. If neither is needed and 45–46 ran, use **U K + Q K** to put the same duplicate names across two groups and repeat 42. Compare with 45–46 for group-local vs jurisdiction-wide identity. If an optional family is dropped, spend available slots only where they can close a recorded question. |

**Cut order.** The 38 must-run slots include both sets of controls, baseline and comparison requests for material money, priority, evaluation, line loss and validation state. If capacity falls, remove the ten should-run slots starting with 37, then 33, 40, 28, 22, 14–15 together, 27, and 45–46 together. The default uses of 47–48 are discretionary and drop first. Preserve any operational calls needed for safe cleanup. If a must-run request is infeasible, record the unresolved risk and its impact on the cutover gate.

## Results and cutover decision

Run preparation in week 1, execute the stand ticket as soon as fixtures are ready, and reserve the remainder of the three weeks for adjudication and Go regression runs. The manifest and call ledger belong with the ticket. For each disagreement record the smallest reproducer, request slot and golden ID if applicable, legacy build/config, raw legacy and Go answers, and the decision affected. Label evidence **observed**, inference with its assumption **inferred**, and remaining alternatives **hypotheses**. Classify each contradiction as a different value for an existing decision or a newly discovered decision. Change the Go model only when a legacy answer or an approved contract change warrants it. Replay affected goldens and add a focused regression that fails before the fix. Keep an HTTP-level case when binding, raw wire output or upload/read state is what failed.

Recommend proceeding when the opening and closing controls support a stable round, the must-run probes and available traces settle the production-relevant money, line membership, precedence and configuration-state alternatives, and every material discrepancy is fixed and replayed or explicitly accepted by the tax/API owners. If disagreement reveals a new rule, check its neighboring cases against existing captures or the allocated follow-up before relying on it. Hold the cutover recommendation for unexplained differences in amounts, dropped lines or applied configuration, or for unresolved control drift affecting those paths. Put skipped probes, unresolved observational ties and the affected traffic in the residual-risk record. Treat this targeted round as evidence for the selected cases only.
