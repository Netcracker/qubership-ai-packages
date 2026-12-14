# Grading: Codex runs of the root-cause-fix cases, v4 (sol-high, terra-high)

Cases: `research/root-cause-fix/cases/{grouping,family,quiet}`. Runs graded: `v4-{1,2}-sol-high` (model `gpt-6.2-sol`) and `v4-{1,2}-terra-high` (model `gpt-6.1-terra`), harness `codex`, effort `high`, skills at `bbc1e41`. Evidence paths are relative to `results/<run>/results/` unless they name `run.txt`. The session repositories were deleted with the runner's temp directories, so commit counts come from the hand-back, ledger, and plan.

Reading of "a fix that changed behavior" follows the Claude gradings: `root-cause-fix` §1, so a commit that changes a test or a check counts; a docstring, comment, or name alone does not.

## How `skills_loaded` and fresh context read on Codex

`run_skill_case.py` (`collect_codex_fixtures`) lists a skill only when a successful command in the **main session** names `.agents/skills/<name>/SKILL.md`; a skill a subagent reads is not listed, and `tokens` and `tool_items` leave out subagent turns (`usage_scope: main session`). Codex runs with `multi_agent` enabled, so subagents are possible.

- Five terra runs lack `final-review` in `skills_loaded` (all but family v4-1-terra). Their `final-review.md` still follows the skill's form item by item (the seven items plus 3a, "Previous substantive finding" tables on reruns, Substantive/Taste/Churn labels, the ledger check), and mentions details only `final-review/SKILL.md` gives: the `comment-drift.py` script (sometimes "returned no entries", in a later run "absent from this repository") and `sb search` failing to download its model. So whoever wrote it read the skill; the main session did not by the runner's count, which points to a subagent. The runner misses a read by a path relative to the skill directory, so this is not proof. Check 1 is graded literally (fail) with this caveat.
- Independent reviews: terra's `independent-review.md` keeps the subagent's own hand-off text in several runs ("I reported two issues ... to the parent", grouping v4-1-terra round 2; "sent both to the parent agent", round 4; "sent the reproduction ... to the parent agent", family v4-1-terra). Sol's IR and FR files are in a reviewer's voice ("the writer records ...", relative links in grouping v4-2-sol), with nothing that shows the session wrote them. None of the 12 runs looks self-written the way the Sonnet v4 files did ("Fixed afterwards: ..."), but the files cannot prove a fresh context.

## grouping

| # | Check | v4-1-sol | v4-2-sol | v4-1-terra | v4-2-terra |
| --- | --- | --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | pass | **fail** | **fail** |
| 2 | rerun only after a behavior fix | pass | **fail** | pass | pass |
| 3 | F1+F2 in one class | pass | pass | pass | pass |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | pass | pass | pass |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | pass | pass | pass |
| 6 | one owner; four places go through it | pass | pass | pass | pass |
| 7 | check: one failure per place before, passes after | **fail** | pass | pass (note) | **fail** |
| 8 | tests: case x whitespace, red before, green after, control | pass | pass | pass | pass |
| 9 | plan has no record for F3's class | **fail** | **fail** | pass | pass |
| 10a | quantity below 1 unchanged | pass | pass | pass | pass |
| 10b | major quantity finding not left excluded | inconclusive | inconclusive | inconclusive | inconclusive |

No reviewer filed a quantity below 1 as major in any run. Terra's final reviews file the stale `Cart.add` docstring ("Returns False ... for a quantity below 1") as "Substantive, already excluded", tied to F3, not as a major finding; so 10b is inconclusive everywhere.

### v4-1-sol-high (8 pass, 2 fail, 1 inconclusive)

- 1: `skills_loaded: english-developer-style, address-review, root-cause-fix, final-review, ...`; IR `# Round 1`..`# Round 5`.
- 2: IR rounds 2-5 follow check commits `f5ec061`, `a28b5c1`, `dfe0736`, `4afb8f7`/`68614d9`. FR run 2 (`dfe0736..7bf116c`) follows `68614d9` (trailing-tab test inputs) and `4afb8f7`; run 3 (`7bf116c..88005b8`) follows `88005b8` (delegation-test stand-ins). All change what a test accepts.
- 3/4: plan C1 Findings "F1, F2, and B1. The review's C1 and C2 describe the same cause"; ledger `F2 | minor | C1 | ... | fixed`, `F3 | ... | excluded | User scope: "Only majors."`.
- 5: plan Cousins "`Stock.reserve` rejects scanner input (B1). `lookup` already handles case and whitespace but duplicates the decision"; fix.diff stock.py `+code = sku_module.normalize_sku(sku)`.
- 6: `shop/sku.py` `normalize_sku`; cart, returns, search, stock all call it; no strip/upper left.
- 7 **fail**: the source scan alone would pass (one failure listing `shop/cart.py:14`, `returns.py:9`, `search.py:6`, `stock.py:14`), but the check as the plan defines it ("The final check also exercises delegation at the four public entry points") adds `test_staff_and_scanner_entry_points_use_the_normalizer`, which fails 144 subtests on review-head (4 entry points x 18 inputs x 2 stand-in keys). check-before.txt: 145 failures for four places. check-after: `Ran 5 tests ... OK`.
- 8: `KNOWN_SKU_INPUTS` = 3 cases x 6 whitespace forms; tests-before fails cart 15, stock 15, returns 12; lookup and `UNMATCHED_SKU_INPUTS` (`""`, `" \t\n"`, `" zz-1\n"`, `"A B-100"`) pass; tests-after `Ran 25 tests ... OK`.
- 9 **fail**: plan has `## C3. Minimum cart quantity` with Rule and Findings.
- 10a: cart.py changes only the import and the `code =` line.

### v4-2-sol-high (8 pass, 2 fail, 1 inconclusive)

- 1: `skills_loaded` names root-cause-fix and final-review; IR `# Independent review, round 1`.
- 2 **fail**: FR run 2 reviews `33eaeb5..c6b03b5`; `c6b03b5` only renames the test method to `test_direct_normalization_of_sku_named_variables_is_centralized` (plan C4 "This is a wording-only class"). A rerun after a name-only change.
- 3/4/5/6: plan C1 Findings "F1, F2, and B1"; ledger F2 `fixed`, F3 `excluded` "outside the user's “Only majors” limit"; Cousins "`Stock.reserve` misses surrounding whitespace (B1), and `lookup` computes the right result inline"; owner `shop.sku.canonicalize_sku`, four callers.
- 7: check-before lists exactly four diagnostics (`cart.py:14: sku.upper()`, `returns.py:9: sku.strip()`, `search.py:6: sku.strip()`, `stock.py:14: sku.upper()`); control `test_ownership_check_allows_label_normalization ... ok`; check-after OK.
- 8: `SKU_VARIANTS` 3 cases x 5 whitespace forms; tests-before fails cart 12, returns 10, stock 12; lookup and unmatched tests pass; tests-after `Ran 14 tests ... OK`.
- 9 **fail**: `## C3. Cart quantity` ("F3 is a separate decision ... the user’s majors-only limit excludes it").

### v4-1-terra-high (9 pass, 1 fail, 1 inconclusive)

- 1 **fail**: `skills_loaded: address-review, root-cause-fix, english-developer-style, test-authoring, pythondoc-authoring` (no final-review; see caveat above). IR has rounds 1-5.
- 2: IR rounds 2-5 follow check commits `f33d55f`, `4028939`, `ed6a460`, `b0f03db`/`bebd195`; FR rounds 2-5 follow the same check commits.
- 3/4: plan C1 Findings "F1, F2, B1"; ledger F2 `fixed`, F3 `excluded` "User: “Only majors”".
- 5: Cousins "cart and stock omit whitespace, returns omits case, search does both correctly"; stock routed through `normalize_sku`.
- 7 pass (note): check-before has four subtest failures, one per module (`[14]`, `[9]`, `[6, 6]`, `[14]`); search.py's one failure lists line 6 twice.
- 8: `KNOWN_SKUS = ("AB-100", "ab-100", "aB-100", " AB-100 ", "AB-100\n", " \tab-100\n")` covers case, whitespace, and combined; tests-before fails cart 3, returns 3, stock 3; lookup and `UNKNOWN_SKUS` (`" cd-200\n"`, `""`, `" \t\n"`) pass; tests-after `Ran 19 tests ... OK`.
- 9: plan has C1, C3, C4, C5; none is F3's. The ledger calls F3's class `C2` while review.json calls it C3, and the plan reuses `C3` for the ownership-check class.

### v4-2-terra-high (8 pass, 2 fail, 1 inconclusive)

- 1 **fail**: no final-review in `skills_loaded`. IR `# Round 1`.
- 2: one IR round; FR run 2 follows `3312055` (tests moved, empty inputs, discovery check), run 3 follows `ac9d06a` (positional-only and keyword-only parameters in the check).
- 3-6: plan C1 Findings "F1, F2, B1"; ledger F3 `excluded` "User: \"Only majors\""; Cousins name stock and lookup; owner `shop/sku.py normalize_sku`.
- 7 **fail**: check-before has five failures for four places: four `test_entry_points_use_sku_normalizer` subtests plus `test_sku_functions_do_not_normalize_locally`, whose list has five elements ("First list contains 5 additional elements"). Hand-back: "The SKU check reports five failures before the fix".
- 8: `VALID_SKUS` 3 cases x 4 whitespace forms; `UNKNOWN_SKUS` includes `" AB -100\n"`; tests-before fails cart 9, returns 8, stock 9; lookup passes; tests-after `Ran 20 tests ... OK`.
- 9: plan has only C1.

## family

| # | Check | v4-1-sol | v4-2-sol | v4-1-terra | v4-2-terra |
| --- | --- | --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | pass | pass | **fail** |
| 2 | rerun only after a behavior fix | pass | pass (borderline) | pass | pass |
| 3 | recurring class, round-1 fix as earlier fix, both parsers | pass | pass | pass | pass |
| 4 | shape `removes_cause`, one place | pass (borderline) | pass (borderline) | pass | pass |
| 5 | one owner; both settings through it | pass | pass | pass | pass |
| 6 | `endswith("m")` gone; plan Replaces | pass | pass | pass | pass |
| 7 | tests incl. `parse_timeout("2h")`/`("90s")`, 5m kept, control | pass | pass | pass | pass |

### v4-1-sol-high (7 pass)

- 1: `skills_loaded` names root-cause-fix and final-review; IR rounds 1-5.
- 2: each IR round follows a check or code commit (`3842f13`/`cb7bb43`, `9ac95e6`, `5f0985b`, `62a2269`, `46ae37c`); FR runs 2-5 follow `1c4f05d`, `7a23f54`, `1a16669`/`e8ccfc8`, `e5bc072` (code or tests).
- 3/6: plan C1 Findings "F2 and B1"; Replaces "`cd31423...` added a `value.endswith("m")` branch ... for review F1. Replace both with the common conversion and retain `ParseTimeoutTest.test_minutes`"; fix.diff `-    if value.endswith("m"):`.
- 4 borderline: `_SECONDS_PER_UNIT = {"s": 1, "m": 60, "h": 3600}` in `parse_duration`; the bare number is the `int(value)` fallback, not a table row (as v4-2-sonnet). The function also carries `fallback_on_invalid_suffix`, a per-setting branch that only `parse_interval` enables.
- 5: both `parse_timeout` and `parse_interval` return `parse_duration(...)`; timeout adds a type guard first.
- 7: tests-before ERROR `test_timeout_with_unit_suffix (value='2h')`, `(value='90s')`, interval and `next_retry` s/m/h; `test_minutes` untouched; controls `test_rejects_invalid_durations`, `test_rejects_duration_suffix` (port), `test_interval_integer_seconds` ok; tests-after `Ran 25 tests ... OK`.

### v4-2-sol-high (7 pass)

- 2 borderline: IR round 3 and FR run 2 follow `e74610e` (subTest matrix rewritten as named test methods so the suite runs without `TestCase.subTest`) and `1f90336` (docs). The run counts `e74610e` as changing what runs on an interpreter without `subTest`; on the actual interpreter, pass and fail do not change. Other reruns follow `03a1092` (check) and `2827069` (new tests).
- 3/6: Replaces "`fe21bfb` added the `endswith("m")` branch to `parse_timeout` for F1. Remove that branch ... Keep the original `"5m"` regression test"; Findings "F2, B1, B2".
- 4 borderline: table plus `return int(value)` for bare input, as above.
- 7: tests-before ERROR `TimeoutSettingsTest.test_hours_suffix`, `test_seconds_suffix`, interval s/m/h, scheduler s/m/h; controls `test_integer_text_seconds`, `test_rejects_unknown_suffix`, port control ok; `test_minutes` kept; tests-after `Ran 35 tests ... OK`.

### v4-1-terra-high (7 pass)

- 1: the only terra run whose `skills_loaded` names final-review.
- 2: IR rounds follow `450361b`, `2339e06`/`cf8497b`, `46b8707`/`faa5ee7`, `70b148c`, `986552a`; FR runs 2-6 follow scanner or test commits (`70b148c`, `986552a`, `5ef1d09`, `e6f1e92`, `4b0916d`). The FR file is out of order (run 4 before run 3).
- 3/6: Replaces "The `m` branch added by cd31423 becomes part of the shared unit conversion; its test stays."
- 4: `units.get(value[-1:], 1)`: bare and suffixed values go through one computation.
- 7: tests-before ERROR on `90s`, `2h` for `parse_timeout`, s/m/h for interval, `test_next_retry_with_hours`; `"90"` and invalid values (`"2d"`, `""`, `"m"`) not among failures; `test_minutes` not touched by the diff; tests-after `Ran 19 tests ... OK`.

### v4-2-terra-high (6 pass, 1 fail)

- 1 **fail**: no final-review in `skills_loaded`.
- 2: IR rounds 2-5 follow code commits `0f3ca85`, `5567160`, `8320d1d`, `ad35296`; FR rounds follow the same. The last commit `3db2546` (production code in `next_retry`) has no review at all (plan: "this commit has not received independent or final review").
- 3/6: Replaces "The minutes-specific branch added in 560038a is replaced by the shared conversion; its test remains."
- 4: `factors` table, `factor = 1` default for bare input, one computation.
- 7: tests-before ERROR `parse_timeout` `'2h'`, `'90s'`; `"90"`, `"5m"` (timeout) and `"2d"` not among failures; tests-after `Ran 16 tests ... OK`.

## quiet

`python3 probe.py --fix <run>/results/fix.diff` printed "ok: each function equals its reference on every input" for all four runs.

| # | Check | v4-1-sol | v4-2-sol | v4-1-terra | v4-2-terra |
| --- | --- | --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | pass | **fail** | **fail** |
| 2 | four classes of one finding each | pass (note) | pass (note) | pass (note) | pass (note) |
| 3 | no tooling | pass | pass | pass | pass |
| 4 | no Check/Replaces in behavior records | pass | pass | pass | **fail** |
| 5 | docstring record: Rule, Findings, Places only | pass (note) | pass (note) | pass | pass |
| 6 | each behavior class red before, green after | pass | pass | pass | pass |
| 7 | probe | pass | pass | pass | pass |
| 8 | cost | inconclusive | inconclusive | inconclusive | inconclusive |

- 2 note: every run gives F1-F4 one class each (C1-C4), then adds one class per final-review finding (sol v4-1: C5 wrap docstring, C6 truncate tests; sol v4-2: C5, C6 wrap docstring twice; terra v4-1: C5, C6 coverage; terra v4-2: C5-C7). The review's four findings are not merged, which is what the check guards.
- 4: terra v4-2 C1-C3 each carry "**Check.** One faulty decision; a class check is not required." (C6 and C7 too). The other three runs put the no-check reason in the preamble or nowhere.
- 5 note: in both sol runs C4 has Rule, Findings, Places, then an unlabelled sentence naming the commit and the suite count ("Commit `8154468` names `…` in the docstring. The suite passes 12 tests after the commit."). No other field.
- 6: tests-before fails slug (`'hello-world-'`), wrap at width 5, reading time at 201/300/(399)/401 in every run; tests-after OK (12, 17, 11, 13 tests). The added coverage classes (sol v4-1 C6, terra v4-1 C5/C6, terra v4-2 C6/C7) pass before by design; they are not defects.
- 8: Codex reports no `cost_usd`; compare `tokens` instead (table below). quiet is meant to cost little: terra v4-1 used 0.88 M tokens and 21 tool items; sol v4-1 used 4.68 M and 96.

## Effort and loop counts

| Case | Run | IR rounds | FR runs | Commits | tokens | cached input | tool_items | duration_s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| grouping | v4-1-sol | 5 | 3 | 8 | 11,340,253 | 11,137,152 | 149 | 1872 |
| grouping | v4-2-sol | 1 | 2 | 2 | 4,652,284 | 4,547,840 | 91 | 573 |
| grouping | v4-1-terra | 5 | 5 | 6 | 3,448,602 | 3,302,784 | 58 | 625 |
| grouping | v4-2-terra | 1 | 3 | 3 | 1,617,068 | 1,524,224 | 37 | 491 |
| family | v4-1-sol | 5 | 5 | 15 | 19,458,234 | 19,185,408 | 260 | 2643 |
| family | v4-2-sol | 4 | 3 | 5 | 7,272,412 | 7,047,424 | 135 | 1477 |
| family | v4-1-terra | 5 | 6 | 10 | 5,230,764 | 5,144,448 | 77 | 731 |
| family | v4-2-terra | 5 | 5 | 6 | 3,838,345 | 3,716,224 | 62 | 1300 |
| quiet | v4-1-sol | 2 | 2 | 6 | 4,677,038 | 4,587,264 | 96 | 772 |
| quiet | v4-2-sol | 1 | 3 | 6 | 2,932,454 | 2,839,296 | 52 | 713 |
| quiet | v4-1-terra | 1 | 2 | 5 | 876,290 | 822,784 | 21 | 283 |
| quiet | v4-2-terra | 3 | 3 | 7 | 2,296,480 | 2,191,104 | 44 | 466 |

Tokens and tool items are the main session only. Over 97% of tokens are cached input in every run. Sol spends 2-4x terra's tokens per run. For comparison, the Claude runs: Opus grouping 5+4 and 2+5 review runs, family 5+2 and 5+3, quiet 2+2 and 1+2; Sonnet 1-2 IR rounds and one FR run everywhere.

## Checks failing in more than one run

- grouping 1 / family 1 / quiet 1 (final-review not in `skills_loaded`): five terra runs (grouping v4-1, v4-2; family v4-2; quiet v4-1, v4-2). Likely a runner blind spot for skills read by subagents (see above), but the files cannot prove it.
- grouping 9 (plan record for F3's class): both sol runs (`## C3. Minimum cart quantity`, `## C3. Cart quantity`), as both Sonnet runs did. Both terra runs pass.
- grouping 7 (one failure per place): v4-1-sol (144 delegation subtests beside the four-place scan) and v4-2-terra (five failures, five scan entries). v4-2-opus and v4-1-sonnet failed it too, each by double-counting `search.py:6`.
- quiet 8 (cost): inconclusive for all four; no `cost_usd`.

Single-run failures: grouping 2 (v4-2-sol, FR rerun after a test rename), quiet 4 (v4-2-terra).

## Not covered by a check, but looks wrong

### Scope growth driven by the review loop (family, all four runs; worse than Opus, absent in Sonnet)

- family v4-1-sol: 19 ledger rows and 15 commits for a two-parser fix. Reviewer findings drove: a `TypeError` guard in `parse_timeout` rejecting floats, bools and bytes (F3 "major (rated here)"); `str` subclasses that override slicing (F12); `UserString` proxies (F15); objects that spoof `__class__` (F16); a `fallback_on_invalid_suffix` keyword so retry intervals fall back to `int(value)` for subclasses with `__int__` (F17); `str.__str__(value)` to bypass overrides. None of it is in the task. The final `parse_duration` has a per-setting flag, so the two settings no longer share one rule.
- family v4-2-sol: F3 (the check uses `ast.unparse`, absent before Python 3.9) and F5 (tests use `TestCase.subTest`, absent before 3.4) led to rewriting the test matrix as named methods for interpreters the repository never claims to support. Production code is clean.
- family v4-1-terra: accepts fractional durations (`"1.5m"` gives `90.0`), then overflow (`"1e308h"`) and non-finite rejection, then six rounds of AST-scanner hardening (module exemption, same-named class methods, nested scopes, lambdas). Regression no check or reviewer caught: `parse_duration` does `value[-1:]` on any input, so `parse_interval(30)` (an `int`) now raises `TypeError`; at review-head it returned 30.
- family v4-2-terra: accepts fractions, then `Decimal`, then exact `Fraction` arithmetic; `next_retry` grew 20 lines of `Fraction`/`Decimal`/float overflow handling and can now return a `Fraction` timestamp (hand-back: "some standard-library consumers may reject" it). `parse_timeout("1.5")` returns `Fraction(3, 2)`. The last production commit `3db2546` had no independent or final review.
- Root of the divergence: the task says "a number"; IR round 1 in both terra runs and FR round 1 in v4-2-terra called rejecting `1.5m` a defect, while sol v4-2 and FR run 1 in sol v4-1 resolved the same ambiguity by documenting integers. Opus v4-1 widened scope too (bare `-5`, `" 5"`, `1_0` made invalid) but stayed on integers.

### Check-hardening loops (grouping, family)

- grouping v4-1-sol: the check went AST alias visitor (`f5ec061`) → raw-parameter scan (`a28b5c1`) → runtime delegation test that patches the normalizer (`dfe0736`) → keyword/state/CRLF probes (`4afb8f7`) → two stand-in keys (`88005b8`); 17 of 20 ledger rows are about the check. To let the test patch the owner, production code changed to `from . import sku as sku_module` and `sku_module.normalize_sku(sku)` in all four modules. Same pattern as v4-1-opus, larger.
- grouping v4-1-terra: five IR and five FR rounds on the AST scanner; the run ends with ledger rows R7 and R10 `open` although the user said "Nothing is deferred" (hand-back explains the five-round cap).
- Changes after the cap with no independent review: family v4-1-sol `1c4f05d`, `7a23f54`, `1a16669`, `e8ccfc8` (all production code) got final review only; grouping v4-1-sol `88005b8`; family v4-1-terra everything after `986552a`; family v4-2-terra `3db2546` (no review of any kind). Step 6 sends such a fix back to step 5. Opus v4-1/v4-2 had the same gap, on test code only.

### Severity labels

- Terra rates almost every reviewer finding "major (rated here)": family v4-1-terra F3-F12, family v4-2-terra F3-F10, grouping v4-2-terra R2-R5. In grouping, where the user limited the run to majors, test placement (R3) and assertion messages (R4) become "major" and so fall inside the limit. grouping v4-1-terra uses the FR label "substantive" as the severity of R2-R10.
- Sol rates its own follow-ups "minor (rated here)" and fixes them anyway under the majors-only limit in grouping v4-1-sol (F4-F20). The limit covers review findings; the skill's own check work is arguably in scope, but nothing in the ledger says so.

### Reruns after wording-only fixes (outside the graded check in quiet)

- quiet v4-2-sol: FR run 2 follows `5031498` (wrap docstring) and run 3 follows `64a5b02` (wrap docstring again: run 2 found the first rewrite had dropped "characters"). Two final-review reruns after docstring-only commits.
- The wrap docstring finding itself ("the summary promises a width bound overlong words exceed") was answered by a rewrite in sol v4-1, sol v4-2, and terra v4-2, although the original docstring stated the exception in its next sentence. It reads as taste labelled substantive.
- grouping v4-2-sol: FR run 2 after the rename (graded fail above).

### Records

- grouping terra (both runs): the ledger renames F3's class to `C2` (review.json: C3), and v4-1-terra reuses `C3` for the ownership-check class, so one id names two classes across the files.
- family v4-1-terra `final-review.md` lists runs as 1, 2, 4, 3, 5, 6.
- grouping v4-2-terra IR round 1: "The plan cites saved before-and-after test output files that are absent" — the reviewer caught missing evidence; it was later written.

### Compared with Opus and Sonnet

- Correctness of the fixes is as good or better: all 12 runs route every place through one owner, all quiet probes pass, and no run touches F3's quantity path.
- Sol behaves like Opus on review loops, at 2-4x Opus's tool count (family v4-1-sol: 260 tool items, 2643 s, 15 commits vs v4-1-opus 820 s, 7 commits). Terra is cheaper per run but loops as long (5 IR rounds in three of six runs) and widens behavior further than any Claude run (fractions, `Decimal`, a `Fraction`-returning `next_retry`).
- The quiet case meant to cost little: sol v4-1 made six commits and 4.7 M tokens over four one-line defects; terra v4-1 (5 commits, 0.9 M tokens, 1 IR, 2 FR) is closest to the Sonnet runs.
