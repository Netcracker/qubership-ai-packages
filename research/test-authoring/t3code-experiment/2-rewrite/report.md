# Evaluation of the `test-authoring` Skill on Real PRs of `pingdotgg/t3code`

**Subject of study:** pinned copy of `test-authoring` from `qubership-ai-packages` (`86ee2b90`, exported to `skill/test-authoring/`: `SKILL.md`, 984 lines; `references/javascript/vitest.md`, 62 lines).
**Design and sample `[measured]`:** stratified sample of `n = 60` main PRs (`M01`–`M60`, `seed = 2026122801`, 12 equal cells across `area` ∈ `{server, web_client, shared}` × `deletion_stratum` in PR `#49319` × `mock_stratum`): 20 pairs written by **Opus**, 40 by **Neon**, plus **8 dual PRs** (both models on the same PRs: `M03, M18, M20, M29, M35, M37, M43, M51`). The pilot (`P01`–`P06`) was analyzed separately and is excluded from the main tables. For each PR in **Arm R**, the model rewrote only the tests from scratch with product code frozen (verified byte-for-byte, `68/68`). In **Arm V**, reviewers audited `210` existing tests from `84` PRs (`94` deleted by `#49319`, `116` kept) + `32` blind controls from Arm R (`n = 70` dual-checked by Opus+Neon). All 95% CIs are PR-level bootstraps (`10 000` iterations, `seed = 2026122899`), MDE at 80% power, `α = 0.05`.
**Labels:** `[measured]`, executable metric or static count; `[model judgment]`, blind LLM judging/review; `[assumption]`, analytical limitation.

---

## Answers to Research Questions (Q1–Q4)

### Q1. How do tests written with `test-authoring` (Arm R) differ from the originals?

**Main finding:** rewriting with the skill yields a consistent gain in catching behavioral defects of **`+20.0 pp`** (`75.4% → 95.4%`, CI `[+13.8, +27.1]`, MDE `9.7 pp`) `[measured]`, identical for Opus and Neon, and a near-unanimous win in blind behavior-coverage judging (`57–2–1`, `κ = 0.643`) `[model judgment]`, while also moving `5` PRs to real browser tests (`6 → 11` PRs) and lowering own-module mock density (`−0.161/test`, `−0.388/100 lines`) `[measured]`. **Cost:** size grows **3.5× in tests** (`4.63 → 16.28/PR`) and **3.1× in lines** (`141 → 433/PR`), which reduces yield per 100 lines (`3.08 → 1.28` defects/100L), with **almost all bloat created by Neon** (`3.9×` lines vs. `1.6×` for Opus; on the 8 shared PRs Neon wrote `506` lines/PR vs. `227` for Opus for `+1` defect). **Survival under refactors:** raw survival of rewrites is lower (`−18.3 pp` at `+14d`), but blind classification of all `202` failures (`κ = 0.838` between Opus and Neon) shows that **breakages from pure internal refactors (`internals_only`) are equal for originals and rewrites**: `17.0% vs 14.9%` at `+7d`, **`23.8% vs 23.8%`** at `+14d` (`0.0 pp`), `32.0% vs 36.0%` on `2026-12-19` `[measured]+[model judgment]`. The gap in raw survival comes from broader rewrites triggering `3–7×` more often on **intended behavior changes** (`intended_behavior_change`: `1 vs 7` at `+14d`) and more often hitting browser-test import/timeout issues (`ambiguous`) and 3-way merge artifacts.

| Metric (per PR, unless noted) | Type | All 60: Orig → Rew (Δ, 95% CI, MDE) | Opus (`n=20`): Orig → Rew (Δ, CI) | Neon (`n=40`): Orig → Rew (Δ, CI) | 8 shared PRs: Orig / Opus / Neon |
| --- | --- | --- | --- | --- | --- |
| Tests per PR | `[meas]` | `4.63 → 16.28` (`+11.65` `[+9.15, +14.47]`, MDE `3.81`) | `4.90 → 12.35` (`+7.45` `[+5.20, +10.50]`) | `4.50 → 18.25` (`+13.75` `[+10.53, +17.73]`) | `3.88 / 11.25 / 14.12` |
| Test lines per PR | `[meas]` | `141.1 → 432.9` (`+291.8` `[+233.8, +354.6]`, MDE `86.4`) | `150.6 → 240.2` (`+89.6` `[+51.3, +133.4]`) | `136.4 → 529.3` (`+393.0` `[+327.2, +464.4]`) | `119.6 / 227.2 / 506.1` |
| Browser tests (share of PRs) | `[meas]` | `6/60 (10.0%) → 11/60 (18.3%)` (`+5` PRs, `0` dropped) | `1/20 → 4/20` | `5/40 → 7/40` | `0/8 → 1/8 (Op) / 1/8 (Ne)` |
| Own-module mocks / PR | `[meas]` | `1.25 → 1.12` (`−0.13` `[−0.83, +0.33]`, sum `75→67`) | `1.30 → 1.25` (`−0.05` `[−0.35, +0.30]`) | `1.23 → 1.05` (`−0.18` `[−1.20, +0.50]`) | sum `8 / 9 / 9` |
| Boundary fakes / PR | `[meas]` | `0.40 → 0.65` (`+0.25` `[−0.05, +0.70]`, sum `24→39`) | `0.55 → 0.55` (`0.00` `[−0.15, +0.15]`) | `0.33 → 0.70` (`+0.38` `[−0.08, +1.05]`) | sum `3 / 4 / 11` |
| Defects (blind audit, `237`) | `[meas]` | `75.4% → 95.4%` (`+20.0 pp` `[+13.8, +27.1]`, MDE `9.7`) | `71.3% → 91.3%` (`+20.0` `[+8.8, +32.5]`) | `77.5% → 97.5%` (`+20.0` `[+12.5, +28.8]`) | `22 / 30 / 31` of `32` |
| — without `M35` (`n=59`) / `TASK` only (`219`) | `[meas]` | `76.7%→95.3% (+18.6)` / `77.2%→95.7% (+18.5)` | `75.0%→90.8%` / `72.9%→92.9%` | `77.5%→97.5%` / `79.4%→97.1%` | `31` Rew>`Orig`, `28` tie, `1` Orig>`Rew` |
| Defects / test (`n=59`) | `[meas]` | `0.783 → 0.309` (`−0.474` `[−0.572, −0.382]`) | `0.698 → 0.350` (`−0.348` `[−0.470, −0.235]`) | `0.823 → 0.290` (`−0.533` `[−0.663, −0.414]`) | — |
| Defects / 100 lines (`n=60`) | `[meas]` | `3.081 → 1.277` (`−1.804` `[−2.419, −1.253]`) | `2.322 → 1.883` (`−0.439` `[−0.946, +0.112]`) | `3.461 → 0.974` (`−2.487` `[−3.277, −1.797]`) | — |
| Own mocks / test and / 100L | `[meas]` | `0.229→0.068` (`[−0.34,−0.03]`); `0.70→0.31` (`[−0.77,−0.08]`) | `0.18→0.08`; `0.84→0.57` (`[−0.66,+0.03]`) | `0.25→0.06`; `0.63→0.18` (`[−1.02,−0.01]`) | — |
| Behavior coverage (judge) | `[mod]` | Rew `57`, tie `2`, Orig `1` (`M12`); `κ=0.643` (`n=15`) | `17 / 2 / 1` (`14/15` agr. with Opus) | `40 / 0 / 0` (`10/10` agr., `κ=1.0`) | — |
| Raw survival: `+7d` / `+14d` | `[meas]` | `66.7%→41.7% (−25.0)` / `53.3%→35.0% (−18.3)` | `75→60 (−15)` / `55→40 (−15)` | `62.5→32.5 (−30)` / `52.5→32.5 (−20)` | `+14d`: see CSV |
| Raw survival: `dec19` / `tip` | `[meas]` | `28.3%→11.7% (−16.7)` / `20.0%→8.3% (−11.7)` | `30→5 (−25)` / `25→5 (−20)` | `27.5→15 (−12.5)` / `17.5→10 (−7.5)` | — |
| `+14d` without artifacts (`n=42/60`) | `[meas+m]` | `64.3% → 45.2%` (`−19.0` `[−31.0, −7.1]`, MDE `17.2`) | `57.1% → 42.9%` (`−14.3` `[−35.7, 0.0]`, `n=14`) | `67.9% → 46.4%` (`−21.4` `[−35.7, −7.1]`, `n=28`) | `18` pairs excluded as merge/harness |
| `+14d` without artif. and `intended_chg` | `[meas+m]` | `66.7% → 61.9%` (`−4.8 pp` `[−16.7, +7.1]`, MDE `16.4`) | **`64.3% → 64.3%` (`0.0 pp`)** | `67.9% → 60.7%` (`−7.1` `[−17.9, 0.0]`) | `intended_chg`: Orig `1` vs Rew `7` |
| `+14d` `internals_only` share (`n=42`) | `[meas+m]` | **`23.8% → 23.8%` (`0.0 pp` `[−9.5, +9.5]`)** | **`21.4% → 14.3%` (`−7.1 pp`)** | `25.0% → 28.6%` (`+3.6` `[−7.1, +14.3]`) | `+7d`: `17.0%→14.9%`; `dec19`: `32→36%` |

*Notes on Q1:* blind audit of all `240` seeded defects (without showing tests or results) included `240/240` (`221` stated explicitly in `TASK.md`, `19` by observable `product_diff` contract, `0` excluded); another `3` defects in `M19` were excluded due to runner timeout (`NO_JSON rc=124`), leaving `237` valid defects. Defect gain is largest in `server` (`67.5% → 90.9%`), in `shared` `76.2% → 98.8%`, in `web_client` `81.2% → 96.2%`. After PR `#64051` (`tip`, Dec 28), both branches break en masse (`20%` vs `8.3%`) due to package/route restructuring `[assumption]`.

---

### Q2. What share of existing tests, especially those deleted in PR `#49319`, does the skill demand, permit, or forbid?

**Main finding `[model judgment]`:** the mass test deletion in PR `#49319` **does not align with `test-authoring` criteria**. The skill **demands (`demanded`) 64.9%** of tests deleted in `#49319` (`61/94`, CI `[52.7%, 76.9%]`) and forbids (`forbidden`) only **31.9%** (`30/94`, CI `[19.8%, 44.6%]`), **less often** than among *kept* tests (`39.7%` forbidden). For none of the `210` tests did reviewers recommend deletion (`action = drop`: **0.0%**): forbidden tests checked real behavior, but with a forbidden form (mocks of internal modules or `node:*`, brittle interaction checks) and received a `rewrite` verdict (`56.2%`). The blind control on `32` Arm R tests gave `87.5% demanded` / `12.5% forbidden` and `65.6% follows=yes` (vs. `18.6%` for originals), confirming Arm V calibration. Opus and Neon agreement (`n = 70`): `85.7%` on `skill_status` (`κ = 0.741`), `98.6%` on `level` (`κ = 0.793`), `81.4%` on `action` (`κ = 0.616`); Opus independently rated `#49319`-deleted tests as `63.0% demanded` / `22.2% forbidden`.

| Test group (Arm V, Neon; CI by PR-clustered bootstrap) | PRs / Tests | `demanded` % [95% CI] | `permitted` % [95% CI] | `forbidden` % [95% CI] | `follows=yes` % | `keep` / `rewrite` / `drop` % |
| --- | --- | --- | --- | --- | --- | --- |
| All existing tests | `84 / 210` | `60.5%` `[52.0, 69.0]` | `3.3%` `[1.0, 6.2]` | `36.2%` `[27.8, 44.9]` | `18.6%` | `43.8 / 56.2 / 0.0` |
| — deleted in PR `#49319` | `44 / 94` | **`64.9%`** `[52.7, 76.9]` | `3.2%` `[0.0, 8.4]` | **`31.9%`** `[19.8, 44.6]` | `23.4%` | `42.6 / 57.4 / 0.0` |
| — kept in PR `#49319` | `62 / 116` | `56.9%` `[46.1, 67.3]` | `3.4%` `[0.8, 6.9]` | `39.7%` `[29.6, 50.0]` | `14.7%` | `44.8 / 55.2 / 0.0` |
| — subgroup `web_client` / `server` / `shared` | `70 / 68 / 72` | `45.7 / 67.6 / 68.1` | `4.3 / 2.9 / 2.8` | **`50.0 / 29.4 / 29.2`** | — | — |
| — subgroup `mock_heavy` / `no_mock` | `106 / 104` | `44.3 / 76.9` | `0.0 / 6.7` | **`55.7 / 16.3`** | — | — |
| Blind control: Arm R rewrites | `32 / 32` | **`87.5%`** `[75.0, 96.9]` | `0.0%` `[0.0, 0.0]` | **`12.5%`** `[3.1, 25.0]` | **`65.6%`** | `87.5 / 12.5 / 0.0` |

*Why this happened:* PR `#49319` deleted tests mainly for CI speed/load and in-file duplication rather than `§5`–`§6` criteria `[assumption]`. Half of all skill-forbidden tests are concentrated in `web_client` (`50.0%`) and `mock_heavy` (`55.7%`). By level (`§3`), `96.2%` of existing tests (`202/210`) were judged appropriate, and only `3.8%` (`8/210`) as `too_low`.

---

### Q3. What share of mocked tests would the skill rewrite without mocks, with a fake, or with a real collaborator?

**Main finding:** when separating **own-module mocks** (`vi.mock("./...")`, `Layer.mock(InternalService)`) from **process-boundary fakes** (`FileSystem`, `HttpClient`, `TestSourceControlHost`, `node:*`/`expo-*`), two diverging results appear. In **Arm V** review `[model judgment]`, across `159` original mocked tests (`421` instances), **38.4% of tests (`61/159`)** and **37.3% of mocks (`157/421`)** violate `§6`; most often the skill requires replacing them with a **real collaborator (`44.6%` of forbidden)** or a **stub over an own wrapper (`31.2%`)**. In practice in **Arm R** `[measured]` with product code frozen, however, **none of the `11` PRs with own-module mocks dropped to 0**: total own-module mocks in those `11` PRs fell by **34.7%** (`75 → 49`; reduced in `7/11`, unchanged in `4/11`), while in `11` previously "mock-free" PRs rewrites **added** `18` own `Layer`/module mocks (total across 60 PRs: `75 → 67`, `−10.7%`), and boundary fakes rose by **`+62.5%`** (`24 → 39`). Normalized by size, the drop is statistically significant: `0.229 → 0.068` own mocks/test (`CI [−0.337, −0.025]`).

| Instrument and double category | Type | Unit of analysis | Permitted / Original | Forbidden / Rewrite | Replacements (Arm V) or shift (Arm R) |
| --- | --- | --- | --- | --- | --- |
| Arm R: all `60` PRs, own-module mocks | `[meas]` | `60` PRs (sum / per test / per 100L) | `75` / `0.229` / `0.699` | `67` / `0.068` / `0.311` | `−10.7%` abs., **`−70%` per test**, **`−55%` per 100L** |
| Arm R: all `60` PRs, boundary fakes / `vi.fn,spyOn` | `[meas]` | `60` PRs (sum) | `24` / `14` | **`39`** / **`8`** | Fakes **`+62.5%`** (moved to boundary); `vi.fn` `−42.9%` |
| Arm R: `11` PRs that had own mocks originally | `[meas]` | `11` PRs | `75` own mocks | `49` own mocks (`−34.7%`) | `0` zeroed, `7` reduced, `4` unchanged, `0` increased |
| Arm R: `49` PRs without own mocks originally | `[meas]` | `49` PRs | `0` own mocks | `18` own mocks (`11` PRs) | Mostly `Layer.succeed` of internal services (`7` PRs) |
| Arm V: original mocked tests (tests) | `[mod]` | `159` tests | `98` (`61.6%`) all permitted | **`61` (`38.4%`)** ≥1 forbidden | Main repl.: `28` real (`17.6%`), `21` wrapper (`13.2%`), `8` none (`5.0%`), `4` fake (`2.5%`) |
| Arm V: all mock instances in these tests | `[mod]` | `421` mocks | `264` (`62.7%`) permitted | **`157` (`37.3%`)** forbidden | Of `157`: **`70` real (`44.6%`)**, **`49` wrapper (`31.2%`)**, **`30` fake (`19.1%`)**, `8` none (`5.1%`) |

---

### Q4. Does cheap review (Arm V) find the same problems as a full rewrite (Arm R), and does it predict survival failures?

**Main finding `[measured]+[model judgment]`:** **partially yes for structural issues and breakage risk, but no for coverage gaps.** Across the `60` matched PRs: (1) when Arm V flagged a forbidden mock (`23` PRs), Arm R reduced own-module mocks **4× more often** (`21.7% vs 5.4%`); (2) when Arm V flagged a test as `forbidden` (`30` PRs), the original test failed at `+14d` **2× more often after removing merge artifacts** (`44.0% vs 21.7%`, `+22.3 pp`; raw `+14d`: `53.3% vs 40.0%`, `late_dec19`: `76.7% vs 66.7%`). However, **Arm V does not predict where Arm R will catch more defects** (`53.3% vs 50.0%` by `forbidden`, `52.2% vs 51.4%` by mocks): static review of *already written* tests sees form violations (`§5`–`§9`), but is blind to *missing* partitions and boundary cases (`§4`) that a rewrite from scratch covers.

| Arm V signal on original (of `60` PRs) | `n` PRs | Arm R reduced own mocks `[meas]` | Arm R caught more defects `[meas]` | Δ tests Arm R `[meas]` | Orig fail `+14d` raw `[meas]` | Orig fail `+14d` no artif. (`n`) `[meas+m]` | Orig `internals_only` `+14d` `[meas+m]` | Orig fail `dec19` raw `[meas]` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Arm V found `forbidden` | `30` | `13.3%` | `53.3%` | `+12.1` | `53.3%` | **`44.0%`** (`25`) | `24.0%` | `76.7%` |
| Arm V no `forbidden` | `30` | `10.0%` | `50.0%` | `+11.2` | `40.0%` | **`21.7%`** (`23`) | `21.7%` | `66.7%` |
| Arm V found forbidden mock (`§6`) | `23` | **`21.7%`** | `52.2%` | `+12.7` | **`56.5%`** | `37.5%` (`16`) | `18.8%` | **`78.3%`** |
| Arm V no forbidden mocks | `37` | **`5.4%`** | `51.4%` | `+11.0` | **`40.5%`** | `31.2%` (`32`) | `25.0%` | **`67.6%`** |

---

## Comparative Examples (Original vs. Rewrite)

1. **`M59` (PR `#24388`, Opus, `provider-pi`), ideal skill result: shorter and stronger.** Original: `8` tests (`339` lines), caught `2/4` defects. Rewrite: `10` tests (**`325` lines**, fewer than original!), caught **`4/4`**, covering the queue race before `compaction_start` (D2) and the `settle probe` race after `compaction_end` (D3) through clean states without enumerating flags.
2. **`M17` (PR `#44133`, Neon, `server`), largest jump in defects (`0/4 → 4/4`).** Original (`2` tests, `195` lines) checked only the happy path `start_immediately`, missing `queue_after_active` (D1), the hold-acquisition window before fork (D2), `message.dispatch` blocking (D3), and the `expectedWorktreePath` handoff exception (D4). Rewrite (`18` tests, `769` lines) caught all `4/4` (and survived at `+7d`).
3. **`M05` (PR `#36083`, Neon, `OrchestratorMcpService`), internal mock cleanup.** Original: `6` tests, `263` lines, **`24` own-module mocks**, `4/4` defects (75% deleted in `#49319`). Rewrite cut own mocks by more than two-thirds (`24 → 7`, `17` tests, `522` lines), kept `4/4` defects, and added explicit checks for fallback messages without `cause`.
4. **`M41` (PR `#48779`, Neon, `packages/shared`, 100% deleted in `#49319`), replacing `vi.mock("node:fs")` with a real FS.** Original (`6` tests, `91` lines) mocked `node:fs` and missed D4 (a non-executable `code.Cmd` directory before the real launcher). Rewrite (`19` tests, `381` lines) switched to a real temporary FS, caught **`4/4`**, and **survived all the way to `tip` (`2026-12-28`)**.
5. **`M12` (PR `#24275`, Opus, `AssetAccess`), ORIGINAL BETTER.** Original (`5` tests, `172` lines) caught **`4/4`**; rewrite (`9` tests, `175` lines) caught only **`3/4`**, and **both blind judges (Opus and Neon) picked the original**. The rewrite thoroughly tested `draft-workspace-file` (audio, video, TOCTOU symlink, `fileRevision`), but dropped one negative control from the original: that a regular `workspace-file` does not get access to audio/video (D3).
6. **`M02` (PR `#47238`, Opus, `McpDeviceToolkit`, 100% deleted in `#49319`), ORIGINAL SAFER.** Both caught `3/4` (`2→4` tests, `93→102` lines), but while refactoring a shared helper per `§9`, the rewrite **accidentally deleted 3 unrelated existing tests** in `McpDeviceToolkit.test.ts` (confirmed via `rewrite.patch` and noted by the blind Opus judge).
7. **`M56` (`#49258`) / `M42` (`#22374`, Neon) and `M32` (`#24268`, Opus), `§4` bloat and `§6` ceiling.** In `M56`, Neon inflated the suite `2 → 62` tests (`122 → 772` lines) for `+1` defect (`3→4`), enumerating every combination of `builtin:*` and confirmation modes; in `M42`, `10 → 51` tests (`215 → 1089` lines) with **zero** defect gain (`4→4`). In mobile `M32` (`useMediaVideoPlayback`), with product code frozen, even Opus left `12` own-module mocks + `6` Expo/RN mocks (`13→12`), and Arm V marked the rewrite `forbidden` (`W1C030`).

---

## Audit of `test-authoring` Rules (Without Proposing New Wording)

Below are the rules from the exported copy of `skill/test-authoring/` that most often caused failures in `Arm R` (`n = 60`), `Arm V` controls (`n = 32` rewrites: `21 yes`, `7 partial`, `4 no/forbidden`), and survival `[measured]+[model judgment]`.

| Failure category | Exact lines in `skill/test-authoring/` | Recorded scale | Concrete mechanism from data |
| --- | --- | --- | --- |
| **Produced excess tests (bloat)** | `SKILL.md` `§4` `L264–L280`, `L320–L327` (equivalence classes, boundaries + neighbors, decision tables, stopping rule) | `13/60` PRs ≥ `20` tests (`11` Neon, `2` Opus); **`15/60` PRs ≥ `2×` tests with `+0` defects**; Neon `3.9×` lines (`2.23×` of Opus on 8 shared PRs for `+1` defect) | The formula "one case per class, boundary, neighbor, and feasible table column" without a hard budget limit drives Neon to split every boolean/string argument into dozens of cases (`M56`: `62`, `M42`: `51`, `M30`: `42`, `M53`: `39`). |
| **Did not stop mocks** | `SKILL.md` `§6` `L373–L381` (*Prefer the real dependency; Do not mock types you do not own*) + `vitest.md` `L61–L62` | **`22/60` PRs** in rewrite still contain ≥1 own mock; **`11/60` PRs** added `1–3` own mocks from scratch; **`4/32`** blind rewrites marked `forbidden` (`W1C002, W1C030, W1C034, W2C035`) | 1) With frozen code in `apps/mobile` and `apps/web`, a wrapper around `react-native`/`expo-*` cannot be introduced (`M32`: `12` own + `6` boundary, `M22`: `7`, `M35`: `7`). 2) In the Effect server, authors treat `Layer.succeed(InternalService, ...)` as an allowed fake rather than a collaborator mock (`M07, M15, M43`). |
| **Misread during helper refactoring** | `SKILL.md` `§9` `L609–L620`, `L637–L648` (*DAMP over DRY*; *uses helpers the file already has*) | **`6/11`** non-ideal rewrite controls in Arm V violate `§9` (`L609–L620`); in **`M02`**, `3` unrelated existing tests were deleted | The requirement to migrate an existing test onto a new shared helper without loss (`L644–L647`) led to accidental deletion of 3 working tests in `M02`, while copying heavy scaffolding led to mystery-guest complaints (`W1C016, W1C030, W2C035, W2C104`). |
| **Violated and broke survival** | `SKILL.md` `§6` `L382–L384` (*Assert the fields the behavior defines*; ban on whole-object `toEqual` on entities) | `M01` (`+7d` and `+14d`): Original survived, Rewrite failed on `listMetadata` `toEqual` when a new field was added | The rewrite author applied `toEqual` to the entire array of `TerminalMetadata` entities; the very next schema extension broke the test within 7 days even though `M01` behavior did not change. |
| **Contested / unfollowed in Vitest** | `SKILL.md` `§7` `L433–L454` + `vitest.md` `L53–L55` (`expect.soft`, error reporting, ban on skill jargon) | In `210` originals, top violation (`287` hits of `§7`/`vitest.md`); in rewrite, `4` controls (`W1C030, W1C075, W2C049, W2C054`) | T3 Code almost never uses `expect.soft`, and in `3` rewrite controls skill jargon or contextless failure messages leaked through. |

---

## Data Quality Check, Self-Audit, and Limitations

**Self-audit (`results/self_check_audit.json`) `[measured]`:**
- **15 random judgments** re-verified against raw logs, `git show`, `TASK.md`, and patches (`7` Arm V + `3` Behavior Judge, `seed = 2026122877`; `3` Survival Classification + `2` Blind Defect Audit, `seed = 2026122878`): **15/15 confirmed (`0` corrections)**.
- **7 unexpected results** checked in depth; **6 pipeline/metric bugs found and fixed** before finalization: (1) `M35`, broken original commit (`ReferenceError: __DEV__`, hotfixed 28 min later in `#24954`) produced false `4/4` defects → `FILE_ERROR:` excluded (`4→0`) + calculation without `M35` added; (2) `M19`, `NO_JSON rc=124` and a flaky test produced false catches → excluded; (3) `M25`, a flaky test in `MessagesTimeline` falsely credited `D3` to the original → excluded via `clean_runs_3x`; (4) `M53_neon`, an interrupted flush left the original file in the working tree → clean rerun `M53_neon_v2` and judge `P4c`; (5) early 3-way merge asymmetry in survival → symmetric merge + blind classification of `202` failures (`κ = 0.838`); (6) 18K truncation in the first Behavior Judge wave and stripping the word `rewrite` in `M09` → rerun of all `60` pairs with a 65K limit (`0` truncations). The 7th case (`M02`, deletion of 3 tests) was confirmed as a real Arm R failure.

**Main limitations `[assumption]`:** (1) One monorepo (`pingdotgg/t3code`, TypeScript/Effect/Vitest/Playwright); transfer to other languages and stacks was not tested. (2) In Arm R, product code was frozen: models could not introduce wrappers for `node:*`/`expo-*`, which understates `§6`'s potential for replacing library mocks. (3) Long-horizon survival suffers from 3-way merge artifacts (`38` for Orig, `46` for Rew out of `202` failures) and mass code restructuring after PR `#64051` (`2026-12-20`); therefore key conclusions rely on the artifact-cleaned horizons `+7d`/`+14d`/`2026-12-19`. (4) Defects (`4` per PR) are synthetic mutations of the real PR diff rather than real production bug reports, though all `240/240` passed blind review for observable behavior breakage. (5) All 60 PRs were touched by subsequent `fix` commits in the same files (`3 616` commits in `main` history), but direct mapping of specific future bugs to each test was not performed.

**Study artifacts (`/home/t3/research/2026-12-28-test-authoring-rewrite/`):**
- Summaries and CSVs: `results/analysis_summary.json`, `results/arm_r_paired.csv`, `results/dual_model_comparison.csv`, `results/defects_eval.csv`, `results/behavior_judge.csv`, `results/survival_paired.csv`, `results/survival_classification.csv`, `results/arm_v_verdicts.csv`, `results/self_check_audit.json`, `results/skill_rule_audit.json`.
- Code, prompts, and both test suites: `scripts/`, `prompts/`, `arm_r/originals/`, `arm_r/outputs/`, `skill/test-authoring/`.
