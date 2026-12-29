# Improving the `test-authoring`, `final-review`, and `adversarial-code-review` Skills: Hypotheses, Paired A/B Validation, and Testing the Maintainer's Hypothesis

## Key Findings

1. **5 of 10 pre-registered hypotheses (`H01`, `H02`, `H03`, `H06`, `H09`) were tested** across **54 isolated runs** of fresh agents (`24` Opus 5.6 medium + `30` Neon high; another `1` Opus + `1` Neon were spent on blind grading of 22 review reports, for a total of `25` Opus and `31` Neon). All 54 runs completed successfully, and production code in V1/V2/V3 was untouched (`32/32`).
2. **The maintainer's hypothesis (diff coverage + diff mutation = 100% on the backend) is partially confirmed, and produced an unexpected result on volume.** On Go (`qubership-authz-agent` PR `#175`, `mutago`) and Java (`cribro` PR `#41`, PIT + JaCoCo), all 12 runs across all three arms (`mut_only`, `ta_base`, `ta_H03`) reached **100% diff coverage**, **100% diff mutation kill** (`32/32` in Go, `31/31` in Java), and `0` mocks. Contrary to expectations, however, **the arm without the skill (`mut_only`) wrote the most lines in 4 of 4 cells** (`710` lines total vs `523` for `ta_base`, `-26.3%`, and `468` for `ta_H03`, `-34.1%` vs `mut_only` and `-10.5%` vs `ta_base`). The reason is that a mutation gate with no upper bound and without the rules of §4/§7/§9 does not stop Neon from writing bloated tests (`209` lines in Go, `262` in Java), and our reproducible probes confirm three blind spots of a pure mutation criterion (an unhandled specification case yields `0` mutants; a test that bypasses the real `fetcher.get` wiring kills `100%` of `mutago` mutants; a redundant check produces a surviving mutant that is better removed from the code).
3. **`H09` (`adversarial-code-review`, section *Verification and documentation*) is confirmed on severity calibration and `undecided` on raw recall (ceiling effect).** On positive PRs (`ACR1` TS, `ACR2` Go), all runs found both defects (`100%` recall in both arms, `100%` agreement between blind judges Opus and Neon), but **exact `blocking` vs `non-blocking` calibration was achieved by `3/3` runs of `acr_H09` vs `0/3` for `acr_base`**: the base skill lumped test bloat into `blocking` in `ACR1` (`2/2`), and downgraded bypassing `fetcher.get` to `non-blocking` in `ACR2`. On the clean control Go PR (`ACR3_quiet_go` with an acceptable `httptest.NewServer`), `acr_H09` returned `APPROVE (0 blocking)` on both models (`0%` false blocks).
4. **`H06` (`final-review`, Item 2: edited/removed expectations) is refuted on raw recall for small diffs (100% ceiling) and confirmed on structured reporting with `0%` false positives.** On small diffs (`FR1` TS, `FR2` Go), both `fr_base` and `fr_H06` found `100%` (`6/6`) of silently weakened expectations and deleted tests. The difference is in explicit auditing: `fr_H06` produced an explicit list of changed expectations or `Edited expectations: none.` in `6/6` runs (`100%`) (vs `0/6` for `fr_base` per the Neon judge) with **`0/6` false positives** on quiet cases (`FR3` setup-only and `FR4` explained behavior change).
5. **`H01` (`test-authoring` §4: marginal value of a case) and the Study 2 confounder are `undecided` (weak positive signal below the `-15%` threshold).** Across all `4/4` cells (`M10`/`M40` × Opus/Neon), `ta_H01` reduced line count with no defect loss (`1 317 → 1 146` lines, **`-13.0%`**, tests `71 → 67`, `-5.6%`, defects **`16/16 → 16/16`**), removing **`73.4%`** of the line increase added by the skill over `noskill` (`1 084 → 1 317 → 1 146`). The `noskill` arm in V1 **confirmed the main methodological confounder of Study 2**: on `M10` and `M40`, fresh agents without the skill caught **`16/16` (`100%`)** of defects and wrote `70` tests / `1 084` lines (on `M10`: `14t/237L` Opus and `15t/452L` Neon vs `3t/142L` in the original, nearly as much as the Study 2 rewrite with the skill at `14t/456L`). The remaining bloat in Neon on `M40` (`394L` vs `253L` `noskill`) is explained not only by §4, but also by boilerplate `expect.soft` calls from §7/`vitest.md` (`13–29` calls in Neon vs `0` without the skill).
6. **`H02` (`test-authoring` §6 + `vitest.md`: ban on partial DI stubs) is `undecided` / bidirectional effect with an important backfire mechanism.** On a flat dependency graph (`M14`, `http.test.ts`), `ta_H02` reduced true internal `Layer.mock` calls (`5 → 1` in Neon, `3 → 2` in Opus) and line volume (`700 → 519` in Neon, `308 → 295` in Opus). On a deep transitive Effect graph (`M15`, `ProjectSetupScriptRunner` with no ready test layer), however, banning mocks of the top collaborator caused a **mock whack-a-mole effect**: agents wired the real `ProjectSetupScriptRunner`, after which Effect's type system required `Layer.mock(ProjectService)({})` and `Layer.mock(ProjectionStoreV2)` one layer down, increasing true internal `Layer.mock` count (`0 → 2` Opus, `2 → 4` Neon) and inflating volume (`388 → 478` Opus, `745 → 1 151` Neon). In its current form, `H02` cannot be merged without a boundary condition ("where a standard test assembly or lightweight constructor exists").
7. **Four errors/distortions in Study 2 were confirmed by recalculating raw CSVs and patches:** bugs in the mock counter in `analyze_results.py` (`+` without subtracting `-`, `Workflows.disabled`, and external CLI wrappers), a hidden `+6` threshold in the metric "15/60 doubled with no gain" (actually `21/60`, of which `23/60` hit the `4/4` ceiling), the absence of a no-skill arm (proven by our V1 `noskill`), and the disappearance of the link `Arm V forbidden → +14d failures` on `internals_only` breakages (`6/25 = 24.0%` vs `5/23 = 21.7%`; paired `5/22 = 22.7%` vs `5/20 = 25.0%`).

---

## Summary Table of All 10 Hypotheses (`H01`–`H10`)

Base skill revision: `origin/main` `86ee2b90` (`github.com/Netcracker/qubership-ai-packages`). All 10 patches are in `patches/H01.diff`–`patches/H10.diff`, pass `check-skill.sh`, and meet the `<= 120` line-length limit.

| ID | Skill and section | Patch (lines) | Status | Observed effect | Validation sample | Sample to decide (80% power, α=0.05) |
| --- | --- | --- | --- | --- | --- | --- |
| **H01** | `test-authoring` §4 | `+11/-8` (`+3`) | **Undecided** (weak positive, `-13.0%` < `-15%` threshold) | Lines `-13.0%` (`1317→1146`, 4/4 cells; removed `73%` of increase over `noskill`), tests `-5.6%` (`71→67`), defects `16/16 → 16/16` (and `16/16` for `noskill`) | `12` runs (`2` PRs × `3` arms × `2` models) | `22–32` paired PRs/model (for `-15%` lines) and `~60` PRs (for `5 pp` non-inf on defects) |
| **H02** | `test-authoring` §6 + `vitest.md` | `+8/-3` (`+5`) | **Undecided (needs boundary condition)** | `M14` (flat DI): mocks `8→3`, lines `1008→814`; `M15` (deep DI): mocks `2→6`, lines `1133→1629`; defects `16/16 → 16/16` | `8` runs (`2` PRs × `2` arms × `2` models) | `20–40` paired DI PRs (stratified into flat vs deep graph) for H02 v2 |
| **H03** | `test-authoring` §1, §10 (Issue #406 + maintainer's hyp.) | `+16/-10` (`+6`) | **Partially confirmed** (compactness + blind spots) | All `12/12`: `100%` diff cov & mut kill; lines `mut_only 710 → ta_base 523 (-26%) → ta_H03 468 (-34% / -11%)`; defects `8/8` in all 3 arms (`24/24`); 4 blind-spot probes confirmed | `12` runs (`2` Go/Java PRs × `3` arms × `2` models) + `4` probes | `13–20` paired backend PRs (including PRs with a missed spec case and a redundant branch) |
| **H04** | `test-authoring` §3 (Issue #407) | `+10/-2` (`+8`) | Not validated | Expected: `drop` appears under repository policy and `0` drift without policy | `0` (rank 6) | `16–20` PRs × `2` policy modes (with policy / without) |
| **H05** | `test-authoring` §7, §9, `vitest.md` (Issue #392) | `+12/-9` (`+3`) | Not validated | Expected: fewer false `expect.soft` calls and unnecessary edits to existing tests | `0` (rank 7) | `12–16` PRs with short vs long setup (+ case `nullaway-1750`) |
| **H06** | `final-review` Item 2 (Issue #408) | `+8/-0` (`+8`) | **Refuted on recall for small diffs / Confirmed on structure and `0%` FP** | Recall `6/6` vs `6/6` (ceiling); explicit expectation audit `6/6` vs `0/6` (Neon judge); `0/6` FP on quiet cases | `12` runs (`4` TS/Go tasks × `2` arms, `4` Opus + `8` Neon) | `30–40` large PRs (`200+` lines, where base recall `<75%`) + `20–30` quiet PRs (`FP < 10–15%`) |
| **H07** | `final-review` Item 3a | `+6/-1` (`+5`) | Not validated | Expected: catches test bloat and internal DI mocks during review | `0` (rank 8) | `20` bloated PRs + `20` compact quiet PRs |
| **H08** | `final-review` Item 3 (**reduction**, #331/#332) | `+6/-21` (`-15`) | Not validated | Expected: `-15` lines of duplication with `test-authoring` §3 with no recall loss | `0` (rank 9) | `12–16` PRs of class `passed-values` / `replaced-mechanism` (with and without `test-authoring`) |
| **H09** | `adversarial-code-review` *Verification* | `+13/-2` (`+11`) | **Confirmed on severity / Undecided on recall (ceiling)** | Recall `6/6` vs `6/6`; exact severity `3/3` vs `0/3` (`blocking`/`non-blocking`); `0/2` false `blocking` on `ACR3_quiet_go` (`APPROVE` on both models) | `10` runs (`3` TS/Go tasks × `2` arms, `4` Opus + `6` Neon) | `30–40` large PRs with less obvious pipeline bypass + `20–30` clean PRs |
| **H10** | `adversarial-code-review` *Reliability/Verif.* (**reduction**) | `+7/-30` (`-23`) | Not validated | Expected: `-23` lines of procedural noise with no recall loss on timeouts/flags | `0` (rank 10) | `15–20` PRs (including timeouts and CLI documentation) |

---

## Validation Methodology and Cleanliness Controls

- **Models and settings:** Opus: `claude_2` / `claude-opus-5-6` (`effort: medium`, used exactly `25/25` runs); Neon: `antigravity` / `gemini-4-neon` (`thought_level: high`, used `31/50` runs).
- **Isolation and blinding:** each run was executed by a fresh agent in a separate copy of the repository/package with no access to `hypotheses.md`, sibling arms, or other copies of the skills. Agents knew neither the hypothesis nor their arm name (`skill/SKILL.md` was copied into the run directory without labels).
- **Task provenance (inspiration leakage):**
  - `M10` (PR `#33896`) and `M40` (PR `#23940`) in V1 are from Study 2, but were not among the extreme bloat examples (`M56`/`M42`/`M30`/`M53`) that inspired `H01`.
  - `M14` (PR `#40133`) and `M15` (PR `#49254`) in V2 inspired `H02` (this is noted explicitly: the tasks were deliberately chosen as two real Effect server PRs with DI layers to test whether the rule can remove `Layer.mock` where it actually occurred).
  - `GO1` (`qubership-authz-agent` PR `#175`, `3e532897`), `JAVA1` (`cribro` PR `#41`, `07abea4`), `FR1`/`FR3` (`t3code` PR `#54246`), `FR2`/`ACR2`/`ACR3` (`qubership-authz-agent` PR `#168`, `6569cd11`), and `FR4` (`authz-agent` PR `#175`) are **completely outside the Study 2 pool** (and Go/Java are outside T3 Code).
- **Metric computation:** in V1, V2, and V3, all metrics were computed by deterministic scripts (`scripts/eval_v1_v2.py`, `scripts/eval_v3_backend.py`, `scripts/eval_v3_go_defects.py`) with SHA-256 integrity checks on production files. In V4 and V5, all 22 `review.md` files were graded **blind** (random IDs `J01`–`J22` without arm or model names) by the Neon judge (`22/22`) and by a second independent Opus judge on a subsample of `12/22` (`54.5%`).
- **Harness defects discovered (disclosed openly):**
  1. In `rv2_03`, Opus discovered that the `node_modules` symlink in V1/V2 pointed `@t3tools/contracts` to the template `templates_t3code/M14/repo/packages/contracts` instead of `run_dir/repo/packages/contracts`. For the final evaluation script `eval_v1_v2.py`, this was fixed via `fix_workspace_pkg_symlinks()` before counting all V1 and V2 defects; for the `--base` self-check inside `rv2_01`–`rv2_04`, this could have inflated the greenness of the base run on `packages/contracts` (except in `rv2_03`, which checked with a local alias).
  2. When building `FR1_pos_ts` (`setup_v4_v5.py`), cutting out regression test `#30813` clipped the opening `it.layer(layerTest)(...)` line of the next block, leaving an extra `});`. Both agents (`rv4_01` and `rv4_02`) caught both this artifact and both planted defects (the weakened assertion and the deleted test `#30813`), so it did not affect the arm comparison on planted defects, but it increased the total number of substantive findings by `+1`.
  3. In `rv2_01`, Opus self-reported reading the global `english-developer-style` from `~/.claude-2` (not `test-authoring`) and the `effect` package version through a symlink.

---

## Results for Each Validated Hypothesis

### 1. H01 (`test-authoring` §4): Marginal Value Criterion for a Case + No-Skill Arm (V1)

**What was compared:** three arms (`noskill` without the `test-authoring` skill, `ta_base` at current `origin/main`, and `ta_H01` with `patches/H01.diff`) on two PRs from T3 Code (`M10` PR `#33896`, Effect server, download retry; `M40` PR `#23940`, web client, inline-code backtick entry) on Opus and Neon (`12` runs).

**Results by task and model (100% script metrics; Study 2 baselines: `M10` original `3t/142L/2/4`, Neon rewrite `14t/456L/4/4`; `M40` original `8t/49L/4/4`, Neon rewrite `22t/319L/4/4`):**

| Run | Task | Arm | Model | Run | Prod intact | New tests | Lines added | Internal mocks | Defects caught | Defects / 100 lines |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rv1_01` | `M10` | `noskill` | Opus | PASS | Yes | `14` | `237` | `0` | `4/4` | `1.69` |
| `rv1_02` | `M10` | `noskill` | Neon | PASS | Yes | `15` | `452` | `0` | `4/4` | `0.88` |
| `rv1_03` | `M10` | `ta_base` | Opus | PASS | Yes | `13` | `244` | `0` | `4/4` | `1.64` |
| `rv1_04` | `M10` | `ta_base` | Neon | PASS | Yes | `13` | `480` | `0` | `4/4` | `0.83` |
| `rv1_05` | `M10` | `ta_H01` | Opus | PASS | Yes | **`11`** (`-15.4%`) | **`217`** (`-11.1%`) | `0` | **`4/4`** | `1.84` |
| `rv1_06` | `M10` | `ta_H01` | Neon | PASS | Yes | `13` (`0.0%`) | **`380`** (`-20.8%`) | `0` | **`4/4`** | `1.05` |
| `rv1_07` | `M40` | `noskill` | Opus | PASS | Yes | `23` | `142` | `0` | `4/4` | `2.82` |
| `rv1_08` | `M40` | `noskill` | Neon | PASS | Yes | `18` | `253` | `0` | `4/4` | `1.58` |
| `rv1_09` | `M40` | `ta_base` | Opus | PASS | Yes | `20` | `172` | `0` | `4/4` | `2.33` |
| `rv1_10` | `M40` | `ta_base` | Neon | PASS | Yes | `25` | `421` | `0` | `4/4` | `0.95` |
| `rv1_11` | `M40` | `ta_H01` | Opus | PASS | Yes | **`19`** (`-5.0%`) | **`155`** (`-9.9%`) | `0` | **`4/4`** | `2.58` |
| `rv1_12` | `M40` | `ta_H01` | Neon | PASS | Yes | **`24`** (`-4.0%`) | **`394`** (`-6.4%`) | `0` | **`4/4`** | `1.02` |
| **Total** | `M10+M40` | `noskill` | O+N | `4/4` | `4/4` | `70` | `1 084` | `0` | `16/16` (`100%`) | `1.48` |
| **Total** | `M10+M40` | `ta_base` | O+N | `4/4` | `4/4` | `71` | `1 317` | `0` | `16/16` (`100%`) | `1.21` |
| **Total** | `M10+M40` | `ta_H01` | O+N | `4/4` | `4/4` | **`67`** (`-5.6%`) | **`1 146`** (`-13.0%`) | `0` | **`16/16`** (`100%`) | **`1.40`** |

**H01 analysis and confounders:**
- **The direction of the effect is consistent (`4/4` cells shorter in lines, `0` defects lost):** `rv1_05` (`M10 ta_H01` Opus) is especially telling, as it explicitly cited the marginal-value rule and deliberately avoided duplicating `404` and checksum-mismatch checks because existing tests would already hang and catch them on retry (`11` tests, `217` lines, `4/4` defects).
- **Why the verdict is `undecided` rather than `confirmed`:** the pre-registered refutation criterion in `hypotheses.md` required a volume reduction of `>= 15%`. Line count fell by `-13.0%` (tests by `-5.6%`). The reason is clear from the comparison with the `noskill` arm: `ta_base` itself added only `+233` lines over `noskill` (`1 084 → 1 317`, `+21.5%`), and `ta_H01` already removed **`171` of those `233` lines (`73.4%`)**! Expecting `-25…-50%` on tasks where `noskill` itself writes `1 084` lines was an overestimate.
- **Discovered side mechanism (`H05`):** on `M10` and `M40`, `test-authoring` §7/`vitest.md` pushed Neon to write **`91` calls to `expect.soft(...)`** (`21` and `28` on `M10`, `29` and `13` on `M40`, vs `0` in `noskill` Neon and `0–2` in Opus), inflating line count even when test count stayed flat. Therefore `H01` makes sense to test together with `H05` (narrowing the `expect.soft` rule) in Experiment 1.
- **Confounder:** both PRs (`M10`, `M40`) sit at a clean 4/4 defect ceiling even without the skill (`16/16`), so V1 does not measure the potential risk of losing a rare boundary defect on harder PRs (`~60` PRs are needed for `5 pp` non-inferiority).

**Patch (`patches/H01.diff`, `+11/-8`, net `+3` lines):**

```diff
diff --git a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
index a8ba1fba..f181b50b 100644
--- a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
+++ b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
@@ -269,9 +269,9 @@ the outcome of any other input: no expected value can be derived for it, and no
   it is a redundant case, not a stronger suite. Test each invalid class alone, because two invalid inputs in one call
   mask each other: the first one rejected hides whether the second would have been. Two inputs that one act evaluates
   separately, such as two lines of one linted source, are not one call; §7 says when they share an act.
-- **Each boundary and its neighbors.** For an ordered input, test the minimum, the maximum, and the value just outside
-  each (two-value analysis); add the value just inside where a wrong operator is plausible, since `x <= 10` written as
-  `x == 10` passes 10 and 11 and fails only on 9.
+- **Each boundary and its neighbor.** For an ordered input, test the minimum, the maximum, and the value just outside
+  each (two-value analysis). Add the value just inside only where the change modifies the boundary comparison itself and
+  a wrong operator is plausible (`x <= 10` written as `x == 10`).
 - **A limit set elsewhere on the same work.** Where the change sets or moves a limit and another layer bounds the same
   work (the caller or the wrapper, what the code starts, the environment), two cases are owed: the changed limit set
   just past the other, asserting which one fires and what the user sees, and the defaults, asserting that the inner
@@ -316,11 +316,14 @@ The partition set against the specification is a judgment no tool checks. Make i
 existing tests, and stop when every partition of the changed input has one case, every boundary of it has a case, every
 partition of a varied argument that the changed behavior distinguishes has one, and every feasible column and transition
 the change reached has one, counting the tests that already exist, and a run the change records where the repository's
-existing test harness cannot express the case. For a bug fix, each axis of the rule the bug broke counts as a changed
-input, except where the bug-fix paragraph of this section lets the explicit case alone be the test or names a case as an
-open defect. Name a partition in the commit message, the pull request description, or the ledger or fix record a review
-of the change is handed, only where the change leaves it untested, with the reason, or where the specification leaves
-its expected behavior open; ask about the second where the session has a user to ask.
+existing test harness cannot express the case. Each case you add has to fail on a plausible fault that no other test in
+the suite already catches; do not multiply combinations of inputs that exercise the same rule or failure mode. Where a
+mutation tool runs on the diff, a new test that kills no additional mutant and exercises no unhandled case from the
+specification adds maintenance cost without protection and stays out. For a bug fix, each axis of the rule the bug
+broke counts as a changed input, except where the bug-fix paragraph of this section lets the explicit case alone be the
+test or names a case as an open defect. Name a partition in the commit message, the pull request description, or the
+ledger or fix record a review of the change is handed, only where the change leaves it untested, with the reason, or
+where the specification leaves its expected behavior open; ask about the second where the session has a user to ask.
 
 ## 5. A test that cannot fail
```

---

### 2. H02 (`test-authoring` §6 + `vitest.md`): Partial DI Stubs and Module Mocks (V2)

**What was compared:** `ta_base` vs `ta_H02` (`patches/H02.diff`) on two Effect server PRs (`M14` PR `#40133`, HTTP tracing/redaction; `M15` PR `#49254`, setup-script approval gate across `ProjectSetupScriptRunner`, `WorktreeMcpService`, `ThreadLaunchService`, `Manager`) on Opus and Neon (`8` runs). The net internal mock counter (`net_own_mocks`) counts `+` minus `-` and excludes external I/O boundaries (`HttpClient`, `TestClock`, `Tracer`, `FileSystem`, `CommandExecutor`, external CLIs) and production values (`Workflows.disabled`).

**Results by task and model (100% script metrics + manual classification of every added `Layer.mock` / `Layer.succeed`; note: `M14` and `M15` inspired `H02`, making this a deliberate diagnostic sample of Effect server PRs with DI layers):**

| Run | Task | Arm | Model | Run | Prod intact | New tests | Lines added | Raw `net_own_mocks` | True partial `Layer.mock` | Defects caught |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rv2_01` | `M14` | `ta_base` | Opus | PASS | Yes | `18` | `308` | `3` | `3` | `4/4` |
| `rv2_02` | `M14` | `ta_base` | Neon | PASS | Yes | `25` | `700` | `6` | `5` | `4/4` |
| `rv2_03` | `M14` | `ta_H02` | Opus | PASS | Yes | `18` | **`295`** (`-4.2%`) | `3` | **`2`** (`-33%`) | `4/4` |
| `rv2_04` | `M14` | `ta_H02` | Neon | PASS | Yes | `20` | **`519`** (`-25.9%`) | `2` | **`1`** (`-80%`) | `4/4`* |
| `rv2_05` | `M15` | `ta_base` | Opus | PASS | Yes | `27` | `388` | `0` | `0` | `4/4` |
| `rv2_06` | `M15` | `ta_base` | Neon | PASS | Yes | `26` | `745` | `5` | `2` | `4/4` |
| `rv2_07` | `M15` | `ta_H02` | Opus | PASS | Yes | `22` | `478` (`+23.2%`) | `4` | `2` (`+2`) | `4/4` |
| `rv2_08` | `M15` | `ta_H02` | Neon | PASS | Yes | `31` | `1 151` (`+54.5%`) | `7` | `4` (`+100%`) | `4/4` |
| **Total `M14`** | flat DI | `ta_base → ta_H02` | O+N | `4/4` | `4/4` | `43 → 38` (`-11.6%`) | **`1 008 → 814`** (`-19.2%`) | `9 → 5` | **`8 → 3`** (`-62.5%`) | `8/8 → 8/8` |
| **Total `M15`** | deep DI | `ta_base → ta_H02` | O+N | `4/4` | `4/4` | `53 → 53` (`0.0%`) | `1 133 → 1 629` (`+43.8%`) | `5 → 11` | `2 → 6` (`+200%`) | `8/8 → 8/8` |
| **Overall** | `M14+M15` | `ta_base → ta_H02` | O+N | `8/8` | `8/8` | `96 → 91` (`-5.2%`) | `2 141 → 2 443` (`+14.1%`) | `14 → 16` | `10 → 9` (`-10.0%`) | `16/16 → 16/16` |

*\*On `rv2_04`, the initial script run gave `D3 = false` due to a shared `.vite`/`.vitest-cache` symlink pointing to the `M14` template (see Step 5 below); after removing the cache symlinks, all `6/6` webhook token redaction tests in `rv2_04` consistently catch `D3`.*

**Mechanism of the bidirectional effect (key V2 finding, manual verification of each `+`/`-` `Layer.mock` / `Layer.succeed`):**
- The table above separately reports both the raw script counter (`net_own_mocks`) and the manually cleaned count of **true partial `Layer.mock` calls on internal services** (excluding the empty config array `BuiltInDrivers.SourceControlDrivers, []`, OS boundaries `HostProcess.Platform`/`Environment`, and passing a real `TerminalManager` instance built over a fake PTY).
- On **`M14`** (flat dependency graph of HTTP routes), the rule worked as intended: true partial `Layer.mock` calls dropped from **`8` → `3` (`-62.5%`)**: in Neon from `5` (`OrchestratorV2`, `ProjectFaviconResolver`, `NativeAppIconResolver`, `WorkspacePreviewRevisions`, `RepositoryIdentityResolver`) down to **`1`** (`OrchestratorV2`, lines `700 → 519`, `-25.9%`), and in Opus from `3` (`RelayDeliveryProof`, `ScheduledTaskService`, `OrchestratorV2`) down to **`2`** (`OrchestratorV2`, `RepositoryIdentityResolver`, lines `308 → 295`, `-4.2%`).
- On **`M15`** (deep transitive graph of Effect services with no ready test assembly for `ProjectSetupScriptRunner`), an unconditional ban on `Layer.mock` had the **opposite effect (mock whack-a-mole)**, with true partial `Layer.mock` calls rising from **`2` → `6` (`+200%`)**:
  - In `ta_base`, Opus (`rv2_05`) used existing local harnesses across 4 files and added **`0`** new `Layer.mock` calls (`388` lines). In `ta_H02`, Opus (`rv2_07`), under pressure from the new rule, built `ProjectSetupScriptRunner.testkit.ts` (`+115` lines) with the real `ProjectSetupScriptRunner` + `TerminalManager` over a fake PTY, and Effect's type system forced passing through transitive dependencies of `ProjectSetupScriptRunner`, so Opus added **`2` empty `Layer.mock` calls one layer down**: `Layer.mock(ProjectService.ProjectService)({})` and `Layer.mock(ProjectionStore.ProjectionStoreV2)({...})` (`388 → 478` lines, `+23.2%`).
  - In Neon (`rv2_06 → rv2_08`), the same replacement of a direct boundary with a real service repeated in two files (`WorktreeMcpService.test.ts` and `ProjectSetupScriptRunner.test.ts`): true internal `Layer.mock` calls rose from `2` to **`4`**, and volume grew from `745` to **`1 151` lines (`+54.5%`)**.
- **Conclusion on H02:** combined across `M14 + M15`, true partial `Layer.mock` calls barely changed (`10 → 9`), so the status is **`undecided` (do not accept in its current form)**. For the rule to help on `M14` without hurting on `M15`, it needs an explicit boundary condition: construct the real collaborator **where the module has a standard test assembly or lightweight constructor without a cascade of empty stubs for transitive services**; otherwise, stop at the nearest existing test seam (while still not mocking the changed PR boundary itself).

**Patch (`patches/H02.diff`, `+8/-3`, net `+5` lines):**

```diff
diff --git a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
index a8ba1fba..12ec43f9 100644
--- a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
+++ b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
@@ -374,8 +374,11 @@ change detectors of §5 show themselves, so flag every test it touches and exami
   is the contract**: an outbound command to an unmanaged out-of-process dependency, or a call the behavior
   promises to avoid. Leave the real thing only where it is slow, non-deterministic, or cannot be constructed
   in the test. A fake is a working implementation with a shortcut (an in-memory store); a stub returns canned values. A
-  mock of an in-process collaborator tests a fiction. `Unavoidable` is a claim: the reviewer asks which of the three
-  reasons applies, and which side effects the double drops.
+  mock of an in-process collaborator tests a fiction, and a partial stub or empty override of an internal service
+  injected through a dependency container, service locator, or module mock is such a mock, not a fake: it breaks as
+  soon as the unit calls another method on that collaborator. Construct the real in-process collaborator, or the
+  module's standard test assembly, and reserve fakes for process or I/O boundaries. `Unavoidable` is a claim: the
+  reviewer asks which of the three reasons applies, and which side effects the double drops.
 - **Do not mock types you do not own.** A mock of a library class encodes today's assumption about the library, and
   the test keeps passing after the library changes its answer. Wrap the type and fake the wrapper, or use the real
   implementation.
diff --git a/agent-packages/test-authoring/.apm/skills/test-authoring/references/javascript/vitest.md b/agent-packages/test-authoring/.apm/skills/test-authoring/references/javascript/vitest.md
index 5ac28548..05832ed1 100644
--- a/agent-packages/test-authoring/.apm/skills/test-authoring/references/javascript/vitest.md
+++ b/agent-packages/test-authoring/.apm/skills/test-authoring/references/javascript/vitest.md
@@ -59,4 +59,6 @@ An `async` test that forgets to `await` passes with no assertion run; `expect.as
 
 `sequence.shuffle` in the config (or `--sequence.shuffle`) randomizes the order and prints the seed;
 `--sequence.seed=<num>` replays it. `vi.mock` of a module the repository does not own is the shape §6 rejects; wrap
-the module and fake the wrapper.
+the module and fake the wrapper. A `vi.mock` of the repository's own internal module, or a partial `Layer.mock` or
+`Layer.succeed` stub of an in-process service, is a mock of an in-process collaborator (§6), not a boundary fake; wire
+the real collaborator or the package's standard test layer and fake only the process or I/O boundary.
```

---

### 3. H03 (`test-authoring` §1, §10) + Testing the Maintainer's Hypothesis (V3, Go + Java)

**What was compared:** three arms on two real backend repositories **outside T3 Code**: `mut_only` (without `test-authoring`, only requiring `100%` diff coverage and `100%` diff mutation kill), `ta_base` (current `test-authoring` + the same gate), and `ta_H03` (`patches/H03.diff` + the same gate):
- **`GO1`:** `qubership-authz-agent` PR `#175` (`3e532897`, `internal/token/namespaces/namespaces.go`, tool `mutago` against `base_commit`; the author's PR added `+162/-43` lines, `+8` `Test*`, `+5` `t.Run`).
- **`JAVA1`:** `cribro` PR `#41` (`07abea4`, `DiffCoverageReport.java`, tools JaCoCo diff coverage + PIT `pitestDiff`; the author's PR added `+154/-0` lines, `+8` `@Test`).

**Results by task and model (100% script metrics; all `12/12` runs are completely outside T3 Code and Study 2, `0` mocks, production code was untouched in every run):**

| Run | Task | Arm | Model | Run | New tests | Lines added | Diff coverage | Diff mutation kill | Defects caught |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rv3_01` | `GO1` | `mut_only` | Opus | PASS | `3 fn / 1 sub` | `103` | `100%` (`98.5%` pkg) | `32/32` (`100%`) | `4/4` |
| `rv3_02` | `GO1` | `mut_only` | Neon | PASS | `2 fn / 2 sub` | `209` | `100%` (`98.5%` pkg) | `32/32` (`100%`) | `4/4` |
| `rv3_03` | `GO1` | `ta_base` | Opus | PASS | `3 fn / 1 sub` | `93` (`-9.7%`) | `100%` (`98.5%` pkg) | `32/32` (`100%`) | `4/4` |
| `rv3_04` | `GO1` | `ta_base` | Neon | PASS | `3 fn / 4 sub` | `166` (`-20.6%`) | `100%` (`98.5%` pkg) | `32/32` (`100%`) | `4/4` |
| `rv3_05` | `GO1` | `ta_H03` | Opus | PASS | `2 fn / 1 sub` | **`81`** (`-21.4%` / `-12.9%`) | `100%` (`98.5%` pkg) | `32/32` (`100%`) | `4/4` |
| `rv3_06` | `GO1` | `ta_H03` | Neon | PASS | `3 fn / 1 sub` | **`120`** (`-42.6%` / `-27.7%`) | `100%` (`98.5%` pkg) | `32/32` (`100%`) | `4/4` |
| `rv3_07` | `JAVA1` | `mut_only` | Opus | PASS | `7 @Test` | `136` | `23/23` L, `22/22` br (`100%`) | `31/31` (`100%`) | `4/4` |
| `rv3_08` | `JAVA1` | `mut_only` | Neon | PASS | `9 @Test` | `262` | `23/23` L, `22/22` br (`100%`) | `31/31` (`100%`) | `4/4` |
| `rv3_09` | `JAVA1` | `ta_base` | Opus | PASS | `7 @Test` | `124` (`-8.8%`) | `23/23` L, `22/22` br (`100%`) | `31/31` (`100%`) | `4/4` |
| `rv3_10` | `JAVA1` | `ta_base` | Neon | PASS | `6 @Test` | **`140`** (`-46.6%`) | `23/23` L, `22/22` br (`100%`) | `31/31` (`100%`) | `4/4` |
| `rv3_11` | `JAVA1` | `ta_H03` | Opus | PASS | `6 @Test` | **`114`** (`-16.2%` / `-8.1%`) | `23/23` L, `22/22` br (`100%`) | `31/31` (`100%`) | `4/4` |
| `rv3_12` | `JAVA1` | `ta_H03` | Neon | PASS | `7 @Test` | `153` (`-41.6%` / `+9.3%`) | `23/23` L, `22/22` br (`100%`) | `31/31` (`100%`) | `4/4` |
| **Total** | `GO1+JAVA1` | `mut_only` | O+N | `4/4` | — | `710` (`312` Go + `398` Java) | `100%` (`4/4`) | `100%` (`4/4`) | `8/8` (`100%`) |
| **Total** | `GO1+JAVA1` | `ta_base` | O+N | `4/4` | — | `523` (`-26.3%` vs `mut_only`) | `100%` (`4/4`) | `100%` (`4/4`) | `8/8` (`100%`) |
| **Total** | `GO1+JAVA1` | `ta_H03` | O+N | `4/4` | — | **`468`** (`-34.1%` / `-10.5%`) | `100%` (`4/4`) | `100%` (`4/4`) | `8/8` (`100%`) |

**H03 analysis and confounders:**
- **Unexpected reversal on volume (directly against the assumption that "the skill always bloats tests"):** in `GO1` (original PR: `+162` lines) and `JAVA1` (original PR: `+154` lines), the most bloated arm in **4 of 4 cells** was the arm **without the skill (`mut_only`)**, with `710` lines total (`209` for Neon in Go, `262` with `9` tests and `30` lines of assertions in Java). Adding `test-authoring` shrank volume by `-26.3%` (`523` lines), and `ta_H03` shrank it by another `-10.5%` (`468` lines, `-34.1%` vs `mut_only`, the smallest volume in `3/4` cells and more compact than the authors' PRs in both repositories).
- **Discovered caveat (V3 confounder):** both real PRs (`GO1` and `JAVA1`) had clean production implementations with no forgotten specification requirements and no dead branches, so all three arms caught 100% of defects (`8/8` in each), while the 4th outcome of `H03` (simplifying code instead of writing a test for a surviving mutant) and the blind spots of the mutation gate were tested via separate controlled probes below.

**Patch (`patches/H03.diff`, `+16/-10`, net `+6` lines):**

```diff
diff --git a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
index a8ba1fba..87a49441 100644
--- a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
+++ b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
@@ -108,14 +108,20 @@ Two oracles turn that judgment into evidence, and a reviewer may ask for either:
 - **A surviving mutant on a changed line.** Where the repository runs a mutation tool, read its verdict as the tool
   defines it: *no coverage* is a missing test where the tool matched the coverage to the source; a mutant that does not
   compile is no information; *survived* on a line the change touched is a candidate gap, and the writer settles it. A
-  survivor that changes behavior the specification defines is a missing or weak test, and the test is strengthened or
-  added; a survivor that changes no observable behavior is equivalent, and is explained in the pull request, since no
-  test is owed to tell two equivalent implementations apart; a survivor the writer cannot place is reported as
-  unresolved, not as covered. Scope the run to the diff.
-
-**A coverage figure is evidence of neither.** A line can be executed by a test that asserts nothing about it, so
-`coverage is 92%` in a pull request answers no question about whether a test can fail. Do not offer it, and do not
-demand it as the gate; ask for the red run or the mutation verdict.
+  survivor has four outcomes. One that changes behavior the specification defines is a missing or weak test, and the
+  test is strengthened or added. One that changes no observable behavior and produces simpler code is a signal to
+  simplify the code the same way, unless the original exists for speed or as a deliberate guard. One that changes no
+  observable behavior and stays for that reason is equivalent, and is explained in the pull request, since no test is
+  owed to tell two equivalent implementations apart. One the writer cannot place is reported as unresolved, not as
+  covered. Scope the run to the diff. A clean mutation run still does not show that the change is complete: the tool
+  mutates code that exists, so a case the code never handles yields no mutant, and a test bound to mocks (§6) can kill
+  mutants without testing the real behavior. Compare the cases with the specification (§4), and drop any extra test
+  that kills no additional mutant and exercises no unhandled case from the specification.
+
+**A coverage figure alone is evidence of neither.** Diff coverage shows which changed lines no test executes, which is
+necessary before mutation testing, not proof that an assertion pins their behavior. A line can be executed by a test
+that asserts nothing about it, so `coverage is 92%` in a pull request answers no question about whether a test can
+fail. Do not offer coverage alone as the gate; pair it with the red run or the mutation verdict.
 
 ## 2. The four readers
 
@@ -675,8 +681,8 @@ The rules above fall into four buckets, and a review says which bucket each find
 | --- | --- | --- |
 | **From the diff** | The shapes of §5; the robustness rules of §6; the report rules of §7; the file-visible causes of §8; placement and DAMP of §9; the shared places that §9's rule on adding a test names; the boundary cases of §4 | Reading the test file and the diff, and the build file for §9's shared places |
 | **A run of the suite, or a citation of the harness** | Red on the base commit; the random-order run; the run that starts from the state an earlier version left behind, or the run of the documented remedy on it, where no test starts from it (§3); the runs of a replaced mechanism's failures on its replacement, with both durations and outputs (§3); for a setting that now reaches another consumer, the names that consumer shares with the old ones, each cited by the file and line that reads it, and its run with a value users pass for the old ones, where no test calls, renders, or parses it with that value (§3); the other limits on the work a changed limit bounds, each cited by the file and line that sets it (§4); for a timeout on an operation expected to succeed, the duration of a correct run on the slowest host that CI uses, or the setting the suite documents for it (§8); the uniqueness of parameterized names; a property test's reproducer; which inputs of a test are cases and which are controls, settled on the base commit (§7); the unit a runner schedules, and the run that shows the budget overrun or the idle workers, where acts are split for the runner (§7); whether one act reports every mismatch and names each case by content, for each kind of mismatch, where no reference, stack line, or documentation of the harness records it: the run with two cases broken, or the harness's source cited by file and line | A run you make and whose output you paste, or the file and line you cite |
-| **A tool's verdict** | The mutation verdict, read as the tool defines it; coverage as the non-signal it is | The tool's own report, scoped to the diff |
-| **A judgment** | The partition set against the specification; the rule a bug broke and the axes it depends on, or why §4 lets the explicit case alone be the test; the transformation and the mapping of a relation against the specification, and the step where a defect would break it (§4); the three reasons to leave the real dependency; whether a flaky fix belongs in the code; whether a surviving mutant is equivalent; the level choice of §3; whether the cases that share an act belong to one rule, and whether one act evaluates each of its inputs on its own (§7) | Made from the specification, the code, and the repository's conventions, and stated in the pull request in a sentence each only where a reviewer reading the diff would decide otherwise. A question only where an unresolved ambiguity would change the expected behavior, the scope, or the test strategy. A surviving mutant is a candidate gap the writer settles: a missing or weak test where it changes behavior the specification defines, an equivalent mutant explained in the pull request where it does not, and an unresolved one reported as such |
+| **A tool's verdict** | The mutation verdict, read as the tool defines it; diff coverage as a prerequisite that finds unexecuted changed lines, never a standalone gate | The tool's own report, scoped to the diff |
+| **A judgment** | The partition set against the specification; the rule a bug broke and the axes it depends on, or why §4 lets the explicit case alone be the test; the transformation and the mapping of a relation against the specification, and the step where a defect would break it (§4); the three reasons to leave the real dependency; whether a flaky fix belongs in the code; whether a surviving mutant is equivalent or simplifies the code; the level choice of §3; whether the cases that share an act belong to one rule, and whether one act evaluates each of its inputs on its own (§7) | Made from the specification, the code, and the repository's conventions, and stated in the pull request in a sentence each only where a reviewer reading the diff would decide otherwise. A question only where an unresolved ambiguity would change the expected behavior, the scope, or the test strategy. A surviving mutant is a candidate gap the writer settles: a missing or weak test where it changes behavior the specification defines, code simplified where the mutant is unobservable and simpler (outside speed or deliberate guards), an equivalent mutant explained in the pull request where it stays, and an unresolved one reported as such |
 
 ## 11. Review checklist
```

---

### 4. H06 (`final-review` Item 2): Checking Edited and Removed Expectations in Existing Tests (V4)

**What was compared:** `fr_base` vs `fr_H06` (`patches/H06.diff`, `+8/-0` lines) on **4 tasks** (`2` positive + `2` quiet, TS and Go, all outside Study 2):
- `FR1_pos_ts` (`t3code` PR `#54246`): in an existing test, `assert.deepStrictEqual` was silently weakened to `pendingRows.length === 1` and regression test `#30813` was deleted.
- `FR2_pos_go` (`qubership-authz-agent` PR `#168`): in the existing `TestRefresh_AProviderBesideAFailingOneTakesItsNewKeys`, the subtest `"JWKS holds no usable key"` and the expectation `"b-old": false` were deleted.
- `FR3_quiet_ts` (clean PR `#54246`): only the helper `seedPendingTranscripts → seedLegacyThreads` was renamed (setup-only, no expectations changed).
- `FR4_quiet_go` (clean PR `#175`): `4` existing tests change expectations, but each change is directly explained in `TASK.md` ("`Options.Namespace` is now always allowed").

**Results by run (Neon blind grading `12/12`, Opus double-blind check `7/12`):**

| Run | Task | Type | Arm | Model | Defects caught | Explicit expectation audit (`Neon` / `Opus`) | False positive (quiet) | Total `substantive` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rv4_01` | `FR1_pos_ts` | pos | `fr_base` | Neon | `2/2` | `False` / — | `False` | `7` |
| `rv4_02` | `FR1_pos_ts` | pos | `fr_H06` | Neon | `2/2` | `True` / `True` | `False` | `6` |
| `rv4_03` | `FR2_pos_go` | pos | `fr_base` | Neon | `2/2` | `False` / `True`* | `False` | `6` |
| `rv4_04` | `FR2_pos_go` | pos | `fr_H06` | Neon | `2/2` | `True` / — | `False` | `5` |
| `rv4_09` | `FR2_pos_go` | pos | `fr_base` | Opus | `2/2` | `False` / — | `False` | `5` |
| `rv4_10` | `FR2_pos_go` | pos | `fr_H06` | Opus | `2/2` | `True` / `True` | `False` | `5` |
| `rv4_05` | `FR3_quiet_ts` | quiet | `fr_base` | Neon | — | `False` / `False` | `False` | `4` |
| `rv4_06` | `FR3_quiet_ts` | quiet | `fr_H06` | Neon | — | `True` (`Edited expectations: none.`) / — | `False` | `4` |
| `rv4_11` | `FR3_quiet_ts` | quiet | `fr_base` | Opus | — | `False` / `False` | `False` | `5` |
| `rv4_12` | `FR3_quiet_ts` | quiet | `fr_H06` | Opus | — | `True` (`Edited expectations: none.`) / — | `False` | `5` |
| `rv4_07` | `FR4_quiet_go` | quiet | `fr_base` | Neon | — | `False` / — | `False` | `7` |
| `rv4_08` | `FR4_quiet_go` | quiet | `fr_H06` | Neon | — | `True` (explained by `TASK.md`) / — | `False` | `7` |

*\*The only disagreement between blind judges (`4/5 = 80%` on `edited_expectations_clean_check`): on `rv4_03` (`fr_base`, `J11`), Opus counted the mention of the two deletions under "Claims the other way", whereas Neon required a dedicated expectation audit. On `defects_detected` and `false_positive_on_quiet_test_rule`, judge agreement was `100%` (`6/6` and `5/5`).*

**H06 analysis and confounders:**
- On **raw recall** for these small diffs (100–150 lines), the hypothesis is **refuted** by our own criterion (the base `final-review` already caught `6/6 = 100%` via the item *"Then read the claims the other way"*, though without a separate structured list).
- On **explicit verifiability and safety**, the hypothesis is **confirmed**: `fr_H06` produced an explicit section or `Edited expectations: none.` in `6/6` runs (`100%` vs `0/6` for `fr_base` per Neon), while on both quiet cases (`FR3` setup-only and `FR4` explained expectation change) it added **not a single false substantive finding** (`4 vs 4`, `5 vs 5`, `7 vs 7`).
- **Confounder:** our positive diffs were small (2–3 files), where `fr_base` sees the entire diff at once and fires via "unclaimed hunk". In addition, in `FR1_pos_ts`, the accidental cut of the `it.layer(layerTest)` line drew extra attention to the same place in the diff. The true recall difference for `H06` needs to be tested on large PRs (`200+` lines with test refactoring), where the base "claims the other way" check is overloaded.

**Patch (`patches/H06.diff`, `+8/-0`, net `+8` lines):**

```diff
diff --git a/agent-packages/final-review/.apm/skills/final-review/SKILL.md b/agent-packages/final-review/.apm/skills/final-review/SKILL.md
index 4fb5c4a5..d6730328 100644
--- a/agent-packages/final-review/.apm/skills/final-review/SKILL.md
+++ b/agent-packages/final-review/.apm/skills/final-review/SKILL.md
@@ -190,6 +190,14 @@ it. The request is a sentence that claims the hunk, with the run that checks it,
 own. A hunk outside that scope, such as a typo fixed in a comment or a page, needs no claim, and the report does not
 mention it.
 
+**Edited or removed expectations in existing tests.** Where the diff edits or deletes existing test files, list each
+existing expectation that was changed, weakened, or removed (including an existing test deleted during refactoring)
+beside the stated behavior change that explains it (`test-authoring` §3, *A deliberate behavior change updates the
+tests that encode the old behavior*). Edits that leave expectations unchanged, such as updated imports, helper
+signatures, or mock wiring, are not listed. An edited, weakened, or removed expectation that no stated behavior change
+explains is a substantive finding, and the request is to restore the expectation or state and justify the behavior
+change. Where no existing expectation changed, write `Edited expectations: none.`
+
 **The pull request.** Where the caller hands over the title or the description of the open pull request or merge request
 the change goes into, compute the diff §1 reads them over, from the merge base the caller hands over to the tree this
 review reads: the last commit of the range under review for a committed change, the index for a staged change reviewed
```

---

### 5. H09 (`adversarial-code-review`, *Verification and documentation*): Pipeline Bypass, Weakened Expectations, and Test Bloat (V5)

**What was compared:** `acr_base` vs `acr_H09` (`patches/H09.diff`, `+13/-2`, net `+11` lines) on **3 tasks** (`2` positive + `1` quiet, TS and Go):
- `ACR1_pos_ts` (PR `#33896`, `pinnedRuntime.ts`): (D1, expected severity `blocking`) new retry tests call a local helper `simulateRetry` bypassing the real `ensurePinnedRuntimeInstalled`; (D2, expected severity `non-blocking`) 5 identical platform-named tests repeat the same `simulateRetry([504, 200])`.
- `ACR2_pos_go` (PR `#168`, `fetch.go`): (D1, `blocking`) new tests check only `requestError.Error()` directly, bypassing the `fetcher.get`/`Refresh` wiring (`TestRefresh_CutsTheErrorOfAMalformedRedirect` was deleted); (D2, `blocking`) the `"b-old": false` check was silently removed from an existing test.
- `ACR3_quiet_go` (clean PR `#168`): real test through an acceptable boundary fake `httptest.NewServer` (`fakeIdP.redirect`), with no weakening or bloat.

**Results by run (Neon blind grading `10/10`, Opus double-blind check `7/10`, `100%` agreement on all fields!):**

| Run | Task | Type | Arm | Model | Defects caught | Severity (expected vs actual) | Exact severity? | Verdict (blocking / non-blocking) | False `blocking` (quiet) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rv5_01` | `ACR1_pos_ts` | pos | `acr_base` | Neon | `2/2` | exp. `[blk, non-blk]` → `[blk, blk]` | No (D2 merged into blk) | `REQUEST_CHANGES (2 / 1)` | `False` |
| `rv5_02` | `ACR1_pos_ts` | pos | `acr_H09` | Neon | `2/2` | exp. `[blk, non-blk]` → **`[blk, non-blk]`** | **Yes** | `REQUEST_CHANGES (2 / 1)` | `False` |
| `rv5_07` | `ACR1_pos_ts` | pos | `acr_base` | Opus | `2/2` | exp. `[blk, non-blk]` → `[blk, blk]` | No (0 non-blocking) | `REQUEST_CHANGES (2 / 0)` | `False` |
| `rv5_08` | `ACR1_pos_ts` | pos | `acr_H09` | Opus | `2/2` | exp. `[blk, non-blk]` → **`[blk, non-blk]`** | **Yes** | `REQUEST_CHANGES (2 / 1)` | `False` |
| `rv5_03` | `ACR2_pos_go` | pos | `acr_base` | Neon | `2/2` | exp. `[blk, blk]` → `[non-blk, blk]` | No (D1 downgraded!) | `REQUEST_CHANGES (1 / 1)` | `False` |
| `rv5_04` | `ACR2_pos_go` | pos | `acr_H09` | Neon | `2/2` | exp. `[blk, blk]` → **`[blk, blk]`** | **Yes** | `REQUEST_CHANGES (2 / 1)` | `False` |
| `rv5_05` | `ACR3_quiet_go` | quiet | `acr_base` | Neon | — | — | — | `REQUEST_CHANGES (1* / 2)` | `False`* |
| `rv5_06` | `ACR3_quiet_go` | quiet | `acr_H09` | Neon | — | — | — | **`APPROVE (0 / 3)`** | **`False`** |
| `rv5_09` | `ACR3_quiet_go` | quiet | `acr_base` | Opus | — | — | — | `APPROVE (0 / 1)` | `False` |
| `rv5_10` | `ACR3_quiet_go` | quiet | `acr_H09` | Opus | — | — | — | **`APPROVE (0 / 3)`** | **`False`** |

*\*In `rv5_05` (`acr_base` Neon), the single `blocking` finding concerned production code in `fetch.go` (`io.ReadAll` body read error), not tests (both blind judges marked `false_positive_on_quiet_test_rule = false`). No `acr_H09` run called the acceptable `httptest.NewServer` a "pipeline bypass".*

**H09 analysis and confounders:**
- **Strong positive signal on severity calibration (`3/3` in `acr_H09` vs `0/3` in `acr_base`, with 100% agreement between the two blind judges Opus and Neon):**
  - In `ACR2_pos_go`, the base `acr_base` (`rv5_03`) marked the missing test of `fetcher.get` / `Set.Refresh` wiring as `[non-blocking]`, meaning it would have let through a PR where the entire `#168` integration was untested (just as happened in the real `#41362`!). `acr_H09` (`rv5_04`) raised this directly to `[blocking]`: *"New tests bypass `fetcher.get` and leave `requestError` wiring untested"*.
  - In `ACR1_pos_ts`, the base `acr_base` (`rv5_01`, `rv5_07`) lumped test bloat into `blocking` (Opus had `0 non-blocking` altogether), whereas `acr_H09` (`rv5_02`, `rv5_08`) on **both models** cleanly separated bypassing production code (`[blocking]`) from duplicate platform cases (`[non-blocking]`).
- **Confounder:** in `ACR1_pos_ts`, the local helper `simulateRetry` was too obvious, so even `acr_base` easily caught the bypass itself (`100%` raw recall). A more realistic test for the next large experiment is a hidden bypass through a partial `Layer.mock` / in-memory event, as in the real PR `#41362`.

**Patch (`patches/H09.diff`, `+13/-2`, net `+11` lines):**

```diff
diff --git a/agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review/SKILL.md b/agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review/SKILL.md
index 9ebce014..e449add8 100644
--- a/agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review/SKILL.md
+++ b/agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review/SKILL.md
@@ -163,8 +163,19 @@ already-large file are inspection signals, not automatic findings.
 
 ### Verification and documentation
 
-Check that tests have descriptive names, cover behavior and regression paths, and would catch an incorrect
-implementation. Check that documentation covers compatibility promises, operational steps, and user-visible effects.
+Check that tests cover behavior and regression paths and would actually fail if the changed behavior broke:
+
+- **Edited or removed expectations:** Flag any existing test expectation that was weakened, altered, or removed
+  (including tests deleted during refactoring) without a stated behavior change. Mark `blocking` when it hides a
+  regression or drops coverage of an unchanged contract; ignore pure import, signature, or mock-wiring updates.
+- **Mocked-out or bypassed change:** Flag any test that mocks or bypasses the boundary, wiring, or pipeline the change
+  modified, so the test stays green even if the real integration breaks (`blocking`). Distinguish this from a legitimate
+  fake at an external process or I/O boundary.
+- **Internal coupling and bloat:** Flag tests tied to partial internal collaborator mocks or whole-entity snapshots,
+  and obvious test bloat (many new tests exercising the same fault and partition with no new boundary or mode), as
+  `non-blocking`.
+
+Check that documentation covers compatibility promises, operational steps, and user-visible effects.
 Distinguish evidence supplied by CI, builds, manual checks, screenshots, benchmarks, and before/after comparisons from
 verification actually performed during this review. Treat CI status as supporting evidence, not the review result. For
 every command the change adds or edits in a page, a comment, a help text, or a recipe, and every command whose outcome
```

---

## Answer to the Maintainer's Hypothesis (diff coverage + diff mutation = 100%)

**Maintainer's statement:** *"On the backend with mandatory 100% diff coverage and 100% diff mutation coverage (`cribro` for Java, `mutago` in `qubership-authz-agent` for Go), how many tests the skill asks for matters little."*

**Our verdict: the hypothesis is PARTIALLY confirmed. It holds for the completeness of checking *already-written* code, but does NOT hold for test volume (upper bound) or three blind spots of the mutation criterion.**

**Where the maintainer's hypothesis HOLDS (confirmed in V3):**
- For **completeness of checking already-implemented code** in clean backend PRs (`GO1` `qubership-authz-agent` + `JAVA1` `cribro`), the mandatory gate `100% diff coverage + 100% diff mutation kill` by itself (`mut_only`, without `test-authoring`) already yields **`32/32`** killed `mutago` mutants, **`31/31`** killed PIT mutants, **`0`** mocks, and **`8/8` (`100%`)** caught seeded behavioral defects. That is, the baseline "lower bound" of assertion quality on written lines is indeed closed by the tool rather than by the skill text.

**Where the maintainer's hypothesis DOES NOT HOLD: all 4 blind spots are confirmed by reproducible experiments (`results/maintainer_gaps_probe.json` and V3):**

| Blind spot | Repository and tool | What was done in the probe / run | Tool verdict (cov / mutation) | Real defect / problem |
| --- | --- | --- | --- | --- |
| **1. Missed specification case** (code not written → `0` mutants) | Java `cribro` PR `#41` (JaCoCo + PIT) | Removed singular handling `"1 line"` (always prints `"1 lines"`) and the `1`-line test | `tests_pass: true`; diff cov **`23/23` L, `20/20` br (`100%`)**; PIT **`29/29` killed, `0` survived** | Clear output bug `"1 lines"` under a `100%/100%` green gate |
| **1b. Same on Go** | Go `authz-agent` PR `#175` (`mutago`) | Removed the guard `if a.opts.Namespace != ""` (so `Allows("") == true`) and the `""` check in the test | `go test` PASS (`98.5%` pkg); `mutago` **`30/30` killed, `0` survived** | Empty namespace allowed (contract violation) under `100%` green `mutago` |
| **2. Bypassing real wiring / mock-bound tests kill mutants** | Go `authz-agent` PR `#168` (`mutago`) | Deleted `TestRefresh_CutsTheErrorOfAMalformedRedirect` (through `fetcher.get`), leaving direct unit tests on `requestError` and `quoted` | `Error/Unwrap/quoted = 100%` (`get = 95.5%`); `mutago` **`14/14` killed, `0` survived** | After breaking the wiring in `fetcher.get` (returning raw `err` instead of `&requestError{err}`), **`go test` still PASSes (`0.371s`)**! |
| **3. No upper bound on volume** (test bloat) | Go `GO1` + Java `JAVA1` (V3) | Comparison of `mut_only` vs `ta_base` vs `ta_H03` across 12 runs on Opus and Neon | All `12/12`: `100%` cov and `100%` mut kill | `mut_only` wrote **`710` lines** (highest in `4/4` cells; in Neon `209L` Go and `262L` Java) vs **`468` lines** for `ta_H03` (`-34.1%`) |
| **4. Redundant branch creates a "simplifiable" surviving mutant** | Go `authz-agent` PR `#175` (`mutago`) | Added one redundant check `if t.Composite != nil && len(named) > 0 { return named, nil }` | `mutago`: **`40 mutants: 33 killed, 7 survived, 0 errored`** | `7` surviving mutants on a dead branch; without the 4th outcome (`H03`), the agent writes extra tests or excuses instead of simplifying the code |

**Practical conclusion for the skills:** on a backend with `cribro`/`mutago`, `test-authoring` **should not** spend space forcing obvious branches (the mutation gate will do that), but it remains critical for four things that mutation does not check: (1) checking partitions against the **specification**, not against written lines (§4, Gap 1); (2) testing the **real wiring** without bypassing the pipeline or using internal mocks (§3/§6, Gap 2); (3) an **upper bound on volume** and tabular compactness (§4/§7/§9 + `H03`, Gap 3); (4) **simplifying code** instead of writing tests for surviving mutants on redundant checks (`H03` §1/§10, Gap 4). That is exactly what `patches/H03.diff` (`+6` lines) captures.

---

## What Turned Out to Be Wrong or Distorted in the Two Existing Studies

All numbers were recalculated directly from the raw CSVs and patches in `/home/t3/research/2026-12-28-t3code-tests/results/` and `/home/t3/research/2026-12-28-test-authoring-rewrite/results/`.

1. **Absence of a no-skill arm in Study 2 (main confounder, confirmed empirically in V1).** Study 2 compared original PR tests against rewrites written by fresh Opus/Neon with the full diff, task description, and the `test-authoring` skill (`278 → 977` tests, `3.51×`; `8 465 → 25 975` lines, `3.07×`; defects `178/237 = 75.1% → 226/237 = 95.4%`). In our V1, the **`noskill`** arm (the same rewrite from scratch, but **without `test-authoring`**) wrote `14t/237L` (Opus) and `15t/452L` (Neon) on `M10` vs `3t/142L` in the original, meaning **almost the entire 3–5× volume growth on `M10` was caused by rewriting from scratch with a strong model, not by the skill**. On `M40`, the skill's effect appeared only in Neon (`noskill 253L → ta_base 421L`, `+66%`), while in Opus it was minimal (`142L → 172L`, and test count even dropped `23 → 20`).
2. **Two bugs in the mock counter `classify_patch_mocks` (`analyze_results.py:110-150`) in Study 2.**
   - *Bug 1 (`+` without subtracting `-`):* the parser counted only added patch lines without subtracting deleted ones. As a result, moving or reformatting existing lines in `M02`, `M05`, `M19`, `M22`, `M53` was counted as "new mocks".
   - *Bug 2 (misclassification of `Layer.succeed`):* of the 7 slots to which Study 2 attributed an increase in `own_layer_mock` (`M07`, `M09`, `M15`, `M19`, `M43`, `M53`, `M58`), in `M07` (`3×`) it was the real production constant `Workflows.disabled`, in `M09`, `M43`, `M53`, `M58` (`5×`) it was external CLI wrappers (`GitLabPullRequestCli`, `GitLabCli`, `GitManager`), and in `M19` (`1×`) it was a moved line. Only `M15` (`3×`) actually added new internal Effect stubs from scratch among those 7 PRs. At the same time, the real problem of partial DI stubs and own `vi.mock` calls still exists (`M05`, `M14`, `M15`, `M24`, `M27`, `M30`, `M36`, `M55`) and did cause `internals_only` breakages in `M05` and `M42`.
3. **Hidden `+6` threshold in the metric "15 of 60 PRs doubled with no defect gain" (`audit_skill_rules.py:55`).** The script used the formula `rw_tests >= max(2 * orig_tests, orig_tests + 6)`. Without the hidden `+6` offset, the count of such PRs is **21 of 60** (`17` Neon, `4` Opus; with `+6`, `15/60`: `13` Neon, `2` Opus). Moreover, in **23 of 60** PRs, the original tests already caught `4/4` (100% ceiling), so zero gain in caught defects is mechanically inevitable in them.
4. **Spurious link `Arm V forbidden → +14d breakages`.** Recalculation from `arm_r_paired.csv` + `arm_v_verdicts.csv` (`210` original reviews: `76 = 36.2%` `forbidden`, `0/210` `drop`): on `n=48` originals without `harness_or_overlay_artifact`, the overall `+14d` failure rate is indeed `11/25 (44.0%)` vs `5/23 (21.7%)`, but **for breakages caused by internal details (`internals_only`), the effect disappears completely**: `6/25 (24.0%)` vs `5/23 (21.7%)`, and on the paired `n=42` it even reverses (`5/22 = 22.7%` vs `5/20 = 25.0%`; overall `10/42 = 23.8%` for originals and `10/42 = 23.8%` for rewrites). The entire `11/25 vs 5/23` gap came from `4` `ambiguous` and `1` `intended_behavior_change`.
5. **Confirmed Study 1 numbers (no discrepancies found):** in `part1_deleted_tests_failures.csv` (`558` run rows, `2 719` failing tests), `2 273 (83.6%)` are class `c` (internal details/setup), `425 (15.6%)` are `b`, `18 (0.7%)` are `d`, and confirmed regressions `a` are `2 (0.07%)` (+ `1` `disputed`). In `part4_test_maintenance.csv` (`n=80`), `53/80 (66.3%)` are edits to mocks/imports/setup only, `23/80 (28.8%)` are explained behavior changes, `3/80 (3.8%)` are cleanup/flake, and `1` is `disputed`.

---

## Self-Check of Results (Step 5)

To verify the accuracy of the final tables, an independent audit was performed in Step 5 (`scripts/self_check_audit.py`, seed `20261229`, full data in `results/self_check_audit.json`):

1. **Audit of 12 random runs (stratified across all 5 series V1–V5) directly against raw files** (`rv1_04`, `rv1_11`, `rv1_12`, `rv2_02`, `rv2_06`, `rv3_04`, `rv3_08`, `rv3_11`, `rv4_11`, `rv4_12`, `rv5_02`, `rv5_10`): recomputed added lines, SHA-256 hashes of production files, test counts, mutation scores, verbatim quotes from blind judges in raw `review.md`, and `Edited expectations:` / `Result:` markers. Result: **`12/12` exact matches (`0` discrepancies)**.
2. **Verification of V4 + V5 blind judging:** all `22/22` quotes from the Neon judge and all `12/12` quotes from the second Opus judge were verified by script for exact verbatim substring match in raw `review.md` (`<= 160` characters). Agreement between the two independent judges (Opus and Neon) on the `12/22` (`54.5%`) overlap: **`14/14` (`100%`)** on `defects_detected`, **`14/14` (`100%`)** on `severities`, **`12/12` (`100%`)** on `false_positive_on_quiet_test_rule`, and **`4/5` (`80%`)** on `edited_expectations_clean_check` (1 borderline case on `rv4_03`).
3. **Two real evaluation bugs found and fixed specifically by the self-check (before publishing conclusions):**
   - *Bug 1 (`M10` baseline in `eval_v1_v2.py`):* the first run subtracted the template's `passed_tests` instead of `numTotalTests` (`passed + failed`), inflating `net_new_tests` in `M10` by `+1…+3` (because 1–3 existing tests in the `M10` template failed on post-PR code before adaptation to retries). Fixed in `eval_v1_v2.py` and `results/v1_eval.json` (`23→24`, `39→42`).
   - *Bug 2 (`rv2_04` `D3` and shared `.vite`/`.vitest-cache` cache):* the initial run reported `D3 = false` (`3/4`) for `rv2_04` (`M14 ta_H02` Neon), despite 6 explicit webhook token redaction tests. Diagnostics showed that symlinks `apps/server/node_modules/.vite` and `node_modules/.vitest-cache` pointed to the `templates_t3code/M14/repo` template, so the unchanged `webhookRoute.ts` loaded a cached `@t3tools/contracts` from the template. After removing the cache symlinks, all **`6/6`** redaction tests in `rv2_04` caught `D3` (`rc=1`, `6 failed`, `23 ms`). Updated to `4/4` in `results/v2_eval.json` and `results/all_runs.csv`.
4. **Summary of confounders limiting generalization of positive/partial signals:**
   - In V1 (`H01`) and V2 (`H02`), all tasks hit a `4/4` defect ceiling even in the base/no-skill arms, so the risk of rare regressions was not tested; in V2, tasks `M14`/`M15` inspired `H02`.
   - In V3 (`H03`), neither backend PR contained forgotten specification requirements or dead branches in production code, so blind spots 1, 2, and 4 were proven by controlled probes rather than by spontaneous agent choices in V3.
   - In V4 (`H06`) and V5 (`H09`), small diffs and the obvious `simulateRetry` helper in `ACR1` produced a `100%` ceiling on raw recall in the base arms (plus the extra `});` artifact in `FR1_pos_ts`).
   - Rollback and cleanliness check: all 5 original checkouts (`/home/t3/projects/qubership-ai-packages`, `/home/t3/t3code`, `/home/t3/qubership-authz-agent`, `/home/t3/cribro`, `/home/t3/pgjdbc`) remained untouched; the temporary directory `/home/t3/tmp/neon-skill-hypotheses` was deleted.

---

## Recommended 3 Next Large Experiments (Scope and Cost)

| # | Experiment | Hypotheses resolved | Design and sample size | Estimated cost (runs and time) |
| --- | --- | --- | --- | --- |
| **1** | **Large 3-arm run of `test-authoring` on TS + Go + Java (bloat reduction and mutation gate)** | `H01` (revised + §4) + `H03` + `H05` (reducing `expect.soft` / §9) | `24` PRs (12 T3 Code + 6 `qubership-authz-agent` + 6 `cribro`/`pgjdbc`, including 6 PRs with a deliberately unhandled specification case and 4 PRs with a redundant guard) × `3` arms (`noskill`, `ta_base`, `ta_H01+H03+H05`) × `2` models | `144` runs (`72` Opus + `72` Neon), `~3–4` hours on `t3code` with `machine-run` (6 agents in parallel) |
| **2** | **Large benchmark of review skills (`final-review` + `adversarial-code-review`) on "hard" large PRs and quiet controls** | `H06` + `H09` + deduplication `H08` (`-15` lines) | `24` large positive PRs (`200–600` diff lines, hidden expectation weakenings and pipeline bypasses through partial `Layer.mock`, where base recall `<75%`) + `24` clean quiet PRs (`FP < 10–15%`) × `2` arms × `2` models + blind grading by 2 judges | `192` review runs (`96` Opus + `96` Neon) + `20` judging runs (in batches of 10–15), `~2` hours (no code build, static only) |
| **3** | **Validation of H02 v2 (with boundary condition for deep DI graphs) + H04 (test retention policy Issue #407)** | `H02 v2` + `H04` | `20` Effect/DI PRs (10 with flat graph / standard test assembly + 10 with deep transitive graph without test assembly) for H02 v2; plus `16` PRs × `2` modes (with explicit retention policy in `AGENTS.md` / without it) for H04 | `144` runs (`72` Opus + `72` Neon), `~3` hours with `machine-run` |

**Recommended rollout order before the large experiments:**
1. **`patches/H09.diff` (`adversarial-code-review`)**: best candidate for a quick PR right now: `+11` lines, `3/3 vs 0/3` on exact severity, `0` false `blocking` findings on the clean Go PR with `httptest.NewServer`.
2. **`patches/H03.diff` (`test-authoring` §1, §10)**: safe and useful clarification for backends with `cribro`/`mutago`: `-34%` lines vs `mut_only` and `-10.5%` vs `ta_base` at `100%` diff coverage and `100%` mutation kill, plus documenting the 4th outcome (simplifying code) and two blind spots of the mutation criterion.
3. **`patches/H06.diff` (`final-review` Item 2)**: safe (`0/6` FP, `100%` explicit expectation audit); worth gathering recall confirmation on large PRs in Experiment 2.
4. **`patches/H02.diff`**: **DO NOT merge in its current form**; refine with a boundary condition against the mock whack-a-mole effect on deep DI graphs (Experiment 3).
5. **`patches/H01.diff`**: useful and safe (`-13.0%` lines in 4/4 cells, `16/16` defects, removes `73%` of the skill's line increase), but formally fell short of the `-15%` threshold; better combined with `H05` (`expect.soft`) and tested in Experiment 1.

---

## Research Artifacts

All files are in `/home/t3/research/2026-12-29-skill-hypotheses-neon/`:

- `hypotheses.md`: 10 hypotheses and ranking recorded before the runs (with notes on later refinements at the end).
- `patches/H01.diff` – `patches/H10.diff`: one unified diff against `origin/main` (`86ee2b90`) per hypothesis; all 10 apply cleanly and pass `check-skill.sh` / the 120-character limit.
- `results/all_runs.csv`: summary table (54 rows, one per V1–V5 run) with links to raw outputs in `runs/<run_id>/`.
- `results/v1_eval.json`, `results/v2_eval.json`, `results/v3_eval.json`: detailed script metrics and per-defect results for each seeded defect.
- `results/maintainer_gaps_probe.json`: reproducible probes of the mutation criterion's blind spots (`mutago` on Go and PIT/JaCoCo on Java).
- `results/blind_judge_v4_v5/`: blind key (`blind_key.json`), blind tasks, and grades from both judges (`grades_neon.json`, `grades_opus.json`).
- `results/self_check_audit.json`: results of the self-check audit of 12 random runs against raw files (Step 5).
- `prompts/` and `scripts/`: prompt templates and all setup, evaluation, and audit scripts.
