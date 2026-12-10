# Final legacy tax-engine probe round

## Objective and evidence

Target parity with the legacy service, quirks included, unless the change owner approves a documented difference. The 1,812 matches establish agreement only for those recorded inputs under the comparator. D3, D12, D15 and D22 originate in the port team's interview-based design, not stand answers. Inspect each cited golden to see whether it actually separates the claimed decision from alternatives. Three examples each do not prove the mechanisms behind the D7 and D21 exception lists.

The 94% mutation score only challenges alternatives represented in the port; missing rules are outside it. Pairwise coverage omits raw order, line position, representation and group structure. Rapid invariants can hold for incorrect totals. The comparator sorts arrays, drops nulls, compares numbers by decimal value and ignores error messages and two headers: it cannot establish raw array order, absent versus null, numeric formatting or those diagnostics. Sorting does not necessarily remove duplicates; verify that empirically.

## Preconditions and method

- Obtain an isolated test jurisdiction/tenant whose uploads cannot affect the other teams. Preserve its original configuration and arrange restoration with the stand owner. If isolation and cleanup cannot be guaranteed, do not upload; escalate the shared-stand constraint and run only safe authorized read-only probes. Restoration HTTP calls count against the 50-request ceiling and replace the lowest-priority probes.
- Before the round, fill in complete bodies using the actual schema, supported match syntax, known-valid categories, exemptions, addresses and existing goldens. The status does not specify the wire schema or rule-combination semantics, so this plan deliberately does not invent them. Choose rates, caps and prices that make competing outcomes observably different; verify predictions locally. Use distinct SKUs to identify lines. If a distinction cannot be exposed, record it as unpinned or substitute a higher-value open question.
- Record exact request bytes, raw status, body, headers, timestamp, stand build and configuration identity, and available trace/logs. Compare the Go response both raw and through the existing comparator. Obtain build identity from the owner or response metadata: no extra HTTP call is budgeted. Before sending, record Go predictions and competing hypotheses, including “no opinion.”
- Offline, feed the comparator answer pairs differing only in array order, duplicate count, absent/null, numeric scale, error message and headers; record precisely which it merges. Audit which existing raw answers actually pin each decision. These checks do not consume stand requests.
- Run blocks sequentially after their uploads; all quote requests use independent orders. Stop a block if its upload fails: a rejection says nothing about quote-time evaluation. Count every HTTP attempt, including failures, retries, controls and cleanup. There are no free retries; sacrifice a lower-priority slot for one. Run the two controls at the beginning and end. If answers, build or configuration drift, quarantine affected results and investigate before drawing conclusions.

## Budget and requests

Exactly 50 HTTP attempts: four controls, four uploads and 42 quotes. Each numbered slot is one HTTP request. Tier A: 1–30 and 49–50; tier B: 31–40; tier C: 41–48. If the budget shrinks, drop C, then B, then the lowest-ranked A probes, retaining final controls and required cleanup. Uploads and their dependent quotes are a unit. Unused slots may be redirected to an unresolved discrepancy or a stronger separating question, never beyond 50.

**Controls, 1–2 and 49–50.** Replay two distinct already-answered read-only quotes on unchanged fixtures: an ordinary multi-line result and a known edge/error. Repeat exactly at the end. Compare with each other and historical raw answers; a historical change may be version or configuration drift.

**Fixture A, 3–15: rounding and representation.** At 3 upload a valid single-matching-rule configuration. Choose a rate and prices/quantities that produce exact positive half-cent ties with both even and odd preceding cents, and independently verify the unrounded arithmetic. Each remaining slot is a quote with other fields fixed.

| Slot | Probe and distinction |
| --- | --- |
| 4–5 | Ordinary category at even and odd ties: half-up versus half-even. |
| 6–7 | FOOD at the same ties: category exception versus general rounding. |
| 8–9 | BOOKS and KIDS_CLOTHING at a tie where half-up and half-even differ. |
| 10–11 | Two other valid categories at that tie: named list versus broader mechanism. |
| 12–13 | Same mathematical price as JSON number `1.00` and numeric string `"1.00"`: coercion and raw scale. Choose a sensitive rate. |
| 14–15 | Numeric strings `"1e0"` and `" 1.00 "`: exponent and whitespace parsing versus rejection. |

A formatting difference alone is not an amount difference. If the intended tie cannot be reached with supported values, select another valid price/rate and document it.

**Fixture B, 16–26: ordering, groups and unknown fields.** At 16 upload known-matching rules and groups plus a rule referencing a syntactically valid unknown field. Use supported selectors so each quote activates its intended subset. Choose effects that make ordering visible, and a later known rule as a sentinel. If supported semantics cannot expose order or distinguish skip, false and error, report the ambiguity rather than claim D3 or D9 resolved.

| Slot | Probe and distinction |
| --- | --- |
| 17–18 | Select each of two distinct-priority rules alone, establishing individual effects. |
| 19 | Select both: ascending versus descending or combined behavior. |
| 20–21 | Select equal-priority overlapping rules in two groups arranged in opposite rule order in the upload: stable order versus another tie-break. |
| 22–23 | Select comparable rules with an empty group before versus after the nonempty group: D15 and positional effects. |
| 24 | Unknown-field rule alone: no match versus error or default. |
| 25 | Unknown-field rule followed by sentinel: skip/continue versus abort; retain trace and error. |
| 26 | Valid matching rule followed by unknown-field rule: whether later failure changes a result. |

If selectors cannot express these comparisons in one upload, spend slots 22–23 or 20–21 on a replacement upload and quote, counting both, and identify the sacrificed comparison. Upload rejection cannot establish evaluation behavior.

**Fixture C, 27–37: cap, line position and structure.** At 27 upload a matching capped rule. Choose amounts such that two individually sub-cap lines exceed the cap together and one line exceeds it alone.

| Slot | Probe and distinction |
| --- | --- |
| 28–29 | Each of two distinct nonzero lines alone: baseline taxes. |
| 30 | Both together: per-line versus aggregate cap. |
| 31 | Same lines reversed: positional allocation and raw response order. |
| 32 | One above-cap line alone: confirm the cap is reached. |
| 33–34 | Same total base as one line and as two distinct lines: per-line versus aggregate rounding/cap. |
| 35–36 | Zero-quantity line before, then after a taxable line: retention, tax and position effects relevant to D21. |
| 37 | Duplicate a line with the same SKU: identity collision versus independent line treatment; inspect count and total. |

**Fixture D, 38–48: exemption, postal and field states.** At 38 upload a valid rule whose supported predicates make a known exemption and postal prefix affect nonzero tax. Use a valid exemption and prefix from existing fixtures and preserve other fields.

| Slot | Probe and distinction |
| --- | --- |
| 39–40 | Known exemption in canonical spelling and with changed case plus ASCII spaces: D12. |
| 41–42 | Same code surrounded by tabs and non-breaking spaces: Java trim/strip versus Go Unicode trimming. |
| 43–44 | Omitted exemptionCode and explicit null: binding and raw response differences. |
| 45–46 | Postal prefix alone and prefix followed by additional characters: exact versus prefix match. |
| 47–48 | Prefix embedded in a longer non-prefix string, then postal code as a JSON number: substring versus prefix and Jackson coercion versus rejection. |

If a numeric postal code is outside the published schema, it is a deliberate binding/error probe; rejection says nothing about matching.

## Interpretation and cutover

Label findings observed, inferred or hypothesis. For each mismatch save the minimal input, reference build/configuration, raw and normalized differences, decision ID and whether it flips an existing decision or reveals a new one. Separate observation from mechanism. In particular, D7 might reflect arithmetic stage or scale instead of category names; D21 might reflect filtering, position or configuration instead of a jurisdiction list. Check candidates against existing answers and change the port only when evidence forces a choice, or document an approved difference.

This budget does not cover D22's unknown-category upload, the three named D21 jurisdictions, every field state, all group permutations, negative values, precision limits, persistence/re-upload or every tax jurisdiction. Harvest reviewed mutation survivors and historical raw goldens before selecting substitutions. If safe read-only shadow traffic is available, compare raw responses and record its distribution and reference version; isolate any shadow side effects. An independently authored second model based only on the schema, documentation and goldens could expose structural disagreements, but is not assumed to exist.

Resolve high-impact amount, dropped-line and validation discrepancies or obtain explicit change-owner acceptance, with regression coverage and monitoring/rollback ready. If new decisions appear or essential hypotheses remain unseparated, report the residual risk and seek another authorized round or defer cutover. If all selected probes agree, report only that those probes agreed: this targeted sample does not estimate the production disagreement rate. A statistical bound requires independent sampling from a stated traffic distribution and a stated sample size.
